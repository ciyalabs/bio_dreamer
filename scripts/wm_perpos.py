"""Does giving the auxiliary heads PER-POSITION latents turn the anchor from noise into help?

`results/wm_inv_probe_d128.md` refuted the mechanism this project had written down for why
the inverse-dynamics anchor costs precision. The measured fact is sharper and names a fix:

    the inverse head's held-out accuracy is AT CHANCE -- 0.034 against 1/32 = 0.031 for
    position, 0.054 against 1/20 = 0.050 for residue -- in every seed. It never learns its
    own task. It cannot: the head reads a MEAN-POOLED latent, and averaging over 32 sites
    destroys the positional information the task needs. So the anchor contributes the
    gradient of an unsolvable objective, which is noise.

That is a plumbing defect, not a statement about world models, and until it is fixed the
Phase 10 negative is open to the obvious objection: the proposal's own idea was never given
a head that could express it. This experiment gives the auxiliary heads the per-position
latents the encoder already produces, and changes nothing else.

WHAT CHANGES. `Encoder` returns (batch, sites, d) and every auxiliary head in `wm_thesis.py`
collapses it with `.mean(1)` before use:

    inverse   m.inv(cat([Za.mean(1), Zb.mean(1)]))      -> (batch, sites + residues)
    dynamics  Za + m.dyn(cat([Za.mean(1), a]))[:, None] -- ONE delta, broadcast to every
              position, so the head literally cannot represent "position 7 changed"

The per-position heads keep the same hidden width and nonlinearity and read the uncollapsed
latent:

    inverse   h = inv_pp(cat([Za, Zb], -1))             -> (batch, sites, 2d)
              position logits = Linear(2d -> 1) per site
              residue  logits = sum_sites softmax(position logits) * Linear(2d -> R)
    dynamics  Za + dyn_pp(cat([Za, broadcast(a)], -1))  -> a delta PER POSITION

THE REWARD HEAD IS UNTOUCHED in every arm but the two `-attn` ones, so precision@100 is
measured on exactly the quantity Phase 10 measured. The per-position inverse head has FEWER
parameters than the pooled one it replaces (71,189 against 79,156 at d = 128), so it cannot
win on capacity.

Arms with no per-position head construct no extra modules, so `torch.manual_seed(seed)`
followed by `System(d)` consumes an identical RNG stream to `wm_thesis.System(d)`. `direct`,
`inv`, `dyn` and `both` must therefore REPRODUCE the committed ablation numbers to the
digit. They are a harness check, not new data, and `--verify` asserts it.

================================================================================
REGISTERED BEFORE THE RUN. Committed in PREREGISTRATION.md, Amendment 2026-12-02 (b),
in a commit that precedes the one carrying any result from this script.
================================================================================

P1  MECHANISM. The per-position inverse head reaches held-out position accuracy > 0.10
    against chance 0.031, in a majority of cells. (The claim is only that the task becomes
    learnable at all; 0.10 is a judgement, set at ~3x chance.)

P2  HARM REDUCED. Given P1, mean delta precision@100 for `inv-pp` vs `direct` is greater
    than the measured -0.057 of `inv` vs `direct`.

P3  STRONG FORM. `inv-pp` beats `direct` on precision@100 in a majority of the 10 cells.

HOW EACH OUTCOME READS, fixed now so it cannot be chosen later:

  P1 fails   -> per-position latents do not make the anchor's task learnable either. The
               Phase 10 negative stands and strengthens: the objective is the problem.
  P1 holds,
  P3 fails   -> the anchor's task becomes learnable and STILL does not pay. This is the
               strongest available form of the negative, because the fix the project's own
               diagnostic named has been applied and measured. Phase 10's conclusion stands
               with its mechanism corrected.
  P3 holds   -> Phase 10's negative was an artifact of the auxiliary plumbing, not evidence
               against the proposal's objective. §11.1 must be relabelled and the headline
               "the inverse anchor hurts" withdrawn and replaced with "the inverse anchor
               hurts when its head reads a mean-pooled latent".

Secondary, registered but not gating: `dyn-pp` vs `dyn` (same defect, dynamics head);
`inv-pp-grad` (does detaching the target latent matter?); `direct-attn` / `inv-pp-attn` (a
2x2 with the reward head's pooling, which tests whether a per-position anchor can pay while
the reward head still reads a mean).

    BD_DIMS=64,128 BD_SEED_LIST=0,1,2,3,4 python -I scripts/wm_perpos.py
    python -I scripts/wm_perpos.py --verify      # harness check only, no new arms
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wm_thesis as W  # noqa: E402
from biodreamer.eval.potts import PottsLandscape  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"wm_perpos{TAG}.json"
OUT_MD = ROOT / "results" / f"wm_perpos{TAG}.md"
DEV = W.DEV
L, R = W.N_SITES, W.N_RES
DIMS = tuple(int(x) for x in os.environ.get("BD_DIMS", "64,128").split(","))
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else [0, 1, 2, 3, 4]
N_TEST = W.N_TEST
N_PROBE = 6000                      # held-out transitions, as in wm_inv_probe.py
PROBE = os.environ.get("BD_PROBE", "1") == "1"

# name, lam_dyn, lam_inv, pp_dyn, pp_inv, attn_pool, grad_target
ARMS = [
    ("direct", 0.0, 0.0, 0, 0, 0, 0),           # reproduces the ablation
    ("inv", 0.0, 1.0, 0, 0, 0, 0),              # reproduces the ablation -- the loser
    ("inv-pp", 0.0, 1.0, 0, 1, 0, 0),           # THE FIX
    ("inv-pp0.1", 0.0, 0.1, 0, 1, 0, 0),        # swept across three decades, as Phase 3
    ("inv-pp10", 0.0, 10.0, 0, 1, 0, 0),        #   taught this project to do
    ("inv-pp-grad", 0.0, 1.0, 0, 1, 0, 1),      # is the detached target the real culprit?
    ("dyn", 1.0, 0.0, 0, 0, 0, 0),              # reproduces the ablation
    ("dyn-pp", 1.0, 0.0, 1, 0, 0, 0),           # the same defect in the dynamics head
    ("both", 1.0, 1.0, 0, 0, 0, 0),             # reproduces the ablation (dyn+inv)
    ("both-pp", 1.0, 1.0, 1, 1, 0, 0),          # both fixes together
    ("direct-attn", 0.0, 0.0, 0, 0, 1, 0),      # 2x2: does the REWARD head's pooling
    ("inv-pp-attn", 0.0, 1.0, 0, 1, 1, 0),      #   gate the anchor's value?
]
_wa = os.environ.get("BD_ARMS")
if _wa:
    ARMS = [a for a in ARMS if a[0] in _wa.split(",")]

REPRODUCES = {"direct", "inv", "dyn", "both"}   # must match wm_thesis to the digit
_ABL_ARM = {"both": "dyn+inv"}                  # its name there


class System(W.System):
    """`wm_thesis.System` plus per-position auxiliary heads, built only when asked for.

    Constructing nothing extra keeps the RNG stream identical to the parent, which is what
    lets the four reproducing arms be a harness check.
    """

    def __init__(self, d: int, pp_inv: bool = False, pp_dyn: bool = False,
                 attn_pool: bool = False) -> None:
        super().__init__(d)
        self.attn = attn_pool
        if pp_inv:
            # same hidden width (2d) and nonlinearity as the pooled head it replaces
            self.inv_pp = nn.Sequential(nn.Linear(2 * d, 2 * d), nn.GELU())
            self.inv_pp_pos = nn.Linear(2 * d, 1)
            self.inv_pp_res = nn.Linear(2 * d, R)
        if pp_dyn:
            self.dyn_pp = nn.Sequential(nn.Linear(2 * d, 2 * d), nn.GELU(),
                                        nn.Linear(2 * d, d))
        if attn_pool:
            self.pool_q = nn.Linear(d, 1)

    def pool(self, Z: torch.Tensor) -> torch.Tensor:
        if self.attn:
            w = self.pool_q(Z).squeeze(-1).softmax(-1)
            return (w[..., None] * Z).sum(1)
        return Z.mean(1)

    def predict_reward(self, S: torch.Tensor) -> torch.Tensor:
        return self.reward(self.pool(self.enc(S))).squeeze(-1)

    def inverse_pp(self, Za: torch.Tensor, Zb: torch.Tensor):
        """Per-position inverse head. Position is read off each site independently; the
        residue readout is pooled over sites by the position attention, so the answer is
        never gathered at the true position (which would leak the label)."""
        h = self.inv_pp(torch.cat([Za, Zb], -1))            # (B, L, 2d)
        pos_logits = self.inv_pp_pos(h).squeeze(-1)         # (B, L)
        res_per = self.inv_pp_res(h)                        # (B, L, R)
        w = pos_logits.softmax(-1)
        return pos_logits, (w[..., None] * res_per).sum(1)   # (B, L), (B, R)

    def dynamics_pp(self, Za: torch.Tensor, a: torch.Tensor) -> torch.Tensor:
        A = a[:, None, :].expand(-1, Za.shape[1], -1)
        return Za + self.dyn_pp(torch.cat([Za, A], -1))      # a delta PER POSITION


def fit(d, seed, lam_dyn, lam_inv, pp_dyn, pp_inv, attn, grad_target,
        Str, ytr, Sa, Sb, pos, res) -> System:
    torch.manual_seed(seed)
    m = System(d, pp_inv=bool(pp_inv), pp_dyn=bool(pp_dyn),
               attn_pool=bool(attn)).to(DEV)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
    n, bs = len(ytr), 256
    for _ in range(W.EPOCHS):
        idx = torch.randperm(n, device=DEV)
        for k in range(0, n, bs):
            b = idx[k:k + bs]
            opt.zero_grad()
            Z = m.enc(Str[b])
            loss = nn.functional.mse_loss(m.reward(m.pool(Z)).squeeze(-1), ytr[b])
            if lam_dyn or lam_inv:
                jb = idx[k:k + bs] % len(pos)
                Za, Zb_raw = m.enc(Sa[jb]), m.enc(Sb[jb])
                Zb = Zb_raw if grad_target else Zb_raw.detach()
                if lam_dyn:
                    a = W.action_onehot(pos[jb], res[jb])
                    av = m.act(a)
                    if pp_dyn:
                        pred = m.dynamics_pp(Za, av)
                    else:
                        pred = Za + m.dyn(torch.cat([Za.mean(1), av], -1))[:, None, :]
                    # the dynamics TARGET stays detached in every arm: undetaching a
                    # regression target onto its own encoder invites collapse, and that is
                    # a separate question from where the head reads.
                    loss = loss + lam_dyn * nn.functional.mse_loss(pred, Zb_raw.detach())
                if lam_inv:
                    if pp_inv:
                        pl, rl = m.inverse_pp(Za, Zb)
                    else:
                        o = m.inv(torch.cat([Za.mean(1), Zb.mean(1)], -1))
                        pl, rl = o[:, :L], o[:, L:]
                    loss = loss + lam_inv * (
                        nn.functional.cross_entropy(pl, pos[jb])
                        + nn.functional.cross_entropy(rl, res[jb]))
            loss.backward()
            opt.step()
    return m.eval()


@torch.no_grad()
def inverse_accuracy(m, pp_inv, base, hnext, hpos, hres):
    """Held-out accuracy of whichever inverse head the arm trained. For arms with no
    anchor this reads the untrained pooled head, which is the chance-level control the
    probe already reported."""
    ps, rs, zs, bs = [], [], [], 1024
    for k in range(0, len(base), bs):
        Za = m.enc(torch.tensor(base[k:k + bs], device=DEV))
        Zb = m.enc(torch.tensor(hnext[k:k + bs], device=DEV))
        if pp_inv:
            pl, rl = m.inverse_pp(Za, Zb)
        else:
            o = m.inv(torch.cat([Za.mean(1), Zb.mean(1)], -1))
            pl, rl = o[:, :L], o[:, L:]
        ps.append(pl.argmax(-1).cpu().numpy())
        rs.append(rl.argmax(-1).cpu().numpy())
        zs.append(m.pool(Zb).cpu().numpy())
    ap = float((np.concatenate(ps) == hpos).mean())
    ar = float((np.concatenate(rs) == hres).mean())
    return ap, ar, np.concatenate(zs)


def run_cell(d: int, seed: int) -> list[dict]:
    pl = PottsLandscape.random(n_sites=L, n_residues=R, coupling_strength=1.0, seed=seed)
    alpha = list(pl.alphabet)
    rng = np.random.default_rng(seed)
    S = rng.integers(0, R, size=(W.N_TRAIN + N_TEST, L))
    y = pl.fitness_many(["".join(alpha[i] for i in r) for r in S])
    tr, te = slice(0, W.N_TRAIN), slice(W.N_TRAIN, None)

    pos = rng.integers(0, L, size=W.N_TRAIN)
    res = rng.integers(0, R, size=W.N_TRAIN)
    Sb = S[tr].copy()
    Sb[np.arange(W.N_TRAIN), pos] = res
    t = lambda a: torch.tensor(a, device=DEV)  # noqa: E731
    Str, Ste, Sbt, post, rest = t(S[tr]), t(S[te]), t(Sb), t(pos), t(res)
    mu, sd = y[tr].mean(), (y[tr].std() or 1.0)
    ytr = torch.tensor((y[tr] - mu) / sd, dtype=torch.float32, device=DEV)

    # held-out transitions, built exactly as wm_inv_probe.py builds them so the accuracy
    # and probe columns are directly comparable to the committed table
    rng2 = np.random.default_rng(seed + 991)
    base = S[te][:N_PROBE].copy()
    hpos = rng2.integers(0, L, size=len(base))
    hres = rng2.integers(0, R, size=len(base))
    hnext = base.copy()
    hnext[np.arange(len(base)), hpos] = hres

    out = []
    for name, ld, li, pd_, pi, at, gt in ARMS:
        t0 = time.time()
        m = fit(d, seed, ld, li, pd_, pi, at, gt, Str, ytr, Str, Sbt, post, rest)
        with torch.no_grad():
            p = torch.cat([m.predict_reward(Ste[k:k + 4096]).cpu()
                           for k in range(0, N_TEST, 4096)]).numpy()
        ap, ar, Zb = inverse_accuracy(m, pi, base, hnext, hpos, hres)
        probe = float("nan")
        if PROBE:
            nf = len(Zb) // 2
            clf = LogisticRegression(max_iter=300)
            clf.fit(Zb[:nf], hpos[:nf])
            probe = float(clf.score(Zb[nf:], hpos[nf:]))
        sc = W.score(p, y[te])
        out.append({"d": d, "seed": seed, "arm": name, "lam_dyn": ld, "lam_inv": li,
                    "pp_dyn": pd_, "pp_inv": pi, "attn_pool": at, "grad_target": gt,
                    "inv_acc_pos": ap, "inv_acc_res": ar, "position_probe": probe,
                    "chance_pos": 1.0 / L, "chance_res": 1.0 / R,
                    "n_params": sum(q.numel() for q in m.parameters()),
                    **sc, "secs": round(time.time() - t0, 1)})
        print(f"  d={d:3d} s={seed} {name:12s} p@100={sc['precision_at_k']:.3f} "
              f"rho={sc['spearman']:+.3f} inv_pos={ap:.4f} inv_res={ar:.4f} "
              f"probe={probe:.4f} par={out[-1]['n_params']:,} ({out[-1]['secs']}s)",
              flush=True)
        del m
        if DEV.startswith("cuda"):
            torch.cuda.empty_cache()
    return out


def _ablation_truth() -> dict:
    """(d, seed, arm) -> precision@100 from the committed ablation shards."""
    import glob
    truth = {}
    for f in glob.glob(str(ROOT / "results" / "wm_thesis*.json")):
        for r in json.load(open(f)):
            truth.setdefault((r["d"], r["seed"], r["arm"]), r["precision_at_k"])
    return truth


def verify(rows: list[dict]) -> list[str]:
    """The reproducing arms must match the ablation to the digit, or the harness differs
    from the one that produced the result this experiment is arguing with."""
    truth, lines, bad = _ablation_truth(), [], 0
    for r in rows:
        if r["arm"] not in REPRODUCES:
            continue
        k = (r["d"], r["seed"], _ABL_ARM.get(r["arm"], r["arm"]))
        if k not in truth:
            continue
        ok = abs(truth[k] - r["precision_at_k"]) < 1e-9
        bad += not ok
        lines.append(f"  {'ok  ' if ok else 'FAIL'} d={k[0]} seed={k[1]} {k[2]:8s} "
                     f"ablation={truth[k]:.3f} here={r['precision_at_k']:.3f}")
    lines.append(f"  {len(lines)} reproducing cells checked, {bad} mismatched")
    return lines


def main() -> None:
    if "--verify" in sys.argv:
        global ARMS
        ARMS = [a for a in ARMS if a[0] in REPRODUCES]
    rows = []
    for d in DIMS:
        for s in SEEDS:
            rows.extend(run_cell(d, s))
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")
    lines = verify(rows)
    print("\n".join(["", "harness check against the committed ablation:"] + lines))
    print(f"wrote {OUT_JSON.relative_to(ROOT)}")
    if "--verify" in sys.argv and any(l.startswith("  FAIL") for l in lines):
        # PREREGISTRATION.md says --verify ASSERTS the reproduction, so it has to fail loudly.
        raise SystemExit("harness check failed: the reproducing arms do not match the "
                         "committed ablation, so no conclusion may be drawn")


if __name__ == "__main__":
    main()
