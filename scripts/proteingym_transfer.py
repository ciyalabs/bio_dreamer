"""Does the pooled encoder transfer across the seven ProteinGym planning assays?

`results/cross_protein_precision.md` found transfer failing on the four complete
landscapes, but four unrelated proteins is close to the hardest possible transfer test
and a null there is weak evidence. This repeats it on the seven planning assays, which
are already cached, give seven leave-one-out folds instead of four, and are the assays
World Model B was actually trained on.

None of the seven is in `splits/heldout.yaml`, so leave-one-assay-out among them does
not touch the leakage firewall. The H4 landscapes are excluded for exactly that reason.

Arms, all scored on the same held-out rows of the held-out assay:

  prior-free    no training at all -- the mean ESM-2 zero-shot score if present,
                otherwise skipped. A floor that costs nothing.
  emb-transfer  ridge on pooled embeddings of the OTHER six assays, each assay's score
                z-scored because DMS scales are not comparable across assays.
  emb-local     ridge on the held-out assay's own training draw. Separates "transfer
                fails" from "this embedding carries little anywhere".
  pair-local    NOT AVAILABLE and that is the point. These assays are not
                combinatorially complete over a fixed site set, so site-pair indicators
                are not defined. Whatever the encoder is for, it is for this case.

Reported on precision@100 and on global Spearman, because every experiment in this
sequence has found the two ranking models differently.

Writes `results/proteingym_transfer.json` and `.md`.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from biodreamer.protein_dreamer.cache import sequence_hash
from biodreamer.reward.data import assays_for, detection_limits, load_assay

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "processed" / "pooled_cache"
BACKBONE = "westlake-repl_SaProt_650M_AF2"
OUT_JSON = ROOT / "results" / "proteingym_transfer.json"
OUT_MD = ROOT / "results" / "proteingym_transfer.md"

N_LOCAL = 2000
N_PER_SOURCE = 20000
SEEDS = range(3)
TOPK = 100


def load(name: str, limits) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(embeddings, score, order) for the variants that have a cached embedding."""
    a = load_assay(name, limits)
    z = np.load(CACHE / f"{BACKBONE}__{name}.npz")
    row = {k: i for i, k in enumerate(z["keys"])}
    hit = np.array([sequence_hash(str(s)) in row for s in a.sequence])
    idx = [row[sequence_hash(str(s))] for s in a.sequence[hit]]
    return z["emb"][idx].astype(np.float32), a.score[hit], a.order[hit]


def ridge(X: np.ndarray, y: np.ndarray, lam: float = 1.0) -> np.ndarray:
    A = np.c_[X, np.ones(len(X), dtype=np.float32)].astype(np.float64)
    reg = lam * np.eye(A.shape[1])
    reg[-1, -1] = 0.0
    return np.linalg.solve(A.T @ A + reg, A.T @ y)


def apply(X: np.ndarray, beta: np.ndarray) -> np.ndarray:
    return np.c_[X, np.ones(len(X), dtype=np.float32)].astype(np.float64) @ beta


def score(pred: np.ndarray, y: np.ndarray) -> dict:
    k = min(TOPK, len(y))
    top_true = set(np.argsort(-y)[:k].tolist())
    top = np.argsort(-pred)[:k]
    return {"precision_at_k": len([i for i in top if i in top_true]) / k,
            "spearman": float(spearmanr(pred, y).statistic)}


def main() -> None:
    limits = detection_limits()
    names = assays_for("planning")
    data = {}
    for n in names:
        try:
            data[n] = load(n, limits)
            print(f"  loaded {n}: {data[n][0].shape[0]} variants with embeddings")
        except Exception as e:  # noqa: BLE001
            print(f"  SKIP {n}: {e}")
    names = [n for n in names if n in data]

    rows = []
    for held in names:
        Xh, yh, oh = data[held]
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            pool = np.arange(len(yh))
            tr = rng.choice(pool, size=min(N_LOCAL, len(pool) // 2), replace=False)
            mask = np.zeros(len(yh), bool)
            mask[tr] = True
            te = np.flatnonzero(~mask)

            Xs, ys = [], []
            for src in names:
                if src == held:
                    continue
                Xi, yi, _ = data[src]
                take = rng.choice(len(yi), size=min(N_PER_SOURCE, len(yi)), replace=False)
                Xs.append(Xi[take])
                ys.append((yi[take] - yi.mean()) / (yi.std() or 1.0))
            Xsrc, ysrc = np.concatenate(Xs), np.concatenate(ys)

            preds = {
                "emb-transfer": apply(Xh[te], ridge(Xsrc, ysrc)),
                "emb-local": apply(Xh[te], ridge(Xh[tr], yh[tr])),
            }
            for arm, p in preds.items():
                rows.append({"held_out": held, "arm": arm, "seed": seed,
                             "n_test": int(len(te)), "n_train_local": int(len(tr)),
                             **score(p, yh[te])})
        last = {a: np.mean([r["precision_at_k"] for r in rows
                            if r["held_out"] == held and r["arm"] == a])
                for a in ("emb-transfer", "emb-local")}
        print(f"  {held:32} transfer={last['emb-transfer']:.3f} local={last['emb-local']:.3f}")

    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    def m(held, arm, key):
        return float(np.mean([r[key] for r in rows if r["held_out"] == held and r["arm"] == arm]))

    L = ["# Does the pooled encoder transfer across the seven planning assays?", "",
         f"Leave-one-assay-out, `{BACKBONE}` pooled embeddings, ridge, every arm scored on "
         f"the same held-out rows. `emb-transfer` trains on the other six assays with each "
         f"assay z-scored; `emb-local` trains on {N_LOCAL} variants of the held-out assay "
         f"itself. Mean of {len(list(SEEDS))} seeds.", "",
         "Site-pair indicators are **not defined** here -- these assays are not "
         "combinatorially complete over a fixed site set -- which is exactly the case the "
         "encoder is supposed to serve.", "",
         "| held-out assay | precision@100 transfer | precision@100 local | ρ transfer | ρ local |",
         "|---|---:|---:|---:|---:|"]
    for held in names:
        t, lo = m(held, "emb-transfer", "precision_at_k"), m(held, "emb-local", "precision_at_k")
        L.append(f"| {held} | " + ("**" if t > lo else "") + f"{t:.3f}" + ("**" if t > lo else "")
                 + f" | {lo:.3f} | {m(held,'emb-transfer','spearman'):.3f} "
                 f"| {m(held,'emb-local','spearman'):.3f} |")
    tm = float(np.mean([m(h, "emb-transfer", "precision_at_k") for h in names]))
    lm = float(np.mean([m(h, "emb-local", "precision_at_k") for h in names]))
    L += [f"| **mean** | **{tm:.3f}** | **{lm:.3f}** | | |", "",
          "**Bold** means transfer beat training on the assay's own data.", ""]
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}  transfer_mean={tm:.3f} local_mean={lm:.3f}")


if __name__ == "__main__":
    main()
