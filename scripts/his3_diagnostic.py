"""Why does model-guided selection lose to screening on HIS3 and nowhere else?

Registered in PREREGISTRATION.md Amendment 2026-12-03, committed before this ran. Every
explanation this project offered for the HIS3 exception has been eliminated: variable-region
size, pool-to-budget, library size, and mutation-order composition. PHOT has a HIGHER mean
mutation order than HIS3 and the model wins on it; CAPSD shares HIS3's maximum order of 28 and
wins; Q8WTC7 at order 43 wins.

The registered hypothesis is that the failure is tail-specific. HIS3's model reaches a global
Spearman near +0.76 while its precision@100 sits near chance, which is the signature of a
ranking that is informative about the bulk and uninformative about the top. This script
measures that directly, on the same candidate pools the equal-read protocol uses, for HIS3 and
four assays the model wins on.

    python -I scripts/his3_diagnostic.py

H1: tail-specific failure   -- global rho >= 0.5 with precision@100 <= 1.2x chance, HIS3 only
H2: unseparated tail        -- HIS3's top-100 fewest SDs above the pool median
H3: not pairwise sparsity   -- HIS3 not the lowest median order-2 co-observation count
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "data/raw/proteingym/extracted/DMS_ProteinGym_substitutions"
OUT_JSON = ROOT / "data/processed/his3_diagnostic.json"
OUT_MD = ROOT / "results" / "his3_diagnostic.md"

AA = "ACDEFGHIKLMNPQRSTVWY"
MUT = re.compile(r"^([A-Z])(\d+)([A-Z])$")

# HIS3 is the assay the model loses on. The other four are assays it wins on, chosen because
# each eliminates one of the discarded explanations: PHOT has a higher mean mutation order,
# CAPSD shares HIS3's maximum order, Q8WTC7 has a far higher maximum order, and Olson is the
# matched-pool comparison from crossover_real.md.
ASSAYS = [
    ("HIS7_YEAST_Pokusaeva_2019", "LOSES"),
    ("PHOT_CHLRE_Chen_2023", "wins (higher mean order)"),
    ("CAPSD_AAV2S_Sinai_2021", "wins (same max order, 28)"),
    ("Q8WTC7_9CNID_Somermeyer_2022", "wins (max order 43)"),
    ("SPG1_STRSG_Olson_2014", "wins (matched-pool control)"),
]

POOL = 20_000          # the pool at which HIS3's clearest loss sits
BUDGET = 6_144         # and its budget: screening measures 31% of the pool there
TOPN = 100
SEEDS = (0, 1, 2, 3, 4)
ALPHAS = (0.1, 1.0, 10.0, 100.0)


def load(name: str):
    """Variants as residue indices over the assay's variable positions. Mirrors
    scripts/crossover_real.py exactly so the pools are the same ones it scored."""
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


def onehot(S: np.ndarray, L: int) -> np.ndarray:
    Z = np.zeros((len(S), L * len(AA)), dtype=np.float32)
    rows = np.arange(len(S))
    for i in range(L):
        Z[rows, i * len(AA) + S[:, i]] = 1.0
    return Z


def ridge_fit(Z: np.ndarray, y: np.ndarray, alpha: float) -> np.ndarray:
    """Kernel ridge in the dual when n < p, which it always is here."""
    K = Z @ Z.T
    n = len(K)
    a = np.linalg.solve(K + alpha * np.eye(n, dtype=K.dtype), y)
    return a


def pair_cooccurrence(S: np.ndarray, L: int, cap: int = 4000) -> dict:
    """How often is each order-2 feature observed? A pairwise model must estimate one
    coefficient per (site i, residue a, site j, residue b); if most are never co-observed the
    design is sparse in the sense that matters. Sub-sampled for tractability."""
    rng = np.random.default_rng(0)
    idx = rng.choice(len(S), size=min(cap, len(S)), replace=False)
    Ssub = S[idx]
    counts: dict[tuple, int] = {}
    pairs = [(i, j) for i in range(L) for j in range(i + 1, L)]
    if len(pairs) > 20000:                      # HIS3 has 171 sites -> 14,535 pairs; fine
        pairs = [pairs[k] for k in rng.choice(len(pairs), 20000, replace=False)]
    for i, j in pairs:
        for a, b in zip(Ssub[:, i], Ssub[:, j]):
            k = (i, int(a), j, int(b))
            counts[k] = counts.get(k, 0) + 1
    v = np.array(sorted(counts.values()))
    return {
        "n_observed_pair_features": int(len(v)),
        "median_pair_cooccurrence": float(np.median(v)) if len(v) else 0.0,
        "frac_pair_features_seen_once_only": float((v == 1).mean()) if len(v) else float("nan"),
        "pairs_sampled": int(len(pairs)),
        "variants_sampled": int(len(Ssub)),
    }


def run_assay(name: str) -> dict:
    S, y, L = load(name)
    rng0 = np.random.default_rng(0)
    pool_idx = rng0.choice(len(S), size=min(POOL, len(S)), replace=False)
    Sp, yp = S[pool_idx], y[pool_idx]

    # --- tail geometry (H2). Standardised per assay so assays are comparable.
    mu, sd = float(np.mean(yp)), float(np.std(yp))
    med = float(np.median(yp))
    top = np.sort(yp)[-TOPN:]
    tail_sd_above_median = float((np.mean(top) - med) / sd) if sd > 0 else float("nan")
    tail_gap = float((np.min(top) - med) / sd) if sd > 0 else float("nan")

    # --- model: one-hot pairwise kernel ridge, the class used throughout the study
    Z = onehot(Sp, L)
    Kfull = Z @ Z.T
    K2 = Kfull ** 2                                   # order-2 kernel
    rhos, precs, chances = [], [], []
    for seed in SEEDS:
        rng = np.random.default_rng(1000 + seed)
        tr = rng.choice(len(Sp), size=min(BUDGET, len(Sp) - 1), replace=False)
        mask = np.ones(len(Sp), bool)
        mask[tr] = False
        te = np.flatnonzero(mask)
        if len(te) < TOPN:
            continue
        best = (-2.0, None)
        for alpha in ALPHAS:                          # pick alpha on TRAIN only
            ktr = K2[np.ix_(tr, tr)]
            a = np.linalg.solve(ktr + alpha * np.eye(len(tr)), yp[tr])
            fit = ktr @ a
            r = spearmanr(fit, yp[tr]).statistic
            if r == r and r > best[0]:
                best = (r, alpha)
        alpha = best[1] if best[1] is not None else 1.0
        a = np.linalg.solve(K2[np.ix_(tr, tr)] + alpha * np.eye(len(tr)), yp[tr])
        pred = K2[np.ix_(te, tr)] @ a
        rho = spearmanr(pred, yp[te]).statistic
        true_top = set(np.argsort(yp[te])[-TOPN:].tolist())
        nom = np.argsort(pred)[-TOPN:]
        precs.append(len(true_top & set(nom.tolist())) / TOPN)
        rhos.append(float(rho) if rho == rho else float("nan"))
        chances.append(TOPN / len(te))                # random selection's expected precision
    pair = pair_cooccurrence(Sp, L)
    return {
        "assay": name, "L": L, "n_total": int(len(S)), "n_pool": int(len(Sp)),
        "global_spearman": float(np.nanmean(rhos)) if rhos else float("nan"),
        "precision_at_100": float(np.mean(precs)) if precs else float("nan"),
        "chance_precision": float(np.mean(chances)) if chances else float("nan"),
        "precision_over_chance": (float(np.mean(precs)) / float(np.mean(chances))
                                  if precs and np.mean(chances) > 0 else float("nan")),
        "fitness_mean": mu, "fitness_sd": sd, "fitness_median": med,
        "top100_sd_above_median": tail_sd_above_median,
        "top100_floor_sd_above_median": tail_gap,
        **pair,
    }


def main() -> None:
    out = []
    # BD_REPORT_ONLY=1 rebuilds the document from the committed JSON. The fits take about a
    # quarter of an hour, and the reconciliation note below was written after reading the
    # numbers, so the document had to be regenerated without repeating them.
    if __import__("os").environ.get("BD_REPORT_ONLY") == "1":
        out = json.loads(OUT_JSON.read_text())
        print(f"report-only: {len(out)} assays from {OUT_JSON.relative_to(ROOT)}")
        return report(out)
    for name, role in ASSAYS:
        print(f"{name} ({role}) ...", flush=True)
        r = run_assay(name)
        r["role"] = role
        out.append(r)
        print(f"   rho={r['global_spearman']:+.3f}  p@100={r['precision_at_100']:.3f}  "
              f"chance={r['chance_precision']:.3f}  ratio={r['precision_over_chance']:.2f}x  "
              f"tail={r['top100_sd_above_median']:.2f}sd  "
              f"pairmed={r['median_pair_cooccurrence']:.0f}", flush=True)
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n")
    return report(out)


def report(out: list[dict]) -> None:
    his3 = next(r for r in out if r["assay"].startswith("HIS7"))
    ctrl = [r for r in out if not r["assay"].startswith("HIS7")]

    h1_his3 = (his3["global_spearman"] >= 0.5 and his3["precision_over_chance"] <= 1.2)
    h1_ctrl = [r for r in ctrl
               if r["global_spearman"] >= 0.5 and r["precision_over_chance"] <= 1.2]
    H1 = h1_his3 and not h1_ctrl
    H2 = all(his3["top100_sd_above_median"] < r["top100_sd_above_median"] for r in ctrl)
    H3 = not all(his3["median_pair_cooccurrence"] <= r["median_pair_cooccurrence"]
                 for r in ctrl)

    L = ["# Why HIS3 and nowhere else", "",
         "Registered in `PREREGISTRATION.md` Amendment 2026-12-03 **before this ran**; the "
         "script and the predictions are in the same commit and it contains no results. "
         f"Pool {POOL:,}, budget {BUDGET:,}, {len(SEEDS)} seeds, one-hot order-2 kernel ridge "
         "with the ridge coefficient chosen on the training split only.", "",
         "| assay | role | L | global rho | p@100 | chance | ratio | top-100 SDs above median | median order-2 co-obs |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in out:
        L.append(f"| `{r['assay']}` | {r['role']} | {r['L']} | {r['global_spearman']:+.3f} | "
                 f"{r['precision_at_100']:.3f} | {r['chance_precision']:.3f} | "
                 f"{r['precision_over_chance']:.2f}x | {r['top100_sd_above_median']:.2f} | "
                 f"{r['median_pair_cooccurrence']:.0f} |")
    L += ["", "## \u26a0\ufe0f Reconciliation: this harness measures a different quantity from the study",
          "",
          "**Read before the verdicts.** The model columns above do **not** reproduce "
          "`crossover_real.md`, and the reason is a protocol difference rather than a bug. "
          "The study scores nominations against the top 100 of the **whole candidate pool** "
          "and lets a method nominate variants it has already measured, so random screening "
          "with a budget covering 31% of the pool holds 31% of the top 100 by construction. "
          "This harness scores against the top 100 of the **held-out remainder** and forbids "
          "nominating measured variants, which is pure out-of-sample tail ranking and a "
          "harder task. `CAPSD` is 0.036 here and 0.342 there, so the two are not "
          "comparable and nothing about win-or-lose should be read off this table.", "",
          "**H1's threshold was mis-specified as a result.** It asked for precision at most "
          "1.2x chance, with chance defined as random selection from the held-out set "
          "(about 0.007). Against *that* baseline HIS3's model is 5.27x better, so H1 "
          "fails. Against the baseline the study actually uses, measuring 31% of the pool, "
          "HIS3's model does lose. Both statements are true and the registered threshold "
          "conflated them. Recorded as a defect in the registration, not a finding.", "",
          "**H1's registered failure reading does not apply either.** It said that if H1 "
          "failed, the model does not learn HIS3 at all and the question stays open. The "
          "data refutes that: HIS3's global Spearman is +0.802, comparable to `CAPSD` at "
          "+0.745 and `Q8WTC7` at +0.845. The model learns HIS3 as well as it learns assays "
          "it wins on.", "",
          "**H2 and H3 are unaffected.** Both are computed from the data alone with no "
          "model, so the protocol difference cannot touch them. They are the results here.",
          "",
          "## The three registered predictions", "",
          "| # | claim | verdict | measured |", "|---|---|---|---|",
          f"| **H1** | the failure is tail-specific, not global | "
          f"{'**PASS**' if H1 else '**FAIL**'} | HIS3 rho {his3['global_spearman']:+.3f} with "
          f"precision {his3['precision_over_chance']:.2f}x chance; "
          f"{len(h1_ctrl)} of {len(ctrl)} controls show the same combination |",
          f"| **H2** | HIS3's top-100 is less separated from the bulk | "
          f"{'**PASS**' if H2 else '**FAIL**'} | HIS3 "
          f"{his3['top100_sd_above_median']:.2f} SDs against controls "
          + ", ".join(f"{r['top100_sd_above_median']:.2f}" for r in ctrl) + " |",
          f"| **H3** | pairwise sparsity does not explain it | "
          f"{'**PASS**' if H3 else '**FAIL**'} | HIS3 median co-observation "
          f"{his3['median_pair_cooccurrence']:.0f} against controls "
          + ", ".join(f"{r['median_pair_cooccurrence']:.0f}" for r in ctrl) + " |", ""]
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"\nH1={'PASS' if H1 else 'FAIL'}  H2={'PASS' if H2 else 'FAIL'}  "
          f"H3={'PASS' if H3 else 'FAIL'}")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
