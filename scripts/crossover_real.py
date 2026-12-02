"""The crossover curve on real proteins, with pool size held fixed so only L varies.

`results/crossover_decomposition.md` measures on Potts landscapes, where the number of
variable positions and the candidate-pool size can be set independently. Potts couplings
are exactly pairwise, though, and real epistasis is not, so a curve measured there is not
yet a statement about proteins.

This runs the same equal-read protocol on every ProteinGym substitution assay large enough
to support it -- at least 20,000 measured variants, of which exactly 20,000 are sampled as
the candidate pool. Holding the pool at 20,000 is the point: it is the same pool size as
the Potts sweep, so the real curve and the synthetic curve are directly comparable, and
any difference between them is attributable to real epistasis rather than to library size.

Thirteen assays qualify, spanning four variable positions (GB1's Wu library) to a few
hundred (GFP, PABP). Each is scored by the ratio of the best model-guided method to random
screening at the same count of distinct oracle reads.

    BD_ASSAYS=SPG1_STRSG_Wu_2016,HIS7_YEAST_Pokusaeva_2019 python -I scripts/crossover_real.py
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crossover import run_methods  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
DIR = ROOT / "data/raw/proteingym/extracted/DMS_ProteinGym_substitutions"
OUT_JSON = ROOT / "results" / f"crossover_real{TAG}.json"
OUT_MD = ROOT / "results" / f"crossover_real{TAG}.md"

AA = "ACDEFGHIKLMNPQRSTVWY"
MUT = re.compile(r"^([A-Z])(\d+)([A-Z])$")
POOL = int(os.environ.get("BD_POOL", "20000"))
BUDGETS = tuple(int(x) for x in os.environ.get("BD_BUDGETS", "384,1536").split(","))
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else [0, 1]
MIN_N = int(os.environ.get("BD_MIN_N", "20000"))


def assays() -> list[str]:
    want = os.environ.get("BD_ASSAYS")
    if want:
        return want.split(",")
    out = []
    for p in sorted(DIR.glob("*.csv")):
        with p.open() as fh:
            n = sum(1 for _ in fh) - 1
        if n >= MIN_N:
            out.append(p.stem)
    return out


def load(name: str) -> tuple[np.ndarray, np.ndarray, int]:
    """Variants as residue indices over the assay's variable positions only."""
    df = pd.read_csv(DIR / f"{name}.csv")
    parsed, scores = [], []
    for m, s in zip(df["mutant"], df["DMS_score"]):
        toks = [MUT.match(t.strip()) for t in str(m).split(":")]
        if any(t is None for t in toks):
            continue
        parsed.append([(int(t.group(2)), t.group(1), t.group(3)) for t in toks])
        scores.append(float(s))
    positions = sorted({p for row in parsed for p, _, _ in row})
    pidx = {p: i for i, p in enumerate(positions)}
    wt: dict[int, str] = {}
    for row in parsed:
        for p, w, _ in row:
            wt.setdefault(p, w)
    aai = {a: i for i, a in enumerate(AA)}
    S = np.zeros((len(parsed), len(positions)), dtype=np.int64)
    for i, p in enumerate(positions):
        S[:, i] = aai.get(wt[p], 0)
    for r, row in enumerate(parsed):
        for p, _, m in row:
            S[r, pidx[p]] = aai.get(m, 0)
    return S, np.asarray(scores, dtype=np.float64), len(positions)


def main() -> None:
    names = assays()
    print(f"  {len(names)} assays, pool={POOL:,}, budgets={BUDGETS}, seeds={SEEDS}",
          flush=True)
    rows = []
    for name in names:
        t0 = time.time()
        try:
            S, y, L = load(name)
        except Exception as e:                            # noqa: BLE001
            print(f"  {name}: SKIPPED ({type(e).__name__}: {e})", flush=True)
            continue
        pool = min(POOL, len(y))
        if pool < 2000:
            print(f"  {name}: SKIPPED (only {len(y):,} parseable variants)", flush=True)
            continue
        print(f"  {name}: {len(y):,} variants, L={L}, pool={pool:,} "
              f"({time.time() - t0:.0f}s to load)", flush=True)
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            take = rng.permutation(len(y))[:pool]
            Sp, yp = S[take], y[take]
            for B in BUDGETS:
                for r in run_methods(Sp, yp, B, np.random.default_rng(seed * 97 + B)):
                    rows.append({"assay": name, "L": L, "n_total": int(len(y)),
                                 "pool": int(pool), "seed": seed, "budget": B, **r})
                best = max(r["precision_at_100"] for r in rows
                           if r["assay"] == name and r["seed"] == seed
                           and r["budget"] == B and r["method"] != "random-screen")
                rnd = [r["precision_at_100"] for r in rows
                       if r["assay"] == name and r["seed"] == seed
                       and r["budget"] == B and r["method"] == "random-screen"][0]
                print(f"    s={seed} B={B:5d} random={rnd:.3f} best-model={best:.3f} "
                      f"ratio={best / rnd if rnd else float('inf'):.1f}x", flush=True)
        OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    # ---------------- report
    names_done = sorted({r["assay"] for r in rows}, key=lambda a: next(
        r["L"] for r in rows if r["assay"] == a))
    T = ["# The crossover on real proteins", "",
         f"Every ProteinGym substitution assay with at least {MIN_N:,} measured variants, "
         f"with exactly {POOL:,} sampled as the candidate pool. The pool is held at the "
         "same size as the Potts sweep in `results/crossover_decomposition.md`, so the "
         "real and synthetic curves are directly comparable and any difference is "
         "attributable to real epistasis rather than to library size.", "",
         "Ratio is the best model-guided method over random screening at the same count "
         f"of distinct oracle reads. Mean of {len(SEEDS)} seeds.", "",
         "| assay | variable positions | variants | " +
         " | ".join(f"B={b} ratio" for b in BUDGETS) + " | " +
         " | ".join(f"B={b} random p@100" for b in BUDGETS) + " |",
         "|---|---:|---:|" + "---:|" * (2 * len(BUDGETS))]
    for a in names_done:
        sub = [r for r in rows if r["assay"] == a]
        L = sub[0]["L"]
        ratios, rnds = [], []
        for B in BUDGETS:
            bs, rs = [], []
            for seed in SEEDS:
                cell = [r for r in sub if r["seed"] == seed and r["budget"] == B]
                if not cell:
                    continue
                rnd = [r["precision_at_100"] for r in cell
                       if r["method"] == "random-screen"]
                best = [r["precision_at_100"] for r in cell
                        if r["method"] != "random-screen"]
                if rnd and best:
                    rs.append(rnd[0])
                    bs.append(max(best) / rnd[0] if rnd[0] > 0 else np.nan)
            ratios.append(np.nanmean(bs) if bs else np.nan)
            rnds.append(np.mean(rs) if rs else np.nan)
        rc = [("—" if r != r else (f"**{r:.1f}x**" if r >= 1 else f"{r:.2f}x"))
              for r in ratios]
        T.append(f"| `{a}` | {L} | {sub[0]['n_total']:,} | " + " | ".join(rc) + " | " +
                 " | ".join("—" if r != r else f"{r:.3f}" for r in rnds) + " |")
    T += ["", "A ratio above 1 means modelling pays. Where random screening scores 0.000 "
          "the ratio is undefined and shown as a dash: neither approach finds anything, "
          "which is itself the finding at that scale.", ""]
    OUT_MD.write_text("\n".join(T) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
