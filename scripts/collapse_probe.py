"""Step 3.2 — does the low-rank latent actually LOSE the state, or only reshape it?

`rank_preserved_vs_input` is `effective_rank(latent rows) / effective_rank(input rows)`,
and effective rank is `exp(entropy of the normalised eigenspectrum)`. That is a measure of
how FLAT the spectrum is, not of how much information the rows carry. A linear map can
keep every direction and still sharpen the spectrum arbitrarily, which would read as
collapse. The five fix arms measured a monotone trade-off -- every gain in preserved rank
cost one-step accuracy and reward fit -- so the question of which quantity the gate should
have been reading is now the whole question.

This probe asks the information question directly, with no retraining:

  decode_r2      held-out R^2 of a LINEAR map from the trained latent back to the 1280-d
                 input row. Collapse destroys information and cannot be undone by any
                 linear map; spectral sharpening is undone by one.
  pc_recovery    fraction of the input's leading principal components (as many as its
                 effective rank) recovered at held-out R^2 >= 0.5. This separates the two
                 mechanisms: reshaping keeps the profile flat across PCs, information loss
                 makes it fall off with PC index.

Both are measured on REAL rows from the positional cache, on a held-out row split, with
a random projection of the same rows as the reference point.

    python scripts/collapse_probe.py

The thresholds and the calibration requirement are registered in PREREGISTRATION.md
BEFORE this was run. The probe is only admissible as a replacement for the rank clause if
it FAILS the registered baselines already known to have collapsed (CAPSD's rank-1 latent,
and the three assays whose reward head went constant). A test that passes those detects
nothing.
"""

from __future__ import annotations

import argparse
import glob
import json
import math
from pathlib import Path

import numpy as np
import torch

from biodreamer.world_model import ResidueWorldModelB
from biodreamer.world_model.collapse import effective_rank

CACHE = Path("data/processed/positional_cache")
BACKBONE = "westlake-repl_SaProt_650M_AF2"


def rows_for(assay: str, n_rows: int, seed: int) -> np.ndarray:
    """Real per-residue rows: the wild type's, plus every cached per-variant row."""
    d = np.load(CACHE / f"{BACKBONE}__{assay}.npz", allow_pickle=True)
    r = np.concatenate([np.asarray(d["wt_latent"], np.float32),
                        np.asarray(d["pos_latents"], np.float32)], 0)
    rng = np.random.default_rng(seed)
    if len(r) > n_rows:
        r = r[rng.choice(len(r), n_rows, replace=False)]
    return r


def decodability(h: np.ndarray, z: np.ndarray, n_pcs: int,
                 seed: int = 0) -> tuple[float, float, list[float]]:
    """Held-out linear decodability of input rows `z` from latent rows `h`.

    Returns (total R^2, fraction of the top `n_pcs` input PCs at R^2 >= 0.5, the profile).
    Ridge is relative to the latent's own scale and only conditions the solve -- a
    collapsed latent is genuinely singular and must stay unsolvable, not be rescued.
    """
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(h))
    cut = int(0.7 * len(h))
    itr, ite = idx[:cut], idx[cut:]

    h64, z64 = h.astype(np.float64), z.astype(np.float64)
    hm, zm = h64[itr].mean(0), z64[itr].mean(0)
    htr, ztr = h64[itr] - hm, z64[itr] - zm
    hte, zte = h64[ite] - hm, z64[ite] - zm

    g = htr.T @ htr
    # The ridge is relative to the latent's own scale so it only conditions the solve.
    # The absolute floor matters for exactly the case this probe is built to catch: a
    # FULLY collapsed latent centres to all-zeros, making `trace(g)` zero too, so a purely
    # relative ridge is itself zero and the solve raises. The floor keeps that case
    # solvable and sends it to w = 0, i.e. R^2 = 0 -- undecodable, which is the truth.
    # It is 1e-12 against a trace of ~1e6 on real rows, so it rescues nothing else.
    lam = 1e-8 * np.trace(g) / g.shape[0] + 1e-12
    w = np.linalg.solve(g + lam * np.eye(g.shape[0]), htr.T @ ztr)
    pred = hte @ w

    sse = float(((zte - pred) ** 2).sum())
    sst = float((zte ** 2).sum())
    r2 = 1.0 - sse / sst if sst > 0 else float("nan")

    # per-PC profile, in the INPUT's own principal basis, fitted on the train rows only
    _, _, vt = np.linalg.svd(ztr, full_matrices=False)
    basis = vt[:n_pcs].T
    t, p = zte @ basis, pred @ basis
    denom = (t ** 2).sum(0)
    prof = [float(1.0 - ((t[:, j] - p[:, j]) ** 2).sum() / denom[j]) if denom[j] > 0
            else float("nan") for j in range(n_pcs)]
    recov = float(np.mean([v >= 0.5 for v in prof]))
    return r2, recov, prof


