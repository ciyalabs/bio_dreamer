"""Active learning on HIS3, properly: more seeds, more budgets, and the explore axis.

`results/his3_active.md` found adaptive sampling escaping the coverage limit that no
model class could -- random finds roughly the 83rd best variant of 496,137 on 8,000
measurements, exploitation the 3rd to 22nd, and one UCB seed the landscape maximum. That
run had three seeds and one budget, and it could not separate exploitation from
information-seeking. This answers the question it raised.

Four strategies over one axis, so the comparison means something:

  random     spend the whole budget at once. The baseline.
  exploit    measure the top predictions. beta = 0: pursue, never probe.
  ucb-1      mean + 1 * ensemble disagreement.
  ucb-2      mean + 2 * ensemble disagreement. Buys more information per round.

Each round refits by WARM-STARTING from the previous round's weights rather than
retraining from scratch, which is both what a real campaign does and what makes 10 seeds
x 4 budgets x 4 strategies affordable.

The metric is what a campaign gets: how many variants in the whole landscape beat the
best one found. Reported with the paired difference against `random` on the same seed,
because the seeds differ enormously in difficulty and an unpaired mean hides that.

Writes `results/his3_active_full.json` and `.md`.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from his3_mlp import MLP, onehot_t  # noqa: E402
from his3_scale_test import load  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"his3_active_full{TAG}.json"
OUT_MD = ROOT / "results" / f"his3_active_full{TAG}.md"
DEV = os.environ.get("BD_DEVICE", "cuda" if torch.cuda.is_available() else "cpu")

BUDGETS = tuple(int(x) for x in os.environ.get("BD_BUDGETS", "2000,4000,8000,16000").split(","))
STRATEGIES = ("random", "exploit", "ucb-1", "ucb-2")
# Sharded by seed so several processes can share one GPU: each gets a disjoint set and
# writes its own file, merged afterwards by scripts/merge_active.py.
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(int(os.environ.get("BD_SEEDS", "10"))))
SEED_SET = 1000
ROUND = 500
ENSEMBLE = 3
EPOCHS_FIRST = 400
EPOCHS_WARM = 120
CAND = 60000


def train(model, X, y, epochs, seed):
    torch.manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    Xd, yd = X.to(DEV), y.to(DEV)
    bs = min(1024, len(yd))
    model.train()
    for _ in range(epochs):
        idx = torch.randperm(len(yd), device=DEV)
        for k in range(0, len(yd), bs):
            b = idx[k:k + bs]
            opt.zero_grad()
            nn.functional.mse_loss(model(Xd[b]), yd[b]).backward()
            opt.step()
    return model.eval()


@torch.no_grad()
def predict_rows(models, S_rows: np.ndarray, A: int, chunk: int = 8192):
    """Score candidates in chunks, building their one-hot a chunk at a time.

    Materialising the whole candidate block first costs 60,000 x 3,420 floats -- 820 MB
    per call, per process -- which is what stops several campaigns sharing one box.
    """
    mus, sds = [], []
    for k in range(0, len(S_rows), chunk):
        X = onehot_t(S_rows[k:k + chunk], A).to(DEV)
        P = torch.stack([m(X) for m in models])
        mus.append(P.mean(0).cpu().numpy())
        sds.append((P.std(0) if len(models) > 1 else torch.zeros_like(P[0])).cpu().numpy())
    return np.concatenate(mus), np.concatenate(sds)


def campaign(S, y, A, strategy: str, budget: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    n = len(y)
    measured = set(rng.choice(n, size=min(SEED_SET, budget), replace=False).tolist())
    beta = {"exploit": 0.0, "ucb-1": 1.0, "ucb-2": 2.0}.get(strategy, 0.0)
    n_models = 1 if strategy == "exploit" else ENSEMBLE
    models, first = None, True

    if strategy == "random":
        if budget > len(measured):
            pool = np.setdiff1d(np.arange(n), np.fromiter(measured, int))
            measured |= set(rng.choice(pool, size=budget - len(measured), replace=False).tolist())
    else:
        while len(measured) < budget:
            tr = np.fromiter(measured, int)
            ytr = y[tr]
            Xtr = onehot_t(S[tr], A)
            yt = torch.tensor((ytr - ytr.mean()) / (ytr.std() or 1.0), dtype=torch.float32)
            if models is None:
                models = [MLP(Xtr.shape[1]).to(DEV) for _ in range(n_models)]
            ep = EPOCHS_FIRST if first else EPOCHS_WARM
            models = [train(m, Xtr, yt, ep, seed * 100 + i) for i, m in enumerate(models)]
            first = False
            unmeasured = np.setdiff1d(np.arange(n), tr)
            cand = rng.choice(unmeasured, size=min(CAND, len(unmeasured)), replace=False)
            mu, sd = predict_rows(models, S[cand], A)
            take = cand[np.argsort(-(mu + beta * sd))[:min(ROUND, budget - len(measured))]]
            measured |= set(take.tolist())

    idx = np.fromiter(measured, int)
    best = float(y[idx].max())
    return {"strategy": strategy, "budget": budget, "seed": seed, "n_measured": len(idx),
            "best_found": best, "n_better": int((y > best).sum()),
            "frac_of_max": best / float(y.max())}


def main() -> None:
    S, y, L, A = load()
    S = S.astype(np.int8)   # 496k x 171 int64 is 678 MB per process; int8 is 85 MB
    ymax = float(y.max())
    print(f"  HIS3 {len(y):,} variants, {L} positions, max={ymax:.3f}, dev={DEV}")
    rows = []
    for budget in BUDGETS:
        for strategy in STRATEGIES:
            for seed in SEEDS:
                r = campaign(S, y, A, strategy, budget, seed)
                rows.append(r)
            v = [x["n_better"] for x in rows if x["budget"] == budget and x["strategy"] == strategy]
            print(f"  B={budget:6d} {strategy:8} n_better median={np.median(v):6.0f} "
                  f"mean={np.mean(v):7.1f} best={min(v)}", flush=True)
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    def get(b, s, k="n_better"):
        return np.array([r[k] for r in sorted((x for x in rows if x["budget"] == b
                                               and x["strategy"] == s), key=lambda x: x["seed"])])

    out = ["# Active learning on HIS3: how much does choosing what to measure buy?", "",
           f"{len(y):,} variants over {L} positions; landscape maximum {ymax:.3f}. Every "
           f"strategy gets the same budget, {SEED_SET:,} of it random before any model "
           f"exists, then rounds of {ROUND}. {len(SEEDS)} seeds. Models warm-start "
           "across rounds.", "",
           "**How many variants in the whole landscape beat the best one found** — lower "
           "is better, 0 means the campaign found the global optimum.", "",
           "| budget | " + " | ".join(STRATEGIES) + " |", "|---:|" + "---:|" * len(STRATEGIES)]
    for b in BUDGETS:
        cells = []
        for s in STRATEGIES:
            v = get(b, s)
            cells.append(f"{np.median(v):.0f} ({np.percentile(v,25):.0f}–{np.percentile(v,75):.0f})")
        out.append(f"| {b:,} | " + " | ".join(cells) + " |")
    out += ["", "Median, with the interquartile range. ", "",
            "## Paired against random, same seed", "",
            "| budget | " + " | ".join(s for s in STRATEGIES if s != "random")
            + " | seeds improved |", "|---:|" + "---:|" * len(STRATEGIES)]
    for b in BUDGETS:
        base = get(b, "random")
        cells, wins = [], []
        for s in STRATEGIES:
            if s == "random":
                continue
            d = base - get(b, s)
            cells.append(f"{np.median(d):+.0f}")
            wins.append(f"{s} {int((d > 0).sum())}/{len(d)}")
        out.append(f"| {b:,} | " + " | ".join(cells) + " | " + ", ".join(wins) + " |")
    out += ["", "Positive means the strategy beat random on that seed: the number of "
            "variants it ranks above random's best.", "",
            "| budget | strategy | reached the global optimum |", "|---:|---|---:|"]
    for b in BUDGETS:
        for s in STRATEGIES:
            v = get(b, s)
            if (v == 0).any():
                out.append(f"| {b:,} | {s} | {int((v == 0).sum())}/{len(v)} |")
    out.append("")
    OUT_MD.write_text("\n".join(out) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
