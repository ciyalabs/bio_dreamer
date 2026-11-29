"""H2 — World Model A against World Model B, on the metrics registered for Step 4.2.

`eval_wm_b.py` already measures Steps 3.3/3.4 and drives A unchanged, because A keeps B's
`step(h, pos, aa)` signature. This script adds only what H2 needs on top:

  few_step_fidelity          Step 4.1's gate. Cosine between the residual sampled at K=4
                             and at a reference step count FROM THE SAME NOISE DRAW, so it
                             measures the integrator and not sampling variance. The
                             reference is capped at the arm's own ladder: the DDPM arm has
                             only `ddpm_steps` noise levels, and asking it for 128 strided
                             steps makes `linspace(99, 0, 128).long()` repeat indices, so
                             the "accurate" reference re-noises at a level it already
                             left. That is not a gold standard to compare K=4 against.
  error_growth_slope         least-squares slope of `latent_vs_identity` over k. Each arm
                             is normalised by its OWN identity baseline, which is what
                             makes a ratio across arms meaningful at all -- the arms train
                             their own adapters, so their latents are in different spaces.
  reward_corr_vs_measured    co-primary, and the only comparator whose units are identical
                             across arms: the correlation between the rolled-out state's
                             predicted reward and the MEASURED fitness of the true end
                             state. The ground truth is external to the model.
  candidate_diversity        from one start state, score M candidate actions, keep the
                             top-n by predicted reward, and measure how spread those
                             predictions are relative to the full candidate set.
  sampling_cost              wall-clock per transition at the SAME sample budget the
                             accuracy numbers were produced with. Registered this way
                             because otherwise the choice of sample count decides the
                             5x cost override by itself.

    python scripts/eval_h2.py --assay PHOT_CHLRE_Chen_2023 --checkpoint ck/....pt

Nothing here chooses between the arms; `collect_h2.py` applies the registered thresholds.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch

from biodreamer.world_model import (
    ResidueWorldModelA,
    ResidueWorldModelB,
    build,
    build_chains,
    rollout,
)

KS = (1, 2, 3, 4, 5, 6, 7, 8, 9)
N_POINT_SAMPLES = 8      # A's point estimate; registered before any run
FIDELITY_K_REF = 128


def load_model(ckpt: str, d_in: int, length: int, device):
    ck = torch.load(ckpt, map_location=device, weights_only=False)
    cfg = ck["config"]
    arch = cfg.get("arch", "b")
    common = dict(
        d_in=d_in, d_model=cfg["d_model"], length=length,
        latent_norm=cfg.get("latent_norm", False),
        adapter_mode=cfg.get("adapter", "free"),
        recon=cfg.get("recon_weight", 0.0) > 0, seed=cfg["seed"],
    )
    model = (ResidueWorldModelB(**common) if arch == "b"
             else ResidueWorldModelA(**common, mode=arch,
                                     n_steps=cfg.get("sample_steps", 4))).to(device)
    missing, unexpected = model.load_state_dict(ck["model"], strict=False)
    fatal = [k for k in missing if not k.startswith("token.")]
    if fatal or unexpected:
        raise ValueError(f"{ckpt} does not match: missing {fatal}, unexpected {unexpected}")
    model.eval()
    return model, arch, cfg


class PointEstimate(torch.nn.Module):
    """Wraps A so `step` returns the posterior MEAN over `n` draws.

    B's `step` is already its point prediction. Comparing it against ONE of A's draws
    would charge A for variance that is the thing A is supposed to provide, so the
    accuracy comparison uses A's mean -- and the cost comparison is charged the same
    `n * K` passes that mean costs.
    """

    def __init__(self, model, n: int):
        super().__init__()
        self.model, self.n = model, n

    def encode(self, z):
        return self.model.encode(z)

    def predict_reward(self, h):
        return self.model.predict_reward(h)

    def step(self, h, pos, aa):
        return torch.stack([self.model.step(h, pos, aa) for _ in range(self.n)]).mean(0)


def reference_steps(model, k_ref: int = FIDELITY_K_REF) -> int:
    """The finest step count the arm's sampler actually resolves.

    Flow matching integrates a continuous ODE, so any k is meaningful. The DDPM arm walks
    a fixed ladder of `ddpm_steps` discrete levels; beyond that, strided indices repeat and
    the trajectory stops being a finer version of the same path.
    """
    return min(k_ref, getattr(model, "ddpm_steps", k_ref)) \
        if getattr(model, "mode", "flow") == "ddpm" else k_ref


@torch.no_grad()
def few_step_fidelity(model, h, pos, aa, k: int = 4, k_ref: int | None = None) -> float:
    """Same noise draw, two step counts. 1.0 means K=4 integrates to the same place."""
    k_ref = reference_steps(model) if k_ref is None else k_ref
    state = torch.get_rng_state()
    few = model.sample_residual(h, pos, aa, n_steps=k)
    torch.set_rng_state(state)
    many = model.sample_residual(h, pos, aa, n_steps=k_ref)
    a, b = few.flatten(1), many.flatten(1)
    cos = (a * b).sum(-1) / (a.norm(dim=-1) * b.norm(dim=-1)).clamp(min=1e-12)
    return float(cos.mean())


@torch.no_grad()
def candidate_diversity(model, h, length: int, n_actions: int = 64, top: int = 8,
                        seed: int = 0) -> float:
    """Spread among the top-ranked candidates, relative to the whole candidate set.

    One start state, `n_actions` random edits, each scored by the model's own reward head.
    Normalising by the full set's spread removes the arms' different latent scales, which
    is necessary because they do not share an adapter.
    """
    g = torch.Generator(device="cpu").manual_seed(seed)
    pos = torch.randint(0, length, (n_actions,), generator=g).to(h.device)
    aa = torch.randint(0, 20, (n_actions,), generator=g).to(h.device)
    h1 = h[:1].expand(n_actions, *h.shape[1:]).contiguous()
    nxt = model.step(h1, pos, aa)
    r = model.predict_reward(nxt)
    keep = torch.topk(r, min(top, n_actions)).indices
    flat = nxt.flatten(1)
    return float(_mean_pdist(flat[keep]) / _mean_pdist(flat).clamp(min=1e-12))


def _mean_pdist(x: torch.Tensor) -> torch.Tensor:
    d = torch.cdist(x, x)
    n = x.shape[0]
    return d.sum() / max(n * (n - 1), 1)


@torch.no_grad()
def sampling_cost(model, h, pos, aa, repeats: int = 20) -> float:
    """Wall-clock seconds per transition, at the budget the accuracy numbers used."""
    for _ in range(3):
        model.step(h, pos, aa)
    if h.is_cuda:
        torch.cuda.synchronize()
    t0 = time.perf_counter()
    for _ in range(repeats):
        model.step(h, pos, aa)
    if h.is_cuda:
        torch.cuda.synchronize()
    return (time.perf_counter() - t0) / (repeats * h.shape[0])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--assay", required=True)
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--max-transitions", type=int, default=60000)
    ap.add_argument("--max-chains", type=int, default=2000)
    ap.add_argument("--chain-batch", type=int, default=256)
    ap.add_argument("--eval-batch", type=int, default=256)
    ap.add_argument("--ks", default=",".join(str(k) for k in KS))
    ap.add_argument("--point-samples", type=int, default=N_POINT_SAMPLES)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    device = torch.device(args.device)
    torch.manual_seed(args.seed)
    tr = build(args.assay, max_transitions=args.max_transitions, seed=args.seed,
               state="residue")
    length, d_in = tr.z.shape[1], tr.z.shape[2]
    raw, arch, cfg = load_model(args.checkpoint, d_in, length, device)
    print(f"{args.assay}  arch={arch}  K={cfg.get('sample_steps', '-')}  "
          f"seed={cfg.get('seed')}  L={length}")

    def gather(rows) -> torch.Tensor:
        return torch.from_numpy(np.asarray(tr.z[rows], dtype=np.float32)).to(device)

    vb = np.arange(min(args.eval_batch, len(tr)))
    with torch.no_grad():
        h_t = raw.encode(gather(tr.src[vb]))
    pos = torch.as_tensor(tr.position[vb], device=device)
    aa = torch.as_tensor(tr.aa[vb], device=device)

    out: dict = {"assay": args.assay, "arch": arch, "seed": cfg.get("seed"),
                 "checkpoint": args.checkpoint, "sample_steps": cfg.get("sample_steps")}

    # ---- Step 4.1 gate (generative arms only) ---------------------------------------
    if arch != "b":
        out["fidelity_reference_steps"] = reference_steps(raw)
        out["few_step_fidelity"] = few_step_fidelity(raw, h_t, pos, aa)
        out["few_step_fidelity_k2"] = few_step_fidelity(raw, h_t, pos, aa, k=2)
        out["few_step_fidelity_k16"] = few_step_fidelity(raw, h_t, pos, aa, k=16)
        print(f"  few_step_fidelity K=4 {out['few_step_fidelity']:.4f}  "
              f"(K=2 {out['few_step_fidelity_k2']:.4f}, "
              f"K=16 {out['few_step_fidelity_k16']:.4f})  "
              f"vs K={out['fidelity_reference_steps']} reference")

    # the model the ACCURACY numbers are produced with, and its true cost
    model = raw if arch == "b" else PointEstimate(raw, args.point_samples)
    out["point_samples"] = 1 if arch == "b" else args.point_samples
    out["sec_per_transition"] = sampling_cost(model, h_t, pos, aa)
    print(f"  sec/transition {out['sec_per_transition']:.6f} "
          f"at {out['point_samples']} sample(s)")

    # ---- error growth and the scale-free reward comparator ---------------------------
    y = torch.as_tensor(tr.score, device=device, dtype=torch.float32)
    y = (y - y.mean()) / (y.std() + 1e-8)
    per_k = []
    for k in [int(x) for x in args.ks.split(",")]:
        chain = build_chains(tr, k=k, max_chains=args.max_chains, seed=args.seed)
        if len(chain) == 0:
            continue
        r = rollout(model, gather, chain, device)
        with torch.no_grad():
            h = model.encode(gather(chain.start))
            for s in range(k):
                h = model.step(h,
                               torch.as_tensor(chain.actions[:, s, 0], device=device),
                               torch.as_tensor(chain.actions[:, s, 1], device=device))
            r["reward_corr_vs_measured"] = _corr(model.predict_reward(h),
                                                 y[chain.end])
        per_k.append(r)
        print(f"  k={k:<2d} n={r['n_chains']:<5d} vs_identity {r['latent_vs_identity']:.4f}"
              f"  reward_corr {r['reward_corr']:.4f}"
              f"  vs_measured {r['reward_corr_vs_measured']:.4f}")
    out["per_k"] = per_k

    if len(per_k) >= 2:
        ks = np.array([r["k"] for r in per_k], dtype=float)
        ev = np.array([r["latent_vs_identity"] for r in per_k], dtype=float)
        out["error_growth_slope"] = float(np.polyfit(ks, ev, 1)[0])
        rc = np.array([r["reward_corr_vs_measured"] for r in per_k], dtype=float)
        out["reward_corr_slope"] = float(np.polyfit(ks, rc, 1)[0])
        print(f"  error_growth_slope {out['error_growth_slope']:+.5f}   "
              f"reward_corr_slope {out['reward_corr_slope']:+.5f}")

    # ---- diversity among top-ranked candidates ---------------------------------------
    div = [candidate_diversity(model, h_t[i : i + 1], length, seed=args.seed + i)
           for i in range(min(16, h_t.shape[0]))]
    out["candidate_diversity"] = float(np.mean(div))
    out["candidate_diversity_sd"] = float(np.std(div))
    print(f"  candidate_diversity {out['candidate_diversity']:.4f} "
          f"+- {out['candidate_diversity_sd']:.4f}")

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=2))
    print(f"wrote {args.out}")
    return 0


def _corr(a: torch.Tensor, b: torch.Tensor) -> float:
    a = a.flatten().float()
    b = b.flatten().float()
    a = a - a.mean()
    b = b - b.mean()
    return float((a @ b) / (a.norm() * b.norm()).clamp(min=1e-12))


if __name__ == "__main__":
    raise SystemExit(main())
