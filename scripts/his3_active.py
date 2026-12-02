"""If random sampling cannot cover the interaction space, does ADAPTIVE sampling escape it?

`results/his3_mlp.md` established that HIS3's top is unreachable from random
measurements by any model class: an MLP that can represent arbitrary-order interactions
reaches Spearman 0.83 and identifies the top 100 at about three times chance. The cause
is combinatorial, not architectural -- the top-100 carry 5-9 simultaneous mutations, and
there are 7.5e11 order-7 position combinations over 171 positions against 32,000 draws.

No model fixes that. But the premise is RANDOM sampling, and a campaign does not have to
sample randomly. If each round's measurements are chosen to pursue what the model
currently believes, coverage stops being the binding constraint and becomes a search
problem. That is the project's own train-propose-test-retrain loop, and it is the last
lever the day has not pulled.

The metric changes with the question. Precision@100 compares rankings on a FIXED test
set; an adaptive strategy chooses what it measures, so the fair comparison is what a
campaign actually gets: the best variant found inside the budget, and where that variant
sits in the landscape's true ordering.

  random     spend the whole budget on random draws. The baseline the MLP result used.
  exploit    rounds of (fit, measure the top predictions not yet measured).
  ucb        the same with an ensemble, scoring mean + beta * disagreement, so the
             budget also buys information rather than only pursuing the current best.

Writes `results/his3_active.json` and `.md`.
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
OUT_JSON = ROOT / "results" / "his3_active.json"
OUT_MD = ROOT / "results" / "his3_active.md"
DEV = os.environ.get("BD_DEVICE", "cuda" if torch.cuda.is_available() else "cpu")

BUDGET = int(os.environ.get("BD_BUDGET", "8000"))
SEED_SET = 1000           # random draws before any model exists
ROUND = 500               # measurements bought per round
ENSEMBLE = 3
BETA = 1.0
SEEDS = range(3)
EPOCHS = 400
CAND = 60000              # candidate pool scored each round, for tractability


def fit_one(X, y, seed, epochs=EPOCHS):
    torch.manual_seed(seed)
    m = MLP(X.shape[1]).to(DEV)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
    Xd, yd = X.to(DEV), y.to(DEV)
    bs = min(1024, len(yd))
    for _ in range(epochs):
        idx = torch.randperm(len(yd), device=DEV)
        for k in range(0, len(yd), bs):
            b = idx[k:k + bs]
            opt.zero_grad()
            nn.functional.mse_loss(m(Xd[b]), yd[b]).backward()
            opt.step()
    return m.eval()


@torch.no_grad()
def predict(models, X):
    ps = []
    for m in models:
        ps.append(torch.cat([m(X[k:k + 8192].to(DEV)).cpu()
                             for k in range(0, len(X), 8192)]).numpy())
    P = np.stack(ps)
    return P.mean(0), P.std(0)


def campaign(S, y, A, strategy: str, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    n = len(y)
    measured = set(rng.choice(n, size=SEED_SET, replace=False).tolist())
    if strategy == "random":
        measured |= set(rng.choice(n, size=BUDGET - SEED_SET, replace=False).tolist())
    else:
        while len(measured) < BUDGET:
            tr = np.fromiter(measured, int)
            ytr = y[tr]
            Xtr = onehot_t(S[tr], A)
            yt = torch.tensor((ytr - ytr.mean()) / (ytr.std() or 1.0), dtype=torch.float32)
            k = ENSEMBLE if strategy == "ucb" else 1
            models = [fit_one(Xtr, yt, seed * 10 + i) for i in range(k)]
            unmeasured = np.setdiff1d(np.arange(n), tr, assume_unique=False)
            cand = rng.choice(unmeasured, size=min(CAND, len(unmeasured)), replace=False)
            mu, sd = predict(models, onehot_t(S[cand], A))
            acq = mu + (BETA * sd if strategy == "ucb" else 0.0)
            take = cand[np.argsort(-acq)[:min(ROUND, BUDGET - len(measured))]]
            measured |= set(take.tolist())
    idx = np.fromiter(measured, int)
    best = float(y[idx].max())
    rank = int((y > best).sum())        # how many variants in the whole landscape beat it
    return {"strategy": strategy, "seed": seed, "budget": len(idx), "best_found": best,
            "n_better_in_landscape": rank,
            "hit_top100": bool(rank < 100), "hit_top1pct": bool(rank < 0.01 * len(y))}


def main() -> None:
    S, y, L, A = load()
    print(f"  HIS3 {len(y):,} variants, {L} positions; budget {BUDGET}, dev={DEV}")
    print(f"  landscape max = {y.max():.3f}; top-100 threshold = {np.sort(y)[-100]:.3f}")
    rows = []
    for strategy in ("random", "exploit", "ucb"):
        for seed in SEEDS:
            r = campaign(S, y, A, strategy, seed)
            rows.append(r)
            print(f"  {strategy:8} seed={seed} best={r['best_found']:.3f} "
                  f"beaten_by={r['n_better_in_landscape']:,} top100={r['hit_top100']}", flush=True)
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    def m(s, k):
        return float(np.mean([r[k] for r in rows if r["strategy"] == s]))

    out = ["# Does adaptive sampling escape the coverage limit?", "",
           f"HIS3, {len(y):,} variants over {L} positions, budget **{BUDGET:,}** "
           f"measurements for every strategy, {SEED_SET:,} of them random before any "
           f"model exists. Rounds of {ROUND}. Mean of {len(list(SEEDS))} seeds.", "",
           "`results/his3_mlp.md` showed random sampling reaching the top 100 at about "
           "three times chance regardless of model class, because the order-7 interaction "
           "space is 7.5e11 wide against tens of thousands of draws. The question here is "
           "whether choosing what to measure changes that.", "",
           f"Landscape maximum **{y.max():.3f}**; a variant must exceed "
           f"**{np.sort(y)[-100]:.3f}** to be in the true top 100.", "",
           "| strategy | best found | variants that beat it | reached top 100 |",
           "|---|---:|---:|---|"]
    for s in ("random", "exploit", "ucb"):
        hits = sum(1 for r in rows if r["strategy"] == s and r["hit_top100"])
        out.append(f"| {s} | {m(s,'best_found'):.3f} | {m(s,'n_better_in_landscape'):,.0f} "
                   f"| {hits}/{len(list(SEEDS))} |")
    out += ["", "**What a campaign gets** is the first column: adaptive sampling earning "
            "its budget means finding a better protein, not a better correlation.", ""]
    OUT_MD.write_text("\n".join(out) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
