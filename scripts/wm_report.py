"""Merge every world-model objective shard into one verdict on the proposal's thesis.

Shards are written by `wm_thesis.py` under different `BD_TAG`s -- an objective ablation
with a SIGReg weight sweep at two widths, and a capacity sweep at four widths -- because
they were run as separate processes on one GPU. This collapses them into the two tables
that answer the question, and reports paired statistics rather than arm means, since every
arm in a cell shares that cell's landscape, split, seed and initialisation.

    python -I scripts/wm_report.py
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "wm_objectives.md"
METRIC = "precision_at_k"
# "wm" is the first sweep's arm: the proposal's own weighting, picked before the
# ablation existed. It is λ_dyn=1, λ_inv=1, λ_sig=10 -- identical to "all-sig10".
ORDER = ["direct", "dyn", "inv", "dyn+inv", "sig0.1", "sig1", "sig10",
         "all-sig0.1", "all-sig1", "all-sig10", "wm"]


def load() -> list[dict]:
    rows = []
    for p in sorted((ROOT / "results").glob("wm_thesis*.json")):
        tag = p.stem.replace("wm_thesis", "").lstrip("_") or "base"
        for r in json.load(p.open()):
            rows.append({**r, "shard": tag})
    return rows


def paired(rows, arm) -> list[float]:
    """Δ against `direct` within each (shard, d, seed) cell."""
    base = {(r["shard"], r["d"], r["seed"]): r[METRIC]
            for r in rows if r["arm"] == "direct"}
    return [r[METRIC] - base[(r["shard"], r["d"], r["seed"])]
            for r in rows if r["arm"] == arm
            and (r["shard"], r["d"], r["seed"]) in base]


def main() -> None:
    rows = load()
    shards = sorted({r["shard"] for r in rows})
    dims = sorted({r["d"] for r in rows})
    print(f"  {len(rows)} runs, shards={shards}, dims={dims}")

    arms = [a for a in ORDER if any(r["arm"] == a for r in rows)]
    L = ["# Do the proposal's world-model objectives earn their place?", "",
         "The proposal trains the encoder with three auxiliary objectives on top of the "
         "supervised reward loss: latent-dynamics prediction, an inverse-dynamics anchor "
         "and SIGReg. Nothing in the project had tested whether they help, because every "
         "earlier experiment used a frozen encoder or none. These runs vary the objective "
         "and hold the architecture, parameter budget, data budget, optimiser and seed "
         "fixed.", "",
         "The encoder is a transformer by necessity. With a per-residue lookup table the "
         "next latent is the current one with a single row swapped, so dynamics "
         "prediction is trivial and the anchor has nothing to learn; the test would pass "
         "vacuously.", "",
         "Scored on precision@100 -- what a planner reads, and what Phase 9 showed ranks "
         "model classes correctly where global Spearman ranks them backwards.", "",
         "## Which objective is responsible?", "",
         "Δ is paired within each (shard, width, seed) cell, so every number compares two "
         "runs that differ only in the loss.", "",
         "| arm | λ_dyn | λ_inv | λ_sig | mean Δ p@100 | cells > 0 | Wilcoxon p |",
         "|---|---:|---:|---:|---:|---:|---:|"]
    lam = {r["arm"]: (r.get("lam_dyn"), r.get("lam_inv"), r.get("lam_sig"))
           for r in rows}
    for a in arms:
        if a == "direct":
            n = len([r for r in rows if r["arm"] == "direct"])
            L.append(f"| direct (baseline) | 0 | 0 | 0 | — | — | n={n} |")
            continue
        d = paired(rows, a)
        if not d:
            continue
        p = wilcoxon(d).pvalue if len(d) >= 6 and any(x != 0 for x in d) else float("nan")
        ld, li, ls = lam[a]
        flag = "**" if np.mean(d) > 0 else ""
        L.append(f"| {a} | {ld:g} | {li:g} | {ls:g} | {flag}{np.mean(d):+.4f}{flag} | "
                 f"{sum(x > 0 for x in d)}/{len(d)} | "
                 f"{p:.3f}" + (" |" if p == p else " (n/a) |"))

    L += ["", "## Does capacity change the verdict?", "",
          "The proposal fixed d=128 from one measurement on a frozen encoder. If the "
          "auxiliary objectives are a regulariser that a small encoder needs and a large "
          "one does not, the penalty should shrink with width.", "",
          "| arm | " + " | ".join(f"d={d}" for d in dims) + " |",
          "|---|" + "---:|" * len(dims)]
    base_d = {}
    for d in dims:
        v = [r[METRIC] for r in rows if r["d"] == d and r["arm"] == "direct"]
        base_d[d] = float(np.mean(v)) if v else float("nan")
    L.append("| direct (absolute) | " + " | ".join(
        f"{base_d[d]:.3f}" if base_d[d] == base_d[d] else "—" for d in dims) + " |")
    for a in arms:
        if a == "direct":
            continue
        cells = []
        for d in dims:
            sub = [r for r in rows if r["d"] == d]
            dd = paired(sub, a)
            cells.append(f"{np.mean(dd):+.3f}" if dd else "—")
        if all(c == "—" for c in cells):
            continue
        L.append(f"| {a} (Δ) | " + " | ".join(cells) + " |")

    nseed = defaultdict(set)
    for r in rows:
        nseed[r["d"]].add((r["shard"], r["seed"]))
    L += ["", "Cells per width: " + ", ".join(f"d={d}: {len(nseed[d])}" for d in dims)
          + f". Total runs: {len(rows):,}.", ""]
    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
