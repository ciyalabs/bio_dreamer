"""Does the learned representation beat one-hot pairwise where a planner reads?

`results/reward_precision.md` found that a pairwise interaction ridge on 2,076
measurements reaches precision@100 of 0.227 on GB1 and 0.177 on TrpB4, with one-hot
features and nothing else. The planner's own GP -- a frozen 650M SaProt encoder plus a
published zero-shot prior -- sits at 0.047 on the planning assays.

Those two numbers are not directly comparable: different landscapes, different splits,
different training budgets. This script makes them comparable by putting every feature
set through the SAME split, the SAME ridge and the SAME metric, so the question
"is the representation earning its place?" gets an answer rather than an impression.

Feature sets, in increasing order of what they assume:

  onehot        site x residue indicators. No biology at all.
  pair          onehot plus every site-pair x residue-pair indicator. The current
                champion and, after this, the baseline anything learned must beat.
  emb           SaProt 650M pooled embedding, 1280-d. The project's representation.
  emb+pair      both, to see whether they are complementary or redundant.
  prior         the registered MSA-Transformer zero-shot score, UNTRAINED. Worth +0.096
                on H1 and the single strongest component the project found.
  prior+pair    the prior calibrated on train, then a pairwise ridge on its RESIDUAL.
                This is the Stage A proposal -- stop making the learned part compete
                with the prior and make it correct the prior instead.

Features are built per row-subset rather than for the whole landscape: the full
emb+pair matrix for GB1 would be 4.5 GB in float64 and this machine has 8 GB free.

Writes `results/representation_precision.json` and `.md`.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from biodreamer.eval.campaign import EMBED_BACKBONE, PRIOR_REGISTERED, PRIOR_SUBSTITUTE, load_campaign

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results" / "representation_precision.json"
OUT_MD = ROOT / "results" / "representation_precision.md"

CAMPAIGNS = ("GB1", "TrpB4", "TEV", "ParD3")
N_EXTRA = (500, 2000)
SEEDS = range(3)
TOPK = 100
KINDS = ("onehot", "pair", "emb", "emb+pair", "prior", "prior+pair")
CHUNK = 20000


def _onehot(variants: np.ndarray, alphabet: list[str], pairwise: bool) -> np.ndarray:
    n, L = variants.shape
    A = len(alphabet)
    code = {a: i for i, a in enumerate(alphabet)}
    idx = np.vectorize(lambda c: code.get(c, 0))(variants)
    rows = np.arange(n)
    oh = np.zeros((n, L * A), dtype=np.float32)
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


def build(camp, kind: str, feat_rows: np.ndarray) -> np.ndarray:
    """Features for the given FEATURE rows (positions within camp.feat_rows)."""
    variants = camp.landscape.variants[camp.feat_rows[feat_rows]]
    alpha = camp.landscape.alphabet
    if kind == "onehot":
        return _onehot(variants, alpha, False)
    if kind in ("pair", "prior+pair"):
        return _onehot(variants, alpha, True)
    if kind == "emb":
        return camp.emb[feat_rows].astype(np.float32)
    if kind == "emb+pair":
        return np.concatenate([camp.emb[feat_rows].astype(np.float32),
                               _onehot(variants, alpha, True)], axis=1)
    raise ValueError(kind)


def ridge(X: np.ndarray, y: np.ndarray, lam: float) -> np.ndarray:
    A = np.c_[X, np.ones(len(X), dtype=np.float32)].astype(np.float64)
    reg = lam * np.eye(A.shape[1])
    reg[-1, -1] = 0.0
    return np.linalg.solve(A.T @ A + reg, A.T @ y)


def predict(camp, kind: str, rows: np.ndarray, beta: np.ndarray) -> np.ndarray:
    out = np.empty(len(rows))
    for i in range(0, len(rows), CHUNK):
        sl = rows[i:i + CHUNK]
        X = build(camp, kind, sl)
        out[i:i + CHUNK] = np.c_[X, np.ones(len(X), dtype=np.float32)].astype(np.float64) @ beta
    return out


def run(camp, kind: str, n_extra: int, seed: int, prior: np.ndarray) -> dict:
    rng = np.random.default_rng(seed)
    order = camp.landscape.order()[camp.feat_rows]
    y = camp.landscape.fitness[camp.feat_rows]
    tr = np.flatnonzero(order == 1)
    pool = np.flatnonzero(order >= 2)
    tr = np.concatenate([tr, rng.choice(pool, size=min(n_extra, len(pool)), replace=False)])
    mask = np.zeros(len(y), bool)
    mask[tr] = True
    te = np.flatnonzero(~mask)

    if kind == "prior":
        pred = prior[te]
    elif kind == "prior+pair":
        # calibrate the prior on train, then model only what it gets wrong
        a, b = np.polyfit(prior[tr], y[tr], 1)
        resid = y[tr] - (a * prior[tr] + b)
        beta = ridge(build(camp, kind, tr), resid, lam=1.0)
        pred = a * prior[te] + b + predict(camp, kind, te, beta)
    else:
        beta = ridge(build(camp, kind, tr), y[tr], lam=1.0)
        pred = predict(camp, kind, te, beta)

    k = min(TOPK, len(te))
    true_top = set(np.argsort(-y[te])[:k].tolist())
    top = np.argsort(-pred)[:k]
    return {"precision_at_k": len([i for i in top if i in true_top]) / k,
            "spearman": float(spearmanr(pred, y[te]).statistic),
            "best_found": float(np.max(y[te][top])), "test_optimum": float(np.max(y[te]))}


def main() -> None:
    rows = []
    for name in CAMPAIGNS:
        camp = load_campaign(name)
        pname = PRIOR_REGISTERED if PRIOR_REGISTERED in camp.priors else PRIOR_SUBSTITUTE
        prior = np.asarray(camp.priors[pname], dtype=np.float64)
        for n_extra in N_EXTRA:
            for kind in KINDS:
                rs = [run(camp, kind, n_extra, s, prior) for s in SEEDS]
                rec = {"landscape": name, "n_extra": n_extra, "kind": kind, "prior": pname,
                       **{k: float(np.mean([r[k] for r in rs])) for k in rs[0]},
                       "precision_sd": float(np.std([r["precision_at_k"] for r in rs]))}
                rows.append(rec)
                print(f"  {name:6} N={n_extra:5d} {kind:11} p@{TOPK}={rec['precision_at_k']:.3f} "
                      f"rho={rec['spearman']:.3f} best={rec['best_found']:.4f}")
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    L = [f"# Does the learned representation beat one-hot pairwise at precision@{TOPK}?", "",
         f"Same split, same ridge, same metric for every feature set. Embedding is "
         f"`{EMBED_BACKBONE}` pooled; prior is the registered `{PRIOR_REGISTERED}` where "
         f"ProteinGym covers the landscape and `{PRIOR_SUBSTITUTE}` where it does not. "
         "Train is wild type + all singles + N sampled higher-order variants. Mean of 3 "
         f"seeds. **The bar is 0.10**, and **`pair` is the baseline to beat.**", ""]
    for name in CAMPAIGNS:
        L += [f"### {name}", "", "| N extra | " + " | ".join(KINDS) + " |",
              "|---:|" + "---:|" * len(KINDS)]
        for n_extra in N_EXTRA:
            base = next(r for r in rows if r["landscape"] == name
                        and r["n_extra"] == n_extra and r["kind"] == "pair")["precision_at_k"]
            cells = []
            for kind in KINDS:
                v = next(r for r in rows if r["landscape"] == name
                         and r["n_extra"] == n_extra and r["kind"] == kind)["precision_at_k"]
                cells.append(f"**{v:.3f}**" if v > base else f"{v:.3f}")
            L.append(f"| {n_extra} | " + " | ".join(cells) + " |")
        L.append("")
    L += ["**Bold** beats the `pair` baseline on the same row.", ""]
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
