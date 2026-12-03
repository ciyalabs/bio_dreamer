"""E-A: does the rank-correlation metric invert model-class ordering across the benchmark?

Registered in PREREGISTRATION.md Amendment 2026-12-03 (b) before this ran. The inversion was
demonstrated on GB1 only. Every assay in the equal-read study already carries both Spearman rho
and precision@100 for the additive (`order1`) and pairwise (`order2`) one-hot classes, so this
is a query over committed data and fits nothing.

A1: the additive class scores HIGHER rho and LOWER precision@100 in a majority of assays.
A2: in the inverted assays, median |rho gap| and median |precision gap| both exceed 0.02.

    python -I scripts/metric_inversion.py
"""
from __future__ import annotations

import collections
import glob
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "data/processed/metric_inversion.json"
OUT_MD = ROOT / "results" / "metric_inversion.md"


def load() -> list[dict]:
    rows = []
    for f in sorted(glob.glob(str(ROOT / "results" / "crossover_real*.json"))):
        try:
            d = json.loads(Path(f).read_text())
        except Exception:
            continue
        rows += d if isinstance(d, list) else [
            x for v in d.values() if isinstance(v, list) for x in v]
    return rows


def main() -> None:
    rows = load()
    comp = json.loads((ROOT / "results" / "assay_composition.json").read_text())

    # Average each (assay, model) over every cell in which BOTH classes were measured, so the
    # comparison is paired. A cell is (pool, budget, seed).
    cell = collections.defaultdict(dict)
    for r in rows:
        m = r.get("model")
        if m not in ("order1", "order2"):
            continue
        rho, pre = r.get("rho"), r.get("precision_at_100")
        if rho is None or pre is None or rho != rho or pre != pre:
            continue
        cell[(r["assay"], r["pool"], r["budget"], r["seed"])][m] = (float(rho), float(pre))

    per = collections.defaultdict(lambda: {"rho1": [], "rho2": [], "p1": [], "p2": []})
    for (a, _p, _b, _s), d in cell.items():
        if "order1" not in d or "order2" not in d:
            continue
        per[a]["rho1"].append(d["order1"][0]); per[a]["p1"].append(d["order1"][1])
        per[a]["rho2"].append(d["order2"][0]); per[a]["p2"].append(d["order2"][1])

    out = []
    for a, d in sorted(per.items()):
        r1, r2 = float(np.mean(d["rho1"])), float(np.mean(d["rho2"]))
        q1, q2 = float(np.mean(d["p1"])), float(np.mean(d["p2"]))
        out.append({
            "assay": a, "n_paired_cells": len(d["rho1"]),
            "order_max": comp.get(a, {}).get("order_max"),
            "rho_additive": r1, "rho_pairwise": r2,
            "prec_additive": q1, "prec_pairwise": q2,
            "rho_gap": r1 - r2, "prec_gap": q2 - q1,
            # the inversion: correlation prefers additive, precision prefers pairwise
            "inverted": bool(r1 > r2 and q2 > q1),
            "agrees_pairwise": bool(r2 >= r1 and q2 >= q1),
            "agrees_additive": bool(r1 >= r2 and q1 >= q2),
        })
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n")

    n = len(out)
    inv = [r for r in out if r["inverted"]]
    A1 = len(inv) > n / 2
    gaps_r = [abs(r["rho_gap"]) for r in inv]
    gaps_p = [abs(r["prec_gap"]) for r in inv]
    A2 = bool(gaps_r and gaps_p
              and float(np.median(gaps_r)) > 0.02 and float(np.median(gaps_p)) > 0.02)

    L = ["# Does the reported metric invert model-class ordering across the benchmark?", "",
         "Registered in `PREREGISTRATION.md` Amendment 2026-12-03 (b) **before this ran**. "
         "No model was fit here. Each assay is averaged over every (pool, budget, seed) cell "
         "in which **both** the additive (`order1`) and pairwise (`order2`) one-hot classes "
         "were measured, so the comparison is paired.", "",
         f"**{len(inv)} of {n} assays are inverted**: global Spearman rho prefers the "
         "*additive* class while precision@100 prefers the *pairwise* class. A method chosen "
         "on the metric these benchmarks report is therefore the worse method for design in "
         f"{100.0 * len(inv) / n:.0f}% of assays.", "",
         "| outcome | assays | share |", "|---|---:|---:|",
         f"| **inverted** (rho prefers additive, precision prefers pairwise) | {len(inv)} | "
         f"{100.0 * len(inv) / n:.0f}% |",
         f"| both metrics prefer pairwise | {sum(r['agrees_pairwise'] for r in out)} | "
         f"{100.0 * sum(r['agrees_pairwise'] for r in out) / n:.0f}% |",
         f"| both metrics prefer additive | {sum(r['agrees_additive'] for r in out)} | "
         f"{100.0 * sum(r['agrees_additive'] for r in out) / n:.0f}% |", "",
         "## The two registered predictions", "", "| # | claim | verdict | measured |",
         "|---|---|---|---|",
         f"| **A1** | the inversion is the common case | {'**PASS**' if A1 else '**FAIL**'} | "
         f"{len(inv)} of {n} assays, against a bar of a majority |",
         f"| **A2** | it is not an artifact of near-ties | {'**PASS**' if A2 else '**FAIL**'} | "
         f"median |rho gap| {np.median(gaps_r) if gaps_r else float('nan'):.3f}, median "
         f"|precision gap| {np.median(gaps_p) if gaps_p else float('nan'):.3f}, bar 0.02 |",
         "", "## Every assay", "",
         "| assay | max order | rho additive | rho pairwise | prec additive | prec pairwise | inverted |",
         "|---|---:|---:|---:|---:|---:|---|"]
    for r in sorted(out, key=lambda x: -x["prec_gap"]):
        L.append(f"| `{r['assay']}` | {r['order_max']} | {r['rho_additive']:+.3f} | "
                 f"{r['rho_pairwise']:+.3f} | {r['prec_additive']:.3f} | "
                 f"{r['prec_pairwise']:.3f} | {'**yes**' if r['inverted'] else 'no'} |")
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"A1={'PASS' if A1 else 'FAIL'}  A2={'PASS' if A2 else 'FAIL'}  "
          f"inverted {len(inv)}/{n}")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
