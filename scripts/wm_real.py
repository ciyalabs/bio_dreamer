"""Does the world-model ablation's verdict hold on a real protein?

`results/wm_thesis_abl_d*.md` ablated the proposal's three objectives on a synthetic Potts
landscape and found the inverse-dynamics anchor costs ~0.06 precision@100, the full stack
loses at every SIGReg weight across three decades, and SIGReg alone is inside the noise.
A synthetic landscape is a weak place to retire a proposal's central idea, because Potts
couplings are exactly pairwise and real epistasis is not.

So the same five arms run again on HIS3 (`HIS7_YEAST_Pokusaeva_2019`): 496,137 measured
variants over 171 positions at mutation orders 1-28, the largest real landscape this
project has. Nothing about the objectives is synthetic -- latent dynamics and the inverse
anchor are self-supervised on (sequence, substitution, sequence') triples, which can be
generated from any sequence without knowing its fitness -- so the arms transfer unchanged.

Two reference rows anchor the absolute numbers, from `results/his3_scale.md`: one-hot
additive ridge, and the rank-32 factorised model that was this project's best at this
scale. If the transformer loses to them outright, the ablation is a statement about an
architecture nobody should use, and that is worth knowing too.

Optimiser steps are held constant across training budgets rather than epochs, so a larger
budget buys data and not also more gradient updates.

    BD_DIMS=128 BD_BUDGETS=2000,8000,32000 python -I scripts/wm_real.py
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

import his3_scale_test as H  # noqa: E402
import wm_thesis as W  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"wm_real{TAG}.json"
OUT_MD = ROOT / "results" / f"wm_real{TAG}.md"
DEV = W.DEV

DIMS = tuple(int(x) for x in os.environ.get("BD_DIMS", "128").split(","))
BUDGETS = tuple(int(x) for x in os.environ.get("BD_BUDGETS", "2000,8000,32000").split(","))
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(3))
STEP_TARGET = int(os.environ.get("BD_STEPS", "6000"))
N_TEST = 20000
TOPK = 100
REFS = os.environ.get("BD_REFS", "1") == "1"

ARMS = [a for a in W.ARMS if a[0] in
        os.environ.get("BD_ARMS", "direct,dyn,inv,sig0.1,all-sig0.1").split(",")]


def score(pred, y) -> dict:
    k = min(TOPK, len(y))
    top = set(np.argsort(-y)[:k].tolist())
    return {"precision_at_k": len([i for i in np.argsort(-pred)[:k] if i in top]) / k,
            "spearman": float(spearmanr(pred, y).statistic)}


def main() -> None:
    S, y, L, R = H.load()
    W.N_SITES, W.N_RES, W.TOPK = L, R, TOPK
    print(f"  HIS3: {len(y):,} variants, {L} positions, {R} residues, dev={DEV}", flush=True)
    print(f"  arms: {[a[0] for a in ARMS]}  dims={DIMS}  budgets={BUDGETS}", flush=True)

    rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        perm = rng.permutation(len(y))
        te, pool = perm[:N_TEST], perm[N_TEST:]
        Ste_np, yte = S[te], y[te]

        for budget in BUDGETS:
            tr = pool[:budget]
            Str_np, ytr_np = S[tr], y[tr]
            # self-supervised transitions: one substitution from each training sequence
            pos = rng.integers(0, L, size=budget)
            res = rng.integers(0, R, size=budget)
            Sb_np = Str_np.copy()
            Sb_np[np.arange(budget), pos] = res

            t = lambda a: torch.tensor(a, device=DEV)  # noqa: E731
            Str, Ste = t(Str_np), t(Ste_np)
            mu, sd = ytr_np.mean(), (ytr_np.std() or 1.0)
            ytr = torch.tensor((ytr_np - mu) / sd, dtype=torch.float32, device=DEV)
            # equal gradient updates at every budget
            W.EPOCHS = max(1, round(STEP_TARGET / math.ceil(budget / 256)))

            if REFS:
                p = H.ridge_predict(H.onehot(Str_np, R), ytr_np, H.onehot(Ste_np, R))
                rows.append({"seed": seed, "budget": budget, "d": 0, "arm": "additive-ridge",
                             "n_params": L * R, **score(p, yte)})
                print(f"  s={seed} N={budget:6d} {'additive-ridge':14s} "
                      f"p@{TOPK}={rows[-1]['precision_at_k']:.3f} "
                      f"rho={rows[-1]['spearman']:+.3f}", flush=True)
                H.DEV, H.EPOCHS = DEV, 1500
                m = H.fit_factorised(Str_np, ytr_np, L, R, 32, seed)
                with torch.no_grad():
                    p = m(torch.tensor(Ste_np, device=DEV)).cpu().numpy()
                rows.append({"seed": seed, "budget": budget, "d": 0,
                             "arm": "factorised-r32", "n_params": L * R * 33,
                             **score(p, yte)})
                print(f"  s={seed} N={budget:6d} {'factorised-r32':14s} "
                      f"p@{TOPK}={rows[-1]['precision_at_k']:.3f} "
                      f"rho={rows[-1]['spearman']:+.3f}", flush=True)

            for d in DIMS:
                for arm, ld, li, ls, lr in ARMS:
                    t0 = time.time()
                    m = W.fit(ld, li, ls, d, Str, ytr, t(Str_np), t(Sb_np),
                              t(pos), t(res), seed, lam_rec=lr)
                    with torch.no_grad():
                        p = torch.cat([m.predict_reward(Ste[k:k + 2048]).cpu()
                                       for k in range(0, len(Ste), 2048)]).numpy()
                    rows.append({"seed": seed, "budget": budget, "d": d, "arm": arm,
                                 "lam_dyn": ld, "lam_inv": li, "lam_sig": ls,
                                 "lam_rec": lr, "epochs": W.EPOCHS,
                                 "n_params": sum(q.numel() for q in m.parameters()),
                                 **score(p, yte)})
                    print(f"  s={seed} N={budget:6d} d={d} {arm:14s} "
                          f"p@{TOPK}={rows[-1]['precision_at_k']:.3f} "
                          f"rho={rows[-1]['spearman']:+.3f} "
                          f"({time.time() - t0:.0f}s)", flush=True)
                    del m
                    if DEV == "cuda":
                        torch.cuda.empty_cache()
            OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    kinds = ([] if not REFS else ["additive-ridge", "factorised-r32"]) + \
        [a[0] for a in ARMS]
    Lx = ["# Does the world-model ablation's verdict hold on a real protein?", "",
          f"HIS3 (`HIS7_YEAST_Pokusaeva_2019`): {len(y):,} measured variants over **{L} "
          f"positions**, orders 1-28. Held-out {N_TEST:,}. Encoder width "
          f"d={','.join(str(x) for x in DIMS)}, {len(SEEDS)} seeds, "
          f"~{STEP_TARGET:,} optimiser steps at every budget. The dynamics and inverse "
          "objectives are self-supervised on single-substitution pairs, so they need no "
          "fitness label and transfer from the synthetic test unchanged.", "",
          "| N | " + " | ".join(kinds) + " |", "|---:|" + "---:|" * len(kinds)]
    for b in BUDGETS:
        cells = []
        for k in kinds:
            v = [r["precision_at_k"] for r in rows if r["budget"] == b and r["arm"] == k]
            cells.append(f"{np.mean(v):.3f}" if v else "—")
        Lx.append(f"| {b:,} | " + " | ".join(cells) + " |")
    Lx += ["", "Paired per-cell deltas against `direct`, the reward loss alone:", "",
           "| arm | mean Δ p@100 | cells positive |", "|---|---:|---:|"]
    base = {(r["seed"], r["budget"], r["d"]): r["precision_at_k"]
            for r in rows if r["arm"] == "direct"}
    for arm, *_ in ARMS:
        if arm == "direct":
            continue
        ds = [r["precision_at_k"] - base[(r["seed"], r["budget"], r["d"])]
              for r in rows if r["arm"] == arm
              and (r["seed"], r["budget"], r["d"]) in base]
        if ds:
            Lx.append(f"| {arm} | {np.mean(ds):+.3f} | "
                      f"{sum(x > 0 for x in ds)}/{len(ds)} |")
    Lx += ["", "Scored on precision@100, the quantity a planner reads "
           "(`results/precision_translation.md` puts the bar for planning to beat "
           "measuring at ~0.35).", ""]
    OUT_MD.write_text("\n".join(Lx) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
