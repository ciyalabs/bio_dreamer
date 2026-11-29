"""Step 3.2 — where in the adapter is the input's effective rank lost?

The gate reads `effective_rank(latent rows) / effective_rank(input rows)`. The seven-assay
run measured 0.28-0.44 against a required 0.70. That number says the rank is gone; it does
not say where. This pushes REAL per-residue rows through the TRAINED adapters one stage at
a time and compares against the same architecture at random initialisation.

Nothing is retrained: this is a question about the map, not about optimisation. It needs
only the positional cache and the checkpoints, both of which a finished run leaves behind.

    python scripts/where_rank_dies.py

Finding (2026-11-29): the untrained adapter preserves 0.71-0.79 -- it would CLEAR the 0.7
gate before any training -- and the trained one preserves 0.23-0.41. The loss happens
inside the two Linear layers; GELU restores rank rather than destroying it. So the failure
is optimisation driving those matrices low-rank, not a capacity ceiling, and 0.70 is a
well-calibrated bar rather than an unreachable one.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

from biodreamer.world_model.collapse import effective_rank

CACHE = Path("data/processed/positional_cache")
BACKBONE = "westlake-repl_SaProt_650M_AF2"


def rows_for(assay: str, n_rows: int, rng) -> np.ndarray:
    """Real per-residue rows: the wild type's, plus every cached per-variant row."""
    d = np.load(CACHE / f"{BACKBONE}__{assay}.npz", allow_pickle=True)
    r = np.concatenate([np.asarray(d["wt_latent"], np.float32),
                        np.asarray(d["pos_latents"], np.float32)], 0)
    if len(r) > n_rows:
        r = r[rng.choice(len(r), n_rows, replace=False)]
    return r


@torch.no_grad()
def stage_ranks(sd: dict, x: torch.Tensor) -> dict[str, float]:
    """Effective rank after each stage of a `free`-mode adapter."""
    out = {}
    h = x @ sd["adapter.0.weight"].T + sd["adapter.0.bias"]
    out["1 Linear 1280->512"] = effective_rank(h.numpy())
    h = nn.functional.gelu(h)
    out["2 GELU"] = effective_rank(h.numpy())
    h = h @ sd["adapter.2.weight"].T + sd["adapter.2.bias"]
    out["3 Linear 512->256"] = effective_rank(h.numpy())
    if "adapter.3.weight" in sd:
        h = nn.functional.layer_norm(h, (h.shape[-1],),
                                     sd["adapter.3.weight"], sd["adapter.3.bias"])
        out["4 LayerNorm"] = effective_rank(h.numpy())
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--assays", nargs="*", default=[
        "D7PM05_CLYGR_Somermeyer_2022", "GFP_AEQVI_Sarkisyan_2016",
        "Q6WV12_9MAXI_Somermeyer_2022", "CAPSD_AAV2S_Sinai_2021"])
    ap.add_argument("--results", default="results/pod_phase3")
    ap.add_argument("--rows", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    res = Path(args.results)
    print(f"{'assay':<10} {'stage':<30} {'eff rank':>9} {'/ input':>8}")
    print("-" * 61)
    for a in args.assays:
        x = torch.from_numpy(rows_for(a, args.rows, rng))
        zr = effective_rank(x.numpy())
        print(f"{a.split('_')[0]:<10} {'0 INPUT (1280-d rows)':<30} {zr:>9.1f} {1.0:>8.3f}")
        for tag, sub in (("trained +LN", "checkpoints"),
                         ("trained registered", "checkpoints_baseline")):
            p = res / sub / f"wm_residue__{a}.pt"
            if not p.exists():
                continue
            sd = torch.load(p, map_location="cpu", weights_only=False)["model"]
            for k, v in stage_ranks(sd, x).items():
                print(f"{'':<10} {tag + ' ' + k:<30} {v:>9.1f} {v / zr:>8.3f}")
        torch.manual_seed(args.seed)
        fresh = nn.Sequential(nn.Linear(1280, 512), nn.GELU(),
                              nn.Linear(512, 256), nn.LayerNorm(256))
        sd = {f"adapter.{i}.{n}": q.detach()
              for i, m in enumerate(fresh) for n, q in m.named_parameters()}
        for k, v in stage_ranks(sd, x).items():
            print(f"{'':<10} {'UNTRAINED ' + k:<30} {v:>9.1f} {v / zr:>8.3f}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
