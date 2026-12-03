"""E-B: does tail separation predict whether modelling beats screening?

Registered in PREREGISTRATION.md Amendment 2026-12-03 (b) before this ran. The HIS3 diagnostic
found HIS3's top 100 sitting 0.89 SDs above its pool median against 1.63 to 2.68 for four
controls, but those controls were chosen AFTER knowing HIS3 was the loser. This computes the
same model-free statistic for all 68 assays and asks whether it predicts the outcome.

B1: Spearman(tail separation, mean model-minus-screening margin) > +0.30 across 68 assays.
B2: HIS3's separation falls in the bottom decile.
B3: mean separation is lower among assays with a losing cell than among assays without.

    python -I scripts/tail_separation.py
"""
from __future__ import annotations

import collections
import glob
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "data/raw/proteingym/extracted/DMS_ProteinGym_substitutions"
OUT_JSON = ROOT / "data/processed/tail_separation.json"
OUT_MD = ROOT / "results" / "tail_separation.md"

AA = "ACDEFGHIKLMNPQRSTVWY"
MUT = re.compile(r"^([A-Z])(\d+)([A-Z])$")
TOPN = 100
POOL = 20_000


def pool_scores(name: str) -> np.ndarray:
    """The same pool the equal-read protocol samples, so the statistic describes the same
    candidate set the study scored. Seeded identically to crossover_real.py."""
    df = pd.read_csv(DIR / f"{name}.csv")
    y = []
    for m, s in zip(df["mutant"], df["DMS_score"]):
        toks = [MUT.match(t.strip()) for t in str(m).split(":")]
        if any(t is None for t in toks):
            continue
        y.append(float(s))
    y = np.asarray(y, dtype=np.float64)
    rng = np.random.default_rng(0)
    idx = rng.choice(len(y), size=min(POOL, len(y)), replace=False)
    return y[idx]


def outcomes() -> dict:
    """Per-assay mean model-minus-screening margin and whether any cell was lost, taken from
    the committed study rather than recomputed. A recount with a different baseline rule has
    failed to reconcile three times in this project, so the study's own rows are used."""
    rows = []
    for f in sorted(glob.glob(str(ROOT / "results" / "crossover_real*.json"))):
        try:
            d = json.loads(Path(f).read_text())
        except Exception:
            continue
        rows += d if isinstance(d, list) else [
            x for v in d.values() if isinstance(v, list) for x in v]
    agg = collections.defaultdict(list)
    for r in rows:
        v = r.get("precision_at_100")
        if v is None or v != v:
            continue
        agg[(r["assay"], r["pool"], r["budget"], r["method"])].append(float(v))
    mean = {k: float(np.mean(v)) for k, v in agg.items()}
    cells = {}
    for (a, p, b, m), v in mean.items():
        d = cells.setdefault((a, p, b), {})
        if str(m).startswith("random-screen"):
            d.setdefault("scr", {})[m] = v
        else:
            d["mdl"] = max(d.get("mdl", -1.0), v)
    per = collections.defaultdict(lambda: {"margins": [], "lost": 0, "cells": 0})
    for (a, _p, _b), d in cells.items():
        if "mdl" not in d or "scr" not in d:
            continue
        scr = d["scr"].get("random-screen-fair", max(d["scr"].values()))
        per[a]["margins"].append(d["mdl"] - scr)
        per[a]["cells"] += 1
        per[a]["lost"] += 1 if d["mdl"] <= scr else 0
    return per


def main() -> None:
    per = outcomes()
    out = []
    for name in sorted(per):
        try:
            y = pool_scores(name)
        except FileNotFoundError:
            continue
        sd = float(np.std(y))
        med = float(np.median(y))
        top = np.sort(y)[-TOPN:]
        o = per[name]
        out.append({
            "assay": name, "n_pool": int(len(y)),
            "top100_sd_above_median": float((np.mean(top) - med) / sd) if sd > 0 else float("nan"),
            "top100_floor_sd_above_median": float((np.min(top) - med) / sd) if sd > 0 else float("nan"),
            "mean_margin": float(np.mean(o["margins"])),
            "cells": o["cells"], "cells_lost": o["lost"],
            "any_loss": bool(o["lost"] > 0),
        })
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n")

    sep = np.array([r["top100_sd_above_median"] for r in out])
    marg = np.array([r["mean_margin"] for r in out])
    ok = np.isfinite(sep) & np.isfinite(marg)
    rho = float(spearmanr(sep[ok], marg[ok]).statistic) if ok.sum() > 2 else float("nan")
    B1 = rho > 0.30

    his3 = next((r for r in out if r["assay"].startswith("HIS7")), None)
    dec = float(np.nanpercentile(sep, 10))
    B2 = bool(his3 and his3["top100_sd_above_median"] <= dec)

    lost = [r["top100_sd_above_median"] for r in out if r["any_loss"]]
    kept = [r["top100_sd_above_median"] for r in out if not r["any_loss"]]
    B3 = bool(lost and kept and float(np.nanmean(lost)) < float(np.nanmean(kept)))

    L = ["# Does tail separation predict whether modelling beats screening?", "",
         "Registered in `PREREGISTRATION.md` Amendment 2026-12-03 (b) **before this ran**. "
         "The statistic is model-free: the mean of an assay's top 100 minus its pool median, "
         "in units of the pool's standard deviation, on the same 20,000-variant pool the "
         "equal-read protocol samples. Outcomes are taken from the committed study rather "
         "than recomputed.", "",
         f"**Across {int(ok.sum())} assays, tail separation correlates {rho:+.3f} (Spearman) "
         "with the mean model-minus-screening precision@100 margin.**", "",
         "## The three registered predictions", "", "| # | claim | verdict | measured |",
         "|---|---|---|---|",
         f"| **B1** | separation predicts the advantage | {'**PASS**' if B1 else '**FAIL**'} | "
         f"Spearman {rho:+.3f}, bar +0.30 |",
         f"| **B2** | HIS3 is genuinely extreme | {'**PASS**' if B2 else '**FAIL**'} | HIS3 "
         f"{his3['top100_sd_above_median']:.2f} against a bottom-decile cut of {dec:.2f} |"
         if his3 else "| **B2** | HIS3 is genuinely extreme | **N/A** | HIS3 not in the set |",
         f"| **B3** | assays that lose have thinner tails | {'**PASS**' if B3 else '**FAIL**'} "
         f"| mean separation {np.nanmean(lost) if lost else float('nan'):.2f} among "
         f"{len(lost)} assays with a loss against "
         f"{np.nanmean(kept) if kept else float('nan'):.2f} among {len(kept)} without |", "",
         "## Every assay, sorted by tail separation", "",
         "| assay | top-100 SDs above median | mean margin | cells lost | ",
         "|---|---:|---:|---:|"]
    for r in sorted(out, key=lambda x: x["top100_sd_above_median"]):
        L.append(f"| `{r['assay']}` | {r['top100_sd_above_median']:.2f} | "
                 f"{r['mean_margin']:+.3f} | {r['cells_lost']} / {r['cells']} |")
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"B1={'PASS' if B1 else 'FAIL'}  B2={'PASS' if B2 else 'FAIL'}  "
          f"B3={'PASS' if B3 else 'FAIL'}  rho={rho:+.3f}  n={int(ok.sum())}")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
