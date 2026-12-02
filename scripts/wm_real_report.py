"""Pool the HIS3 world-model shards into one paired verdict.

`wm_real.py` runs one seed per process, so each shard's own report pairs arms within a
single seed and cannot say anything about variance across seeds. This merges them and
reports the paired delta against `direct` within each (seed, budget) cell, which is the
same statistic `wm_report.py` applies to the synthetic runs -- so the real-protein and
synthetic verdicts are stated in the same currency and can be compared directly.

    python -I scripts/wm_real_report.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "wm_real.md"
ARMS = ["direct", "dyn", "inv", "sig0.1", "all-sig0.1"]
REFS = ["additive-ridge", "factorised-r32"]


def main() -> None:
    rows = []
    for p in sorted((ROOT / "results").glob("wm_real_d*.json")):
        rows += json.load(p.open())
    if not rows:
        print("  no wm_real shards yet")
        return
    budgets = sorted({r["budget"] for r in rows})
    seeds = sorted({r["seed"] for r in rows})
    dims = sorted({r["d"] for r in rows if r["d"]})
    print(f"  {len(rows)} runs, seeds={seeds}, budgets={budgets}, dims={dims}")

    T = ["# Does the world-model verdict hold on a real protein?", "",
         "`results/wm_objectives.md` ablated the proposal's objectives on a synthetic "
         "Potts landscape and found the inverse-dynamics anchor costs about 0.06 "
         "precision@100, the full stack losing at every SIGReg weight across three "
         "decades, and SIGReg alone inside the noise. Potts couplings are exactly "
         "pairwise and real epistasis is not, so that is too weak a place to retire a "
         "proposal's central idea.", "",
         "HIS3 (`HIS7_YEAST_Pokusaeva_2019`): 496,137 measured variants over **171 "
         "positions**, orders 1-28, held-out 20,000. The dynamics and inverse objectives "
         "are self-supervised on single-substitution pairs and need no fitness label, so "
         f"they transfer unchanged. Encoder width d={dims[0] if dims else '?'}, "
         f"{len(seeds)} seeds, equal optimiser steps at every budget.", "",
         "| N measured | " + " | ".join(REFS + ARMS) + " |",
         "|---:|" + "---:|" * (len(REFS) + len(ARMS))]
    for b in budgets:
        cs = []
        for k in REFS + ARMS:
            v = [r["precision_at_k"] for r in rows
                 if r["budget"] == b and r["arm"] == k]
            cs.append(f"{np.mean(v):.3f}" if v else "—")
        T.append(f"| {b:,} | " + " | ".join(cs) + " |")

    base = {(r["seed"], r["budget"]): r["precision_at_k"]
            for r in rows if r["arm"] == "direct"}
    T += ["", "Paired against `direct`, the reward loss alone, within each (seed, budget) "
          "cell:", "", "| arm | mean Δ p@100 | cells > 0 | Wilcoxon p |",
          "|---|---:|---:|---:|"]
    for a in ARMS:
        if a == "direct":
            continue
        d = [r["precision_at_k"] - base[(r["seed"], r["budget"])] for r in rows
             if r["arm"] == a and (r["seed"], r["budget"]) in base]
        if not d:
            continue
        p = (wilcoxon(d).pvalue if len(d) >= 6 and any(x != 0 for x in d)
             else float("nan"))
        ps = f"{p:.3f}" if p == p else "n/a"
        T.append(f"| {a} | {np.mean(d):+.4f} | {sum(x > 0 for x in d)}/{len(d)} | {ps} |")

    rho = {}
    for k in REFS + ARMS:
        v = [r["spearman"] for r in rows if r["arm"] == k]
        if v:
            rho[k] = float(np.mean(v))
    T += ["", "Mean global Spearman over the same runs, for contrast with precision@100: "
          + ", ".join(f"`{k}` {v:+.3f}" for k, v in rho.items()) + ". This is the "
          "disagreement Phase 9 was about -- a model can rank the whole landscape well "
          "and still put nothing from the true top 100 in its own top 100.", ""]
    OUT.write_text("\n".join(T) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
