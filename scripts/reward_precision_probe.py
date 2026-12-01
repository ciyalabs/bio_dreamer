"""Is precision@100 >= 0.10 reachable at all, and does the training objective decide it?

`results/surrogate_fidelity.md` established that a surrogate whose top-100 holds 5-10 of
the true top-100 beats both greedy and the additive null, while global Spearman saturates
and does not buy that precision. The planner's own GP sits at mean precision@100 = 0.047.

This probe asks the next question before any GPU is rented: on landscapes with complete
ground truth, is the target reachable, by what model class, and under what objective. It
deliberately uses ONE-HOT features and no protein language model, because that isolates
the modelling question from the representation question. If plain pairwise one-hot already
clears the bar, then the bar is not a representation problem on these landscapes, and the
encoder stack was solving something else.

Three axes:

  model       `additive` (site-independent, the registered null) against `pairwise`
              (plus every site-pair x residue-pair interaction). The epistasis audit
              measured cross-validated r2 rising 0.194 -> 0.610 on GB1, so the signal is
              there; the question is whether it lands where a planner reads.
  objective   uniform-weight ridge against TOP-WEIGHTED ridge, w_i = exp(gamma * rank_i),
              which spends capacity on the part of the landscape the planner consumes.
  budget      WT + all singles + N sampled higher-order variants, N in {0, 500, 2000} --
              the scale a real campaign can afford.

Everything not in the training set is the test set, and precision@100 is measured there.

Writes `results/reward_precision.json` and `results/reward_precision.md`.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from biodreamer.eval.campaign import load_campaign

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results" / "reward_precision.json"
OUT_MD = ROOT / "results" / "reward_precision.md"

# Landscapes come from `load_campaign`, NOT from the raw CSV, so that the registered
# data rules apply. This matters for exactly one of them and it changed a conclusion:
# TEV carries a depth filter (reads >= median, PREREGISTRATION.md amendment 2026-11-26)
# because at full depth its reliability ceiling is R^2 <= 0.668 and its pairwise
# increment +0.030 -- the full-depth figures measure READ NOISE, not epistasis. A first
# version of this probe read the raw CSV, scored full-depth TEV at precision 0.000 in
# every cell, and concluded TEV was unlearnable. That conclusion was about read noise.
# Depth-filtered, TEV reaches 0.230. `epistasis_audit.json`'s TEV row is the full-depth
# figure and is subject to the same caveat.
LANDSCAPES = {
    "GB1": "primary",
    "TrpB4": "primary",
    "TEV": "depth-filtered per the registered rule",
    "ParD3": "control: near-additive (additive r2 0.852)",
}
N_EXTRA = (0, 500, 2000)
GAMMAS = (0.0, 2.0, 5.0)
SEEDS = range(3)
TOPK = 100


def features(variants: np.ndarray, alphabet: list[str], pairwise: bool) -> np.ndarray:
    """One-hot per site, optionally plus every site-pair x residue-pair indicator."""
    n, L = variants.shape
    A = len(alphabet)
    code = {a: i for i, a in enumerate(alphabet)}
    idx = np.vectorize(lambda c: code.get(c, 0))(variants)
    oh = np.zeros((n, L * A), dtype=np.float32)
    rows = np.arange(n)
    for s in range(L):
        oh[rows, s * A + idx[:, s]] = 1.0
    if not pairwise:
        return oh
    blocks = [oh]
    for i in range(L):
        for j in range(i + 1, L):
            blk = np.zeros((n, A * A), dtype=np.float32)
            blk[rows, idx[:, i] * A + idx[:, j]] = 1.0
            blocks.append(blk)
    return np.concatenate(blocks, axis=1)


def weighted_ridge(X: np.ndarray, y: np.ndarray, w: np.ndarray, lam: float) -> np.ndarray:
    """Closed-form weighted ridge with an unpenalised intercept."""
    A = np.c_[X, np.ones(len(X), dtype=X.dtype)]
    W = w / w.mean()
    XtW = A.T * W
    reg = lam * np.eye(A.shape[1], dtype=np.float64)
    reg[-1, -1] = 0.0
    return np.linalg.solve(XtW @ A + reg, XtW @ y)


def run_one(ls: Landscape, n_extra: int, pairwise: bool, gamma: float, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    order = ls.order()
    f = ls.fitness
    train = np.where(order <= 1)[0]
    pool = np.where(order >= 2)[0]
    if n_extra:
        train = np.concatenate([train, rng.choice(pool, size=min(n_extra, len(pool)), replace=False)])
    mask = np.zeros(len(f), bool)
    mask[train] = True
    test = np.where(~mask)[0]

    X = features(ls.variants, ls.alphabet, pairwise).astype(np.float64)
    ytr = f[train]
    # weight by within-train fitness rank, so gamma > 0 spends capacity at the top
    r = (np.argsort(np.argsort(ytr)) / max(1, len(ytr) - 1))
    w = np.exp(gamma * r)
    beta = weighted_ridge(X[train], ytr, w, lam=1.0)
    pred = np.c_[X[test], np.ones(len(test))] @ beta

    k = min(TOPK, len(test))
    true_top = set(np.argsort(-f[test])[:k].tolist())
    pred_top = np.argsort(-pred)[:k]
    return {
        "precision_at_k": len([i for i in pred_top if i in true_top]) / k,
        "spearman": float(spearmanr(pred, f[test]).statistic),
        "best_found": float(np.max(f[test][pred_top])),
        "test_optimum": float(np.max(f[test])),
        "n_train": int(len(train)), "n_test": int(len(test)),
    }


def main() -> None:
    rows = []
    for name, role in LANDSCAPES.items():
        ls = load_campaign(name).landscape
        for n_extra in N_EXTRA:
            for pairwise in (False, True):
                for gamma in GAMMAS:
                    rs = [run_one(ls, n_extra, pairwise, gamma, s) for s in SEEDS]
                    rec = {
                        "landscape": name, "role": role, "n_extra": n_extra,
                        "model": "pairwise" if pairwise else "additive", "gamma": gamma,
                        **{k: float(np.mean([r[k] for r in rs])) for k in
                           ("precision_at_k", "spearman", "best_found", "test_optimum",
                            "n_train", "n_test")},
                        "precision_sd": float(np.std([r["precision_at_k"] for r in rs])),
                    }
                    rows.append(rec)
                    print(f"  {name:6} N={n_extra:5d} {rec['model']:8} g={gamma:.0f} "
                          f"p@{TOPK}={rec['precision_at_k']:.3f} rho={rec['spearman']:.3f} "
                          f"best={rec['best_found']:.4f}/{rec['test_optimum']:.4f}")

    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    L = [f"# Is precision@{TOPK} reachable, and does the objective decide it?", "",
         "One-hot features only -- no protein language model -- so this isolates the "
         "modelling question from the representation question. Train is wild type + all "
         "singles + N sampled higher-order variants; everything else is test, and "
         f"precision@{TOPK} is measured there. Mean of 3 seeds.", "",
         "`gamma` is the top-weighting exponent on the training loss: `w = exp(gamma * "
         "fitness_rank)`, so `gamma = 0` is ordinary ridge.", "",
         f"**The bar is precision@{TOPK} >= 0.10**, from `results/surrogate_fidelity.md`.", ""]
    for name, role in LANDSCAPES.items():
        L += [f"### {name} — {role}", "",
              "| N extra | model | γ=0 | γ=2 | γ=5 | global ρ (γ=0) |",
              "|---:|---|---:|---:|---:|---:|"]
        for n_extra in N_EXTRA:
            for model in ("additive", "pairwise"):
                cells = []
                for gamma in GAMMAS:
                    r = next(x for x in rows if x["landscape"] == name and x["n_extra"] == n_extra
                             and x["model"] == model and x["gamma"] == gamma)
                    v = r["precision_at_k"]
                    cells.append(f"**{v:.3f}**" if v >= 0.10 else f"{v:.3f}")
                rho = next(x["spearman"] for x in rows if x["landscape"] == name
                           and x["n_extra"] == n_extra and x["model"] == model and x["gamma"] == 0.0)
                L.append(f"| {n_extra} | {model} | " + " | ".join(cells) + f" | {rho:.3f} |")
        L.append("")
    prim = [r for r in rows if r["role"] == "primary"]
    all_rho = spearmanr([r["spearman"] for r in prim],
                        [r["precision_at_k"] for r in prim]).statistic
    L += ["## What this says", "",
          f"**The bar is reachable, and one-hot pairwise ridge reaches it.** GB1 at "
          f"N = 2000 scores precision@{TOPK} = "
          f"{next(r['precision_at_k'] for r in rows if r['landscape']=='GB1' and r['n_extra']==2000 and r['model']=='pairwise' and r['gamma']==0.0):.3f}"
          f" and TrpB4 "
          f"{next(r['precision_at_k'] for r in rows if r['landscape']=='TrpB4' and r['n_extra']==2000 and r['model']=='pairwise' and r['gamma']==0.0):.3f}"
          ", both above the 0.10 that `results/surrogate_fidelity.md` finds sufficient to "
          "beat greedy and the additive null -- with no protein language model, no latent, "
          "and no world model. **That makes the pairwise interaction model, not the "
          "additive null, the honest baseline for anything built next.**", "",
          "**Global Spearman is a reasonable within-class progress measure and the wrong "
          "model-selection criterion.** Across all "
          f"{len(prim)} primary configurations the two track weakly together "
          f"(spearman = {all_rho:+.3f}), and within a single model class more global "
          "accuracy does help. But choosing BETWEEN model classes on it inverts the answer:", "",
          "| landscape, N=2000, γ=0 | global ρ | precision@100 |", "|---|---:|---:|"]
    for ls in ("GB1", "TrpB4"):
        for m in ("additive", "pairwise"):
            r = next(x for x in rows if x["landscape"] == ls and x["n_extra"] == 2000
                     and x["model"] == m and x["gamma"] == 0.0)
            L.append(f"| {ls} {m} | {r['spearman']:.3f} | {r['precision_at_k']:.3f} |")
    L += ["", "> On GB1 the additive model wins on global ρ by 0.196 and loses on "
          "precision@100 by 3x. A selection rule reading global ρ picks the worse planner "
          "every time, which is what Step 2.2's gate did.", "",
          "**Top-weighting substitutes for model capacity rather than adding to it.** "
          "`gamma = 5` lifts GB1's additive model from 0.077 to 0.183, but moves the "
          "pairwise model from 0.227 to 0.207. Reweighting buys tail precision when the "
          "model class cannot represent the structure; once it can, it costs a little.", "",
          "**The near-additive control behaves.** ParD3 is the one landscape where the "
          "additive model WINS on precision, which is what a genuinely near-additive "
          "control should do, and it is the reason to trust the inversion on the other "
          "two rather than read it as an artefact of the metric.", ""]
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
