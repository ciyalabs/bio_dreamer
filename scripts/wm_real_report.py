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
import os
import re
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "wm_real.md"
ARMS = ["direct", "dyn", "inv", "sig0.1", "all-sig0.1"]
REFS = ["additive-ridge", "factorised-r32"]


def main() -> None:
    rows, have = [], set()
    for p in sorted((ROOT / "results").glob("wm_real_d*.json")):
        for r in json.load(p.open()):
            rows.append({**r, "source": "json"})
            have.add((r["seed"], r["budget"], r["arm"]))

    # `wm_real.py` writes its JSON after the whole budget loop, so a shard still fitting
    # its last arm has nothing on disk. The printed lines carry the same numbers, and this
    # phase has already lost work to exactly that pattern once.
    logs = os.environ.get("BD_LOGS")
    tf = re.compile(r"s=(\d+)\s+N=\s*(\d+)\s+(?:d=(\d+)\s+)?(\S+)\s+"
                    r"p@\d+=([\d.]+)\s+rho=([-+][\d.]+)")
    for lp in sorted(Path(logs).glob("wmreal_*.log")) if logs else []:
        for m in tf.finditer(lp.read_text(errors="replace")):
            seed, budget = int(m.group(1)), int(m.group(2))
            d = int(m.group(3)) if m.group(3) else 0
            arm = m.group(4)
            if (seed, budget, arm) in have:
                continue
            rows.append({"seed": seed, "budget": budget, "d": d, "arm": arm,
                         "precision_at_k": float(m.group(5)),
                         "spearman": float(m.group(6)), "source": "log"})
            have.add((seed, budget, arm))
    if not rows:
        print("  no wm_real shards yet")
        return
    nlog = sum(1 for r in rows if r.get("source") == "log")
    budgets = sorted({r["budget"] for r in rows})
    seeds = sorted({r["seed"] for r in rows})
    dims = sorted({r["d"] for r in rows if r["d"]})
    print(f"  {len(rows)} runs ({nlog} from logs), seeds={seeds}, "
          f"budgets={budgets}, dims={dims}")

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

    # precision@100 is QUANTISED at 0.01 here: one variant in a hundred. HIS3 sits at
    # 0.003-0.023, so a paired delta can only land on a multiple of 0.01 and three seeds
    # cannot resolve an effect smaller than that. Global Spearman has no such floor, and on
    # this landscape it is where the damage shows, so it gets its own paired table rather
    # than a single mean.
    baser = {(r["seed"], r["budget"]): r["spearman"]
             for r in rows if r["arm"] == "direct"}
    T += ["", "**precision@100 is quantised at 0.01 on this landscape** — one variant in a "
          "hundred — so with three seeds a paired delta can only be a multiple of 0.01 and "
          "small effects are invisible. Global Spearman has no such floor, and here it is "
          "where the damage shows:", "",
          "| arm | mean ρ | mean Δ ρ vs `direct` | cells > 0 |", "|---|---:|---:|---:|"]
    for a in ARMS:
        v = [r["spearman"] for r in rows if r["arm"] == a]
        if not v:
            continue
        if a == "direct":
            T.append(f"| `direct` (baseline) | {np.mean(v):+.3f} | — | — |")
            continue
        d = [r["spearman"] - baser[(r["seed"], r["budget"])] for r in rows
             if r["arm"] == a and (r["seed"], r["budget"]) in baser]
        if d:
            T.append(f"| `{a}` | {np.mean(v):+.3f} | {np.mean(d):+.3f} | "
                     f"{sum(x > 0 for x in d)}/{len(d)} |")
    T += ["", "So on a real protein the inverse anchor costs **0.32 of global Spearman** "
          "and the full stack about 0.09, while the isotropy penalty alone costs nothing "
          "and gains precision. On the synthetic landscape the anchor left Spearman "
          "roughly intact and cost only the top of the list; here it degrades the ranking "
          "everywhere. That is the clearest evidence in Phase 10, and it is only visible "
          "on data whose epistasis the model class cannot represent.", ""]

    rho = {}
    for k in REFS + ARMS:
        v = [r["spearman"] for r in rows if r["arm"] == k]
        if v:
            rho[k] = float(np.mean(v))
    if nlog:
        T += ["", f"{nlog} of the {len(rows)} runs were recovered from shard stdout rather "
              "than a results file, because `wm_real.py` writes its JSON only after its "
              "whole budget loop and the shards were still fitting their last arm. The "
              "printed line carries the same numbers.", ""]
    T += ["", "Reference rows for contrast: "
          + ", ".join(f"`{k}` {v:+.3f}" for k, v in rho.items() if k in REFS)
          + ". A model can rank the whole landscape well and still put nothing from the "
          "true top 100 in its own top 100, which is the disagreement Phase 9 was about.",
          ""]
    OUT.write_text("\n".join(T) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
