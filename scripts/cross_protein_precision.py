"""Can the encoder transfer across proteins, where one-hot interaction terms cannot?

`results/representation_precision.md` found that on a single landscape the frozen 650M
SaProt embedding adds exactly nothing to one-hot pairwise: GB1 0.227 -> 0.227, TrpB4
0.177 -> 0.177, and the registered MSA-Transformer prior scores 0.000 at the top.

That is not a verdict on the encoder, because one-hot interaction terms are defined PER
LANDSCAPE. They are undefined on a protein the model has never seen, so they cannot be
the answer for a new design target. An embedding can be. This script asks whether it is.

Held-out protein L, and every arm scored on the SAME test rows of L:

  prior         the registered zero-shot score. Transfers for free, trains on nothing.
  emb-transfer  ridge on pooled embeddings from the OTHER landscapes, fitness z-scored
                per landscape because DMS scales are not comparable -- the proposal's
                own per-assay standardisation.
  emb-xfer+prior   both, since the prior is free and might be complementary.
  pair-local    pairwise one-hot trained on L's OWN singles + N higher-order. The
                within-protein champion, and the comparison that matters: a campaign
                can always just measure its own target.
  emb-local     embeddings trained on L's own data, to separate "transfer fails" from
                "this embedding carries little for this landscape".

The question a design campaign actually asks is whether transfer beats measuring, so
`pair-local` is the bar, not `prior`.

Writes `results/cross_protein_precision.json` and `.md`.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from biodreamer.eval.campaign import EMBED_BACKBONE, PRIOR_REGISTERED, PRIOR_SUBSTITUTE, load_campaign

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results" / "cross_protein_precision.json"
OUT_MD = ROOT / "results" / "cross_protein_precision.md"

NAMES = ("GB1", "TrpB4", "TEV", "ParD3")
N_LOCAL = 2000          # higher-order variants a campaign measures on its own target
N_PER_SOURCE = 30000    # subsample per source landscape; 1280 features need no more
SEEDS = range(3)
TOPK = 100
ARMS = ("prior", "emb-transfer", "emb-xfer+prior", "pair-local", "emb-local")


def onehot_pair(variants: np.ndarray, alphabet: list[str]) -> np.ndarray:
    n, L = variants.shape
    A = len(alphabet)
    code = {a: i for i, a in enumerate(alphabet)}
    idx = np.vectorize(lambda c: code.get(c, 0))(variants)
    rows = np.arange(n)
    oh = np.zeros((n, L * A), dtype=np.float32)
    for s in range(L):
        oh[rows, s * A + idx[:, s]] = 1.0
    blocks = [oh]
    for i in range(L):
        for j in range(i + 1, L):
            blk = np.zeros((n, A * A), dtype=np.float32)
            blk[rows, idx[:, i] * A + idx[:, j]] = 1.0
            blocks.append(blk)
    return np.concatenate(blocks, axis=1)


def ridge(X: np.ndarray, y: np.ndarray, lam: float = 1.0) -> np.ndarray:
    A = np.c_[X, np.ones(len(X), dtype=np.float32)].astype(np.float64)
    reg = lam * np.eye(A.shape[1])
    reg[-1, -1] = 0.0
    return np.linalg.solve(A.T @ A + reg, A.T @ y)


def apply(X: np.ndarray, beta: np.ndarray) -> np.ndarray:
    return np.c_[X, np.ones(len(X), dtype=np.float32)].astype(np.float64) @ beta


def precision(pred: np.ndarray, y: np.ndarray) -> dict:
    k = min(TOPK, len(y))
    true_top = set(np.argsort(-y)[:k].tolist())
    top = np.argsort(-pred)[:k]
    return {"precision_at_k": len([i for i in top if i in true_top]) / k,
            "spearman": float(spearmanr(pred, y).statistic),
            "best_found": float(np.max(y[top])), "test_optimum": float(np.max(y))}


def main() -> None:
    camps, priors = {}, {}
    for n in NAMES:
        c = load_campaign(n)
        camps[n] = c
        pn = PRIOR_REGISTERED if PRIOR_REGISTERED in c.priors else PRIOR_SUBSTITUTE
        priors[n] = (pn, np.asarray(c.priors[pn], dtype=np.float64))

    rows = []
    for held in NAMES:
        c = camps[held]
        y_all = c.landscape.fitness[c.feat_rows]
        order = c.landscape.order()[c.feat_rows]
        pn, pr = priors[held]

        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            tr = np.flatnonzero(order == 1)
            pool = np.flatnonzero(order >= 2)
            tr = np.concatenate([tr, rng.choice(pool, size=min(N_LOCAL, len(pool)), replace=False)])
            mask = np.zeros(len(y_all), bool)
            mask[tr] = True
            te = np.flatnonzero(~mask)
            y_te = y_all[te]

            # sources: every other landscape, fitness z-scored per landscape
            Xs, ys = [], []
            for src in NAMES:
                if src == held:
                    continue
                sc = camps[src]
                yv = sc.landscape.fitness[sc.feat_rows]
                take = rng.choice(len(yv), size=min(N_PER_SOURCE, len(yv)), replace=False)
                Xs.append(sc.emb[take].astype(np.float32))
                z = (yv[take] - yv.mean()) / (yv.std() or 1.0)
                ys.append(z)
            Xsrc, ysrc = np.concatenate(Xs), np.concatenate(ys)

            emb_te = c.emb[te].astype(np.float32)
            preds = {
                "prior": pr[te],
                "emb-transfer": apply(emb_te, ridge(Xsrc, ysrc)),
                "pair-local": apply(onehot_pair(c.landscape.variants[c.feat_rows[te]],
                                                c.landscape.alphabet),
                                    ridge(onehot_pair(c.landscape.variants[c.feat_rows[tr]],
                                                      c.landscape.alphabet), y_all[tr])),
                "emb-local": apply(emb_te, ridge(c.emb[tr].astype(np.float32), y_all[tr])),
            }
            t = preds["emb-transfer"]
            zt = (t - t.mean()) / (t.std() or 1.0)
            zp = (pr[te] - pr[te].mean()) / (pr[te].std() or 1.0)
            preds["emb-xfer+prior"] = zt + zp

            for arm, p in preds.items():
                rows.append({"held_out": held, "arm": arm, "seed": seed, "prior_name": pn,
                             "n_test": int(len(te)), **precision(p, y_te)})
            print(f"  {held:6} seed={seed} " + "  ".join(
                f"{a}={precision(p, y_te)['precision_at_k']:.3f}" for a, p in preds.items()))

    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    def mean(held, arm, key="precision_at_k"):
        v = [r[key] for r in rows if r["held_out"] == held and r["arm"] == arm]
        return float(np.mean(v))

    L = [f"# Does the encoder transfer across proteins, where one-hot cannot?", "",
         f"Embedding `{EMBED_BACKBONE}` pooled; prior `{PRIOR_REGISTERED}` or "
         f"`{PRIOR_SUBSTITUTE}`. Transfer arms train on the other landscapes with fitness "
         f"z-scored per landscape; local arms train on the held-out protein's own singles "
         f"+ {N_LOCAL} higher-order variants. **Every arm is scored on the same test rows.** "
         f"Mean of {len(list(SEEDS))} seeds. **`pair-local` is the bar** -- a campaign can "
         "always measure its own target instead of transferring.", "",
         "| held out | " + " | ".join(ARMS) + " |", "|---|" + "---:|" * len(ARMS)]
    for held in NAMES:
        bar = mean(held, "pair-local")
        cells = []
        for arm in ARMS:
            v = mean(held, arm)
            cells.append(f"**{v:.3f}**" if arm != "pair-local" and v > bar else f"{v:.3f}")
        L.append(f"| {held} | " + " | ".join(cells) + " |")
    L += ["", "**Bold** beats `pair-local` on the same row.", "",
          "Global Spearman on the same runs, for contrast with the precision above:", "",
          "| held out | " + " | ".join(ARMS) + " |", "|---|" + "---:|" * len(ARMS)]
    for held in NAMES:
        L.append(f"| {held} | " + " | ".join(f"{mean(held, a, 'spearman'):.3f}" for a in ARMS) + " |")
    L.append("")
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