@torch.no_grad()
def probe_one(ckpt: Path, n_rows: int, seed: int) -> dict:
    ck = torch.load(ckpt, map_location="cpu", weights_only=False)
    cfg, assay, length = ck["config"], ck["assay"], ck["length"]
    z = rows_for(assay, n_rows, seed)

    model = ResidueWorldModelB(
        d_in=z.shape[1], d_model=cfg["d_model"], length=length,
        latent_norm=cfg.get("latent_norm", False),
        adapter_mode=cfg.get("adapter", "free"),
        recon=cfg.get("recon_weight", 0.0) > 0,
        seed=cfg["seed"],
    )
    model.load_state_dict(ck["model"], strict=False)
    model.eval()

    h = model.adapter(torch.from_numpy(z)).numpy()
    zr, hr = effective_rank(z), effective_rank(h)
    n_pcs = max(10, int(math.ceil(zr)))
    r2, recov, prof = decodability(h, z, n_pcs, seed)

    # reference point: a random projection of the SAME rows, same width
    g = torch.Generator().manual_seed(seed)
    rp = torch.randn(z.shape[1], h.shape[1], generator=g) / math.sqrt(z.shape[1])
    hrand = (torch.from_numpy(z) @ rp).numpy()
    r2_rand, recov_rand, _ = decodability(hrand, z, n_pcs, seed)

    return {
        "checkpoint": str(ckpt), "assay": assay,
        "input_effective_rank": zr, "latent_effective_rank": hr,
        "rank_preserved_vs_input": hr / zr,
        "n_rows": int(len(z)), "n_pcs": n_pcs,
        "decode_r2": r2, "pc_recovery": recov, "pc_profile": prof,
        "decode_r2_random_projection": r2_rand,
        "pc_recovery_random_projection": recov_rand,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--globs", nargs="+", default=[
        "results/pod_phase3_fix/ck_*/wm_residue__*.pt",
        "results/pod_phase3/checkpoints/wm_residue__*.pt",
        "results/pod_phase3/checkpoints_baseline/wm_residue__*.pt",
    ])
    ap.add_argument("--n-rows", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="results/collapse_probe.json")
    args = ap.parse_args()

    paths = sorted({Path(p) for g in args.globs for p in glob.glob(g)})
    print(f"{len(paths)} checkpoints, {args.n_rows} rows each\n")
    hdr = (f"{'run':<34}{'assay':<9}{'in.rank':>8}{'lat.rank':>9}{'preserv':>8}"
           f"{'decode R2':>10}{'PC recov':>9}{'(rand proj R2)':>15}")
    print(hdr)
    print("-" * len(hdr))

    out = []
    for p in paths:
        try:
            r = probe_one(p, args.n_rows, args.seed)
        except FileNotFoundError as e:
            print(f"{p.parent.name:<34} SKIPPED (no cache): {e}")
            continue
        out.append(r)
        tag = p.parent.name if p.parent.name.startswith(("ck_", "checkpoints")) \
            else p.parent.name
        print(f"{tag:<34}{r['assay'].split('_')[0]:<9}"
              f"{r['input_effective_rank']:>8.1f}{r['latent_effective_rank']:>9.1f}"
              f"{r['rank_preserved_vs_input']:>8.3f}{r['decode_r2']:>10.3f}"
              f"{r['pc_recovery']:>9.3f}{r['decode_r2_random_projection']:>15.3f}")

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=2))
    print(f"\nwrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
