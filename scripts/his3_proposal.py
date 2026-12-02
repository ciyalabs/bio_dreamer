"""Where should a campaign's candidates come from?

`results/his3_active_full.md` showed that choosing WHICH candidates to measure beats
random selection decisively. But every strategy there drew its candidates from the same
place: 60,000 uniformly random unmeasured variants, scored by the model, top ones bought.
The model only ever RANKED a random pool.

That is not what the proposal's architecture is for. A world model exists to propose
where to look -- to generate candidates near what already works, by imagining the effect
of further mutations, rather than hoping a uniform draw contains something good. On a
landscape of 496,137 variants with a top-100 that is 0.02% of it, a uniform pool rarely
contains anything near the top at all, so ranking it well cannot help much.

So this holds the SELECTION rule fixed -- always measure the model's top predictions --
and varies only where the candidates come from:

  random   60,000 uniformly random unmeasured variants. What the previous run did.
  local    unmeasured variants within Hamming distance <= 2 of the best measured so far.
           Local search in sequence space: exploit the neighbourhood of what works.
  mixed    half of each, so the pool can escape a local basin while still concentrating.

Everything else -- budget, round size, warm-started MLP, seeds -- matches
`his3_active_full.py`, so the `random` arm here reproduces `exploit` there and the
comparison is like for like.

Writes `results/his3_proposal.json` and `.md`.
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
from his3_active_full import EPOCHS_FIRST, EPOCHS_WARM, predict_rows, train  # noqa: E402
from his3_mlp import MLP  # noqa: E402
from his3_scale_test import load  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results" / "his3_proposal.json"
OUT_MD = ROOT / "results" / "his3_proposal.md"
DEV = os.environ.get("BD_DEVICE", "cuda" if torch.cuda.is_available() else "cpu")

BUDGET = int(os.environ.get("BD_BUDGET", "8000"))
SOURCES = ("random", "local", "mixed")
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(10))
SEED_SET = 1000
ROUND = 500
CAND = 60000
ANCHORS = 10          # best measured variants the local pool is built around
MAX_HAM = 2
TAG = os.environ.get("BD_TAG", "")


def local_pool(S: np.ndarray, anchors: np.ndarray, measured: np.ndarray,
               rng, want: int) -> np.ndarray:
    """Unmeasured variants within MAX_HAM substitutions of any anchor."""
    keep = np.zeros(len(S), dtype=bool)
    for a in anchors:
        d = (S != S[a]).sum(axis=1)
        keep |= d <= MAX_HAM
    keep[measured] = False
    idx = np.flatnonzero(keep)
    if len(idx) > want:
        idx = rng.choice(idx, size=want, replace=False)
    return idx


def campaign(S, y, A, source: str, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    n = len(y)
    measured = set(rng.choice(n, size=SEED_SET, replace=False).tolist())
    model, first = None, True
    rounds_local_empty = 0
    while len(measured) < BUDGET:
        tr = np.fromiter(measured, int)
        ytr = y[tr]
        from his3_mlp import onehot_t
        Xtr = onehot_t(S[tr], A)
        yt = torch.tensor((ytr - ytr.mean()) / (ytr.std() or 1.0), dtype=torch.float32)
        if model is None:
            model = MLP(Xtr.shape[1]).to(DEV)
        model = train(model, Xtr, yt, EPOCHS_FIRST if first else EPOCHS_WARM, seed)
        first = False

        anchors = tr[np.argsort(-ytr)[:ANCHORS]]
        if source == "random":
            unm = np.setdiff1d(np.arange(n), tr)
            cand = rng.choice(unm, size=min(CAND, len(unm)), replace=False)
        elif source == "local":
            cand = local_pool(S, anchors, tr, rng, CAND)
            if len(cand) < ROUND:                  # neighbourhood exhausted
                rounds_local_empty += 1
                unm = np.setdiff1d(np.arange(n), tr)
                cand = rng.choice(unm, size=min(CAND, len(unm)), replace=False)
        else:
            loc = local_pool(S, anchors, tr, rng, CAND // 2)
            unm = np.setdiff1d(np.arange(n), tr)
            cand = np.concatenate([loc, rng.choice(unm, size=CAND // 2, replace=False)])
        mu, _ = predict_rows([model], S[cand], A)
        take = cand[np.argsort(-mu)[:min(ROUND, BUDGET - len(measured))]]
        measured |= set(take.tolist())

    idx = np.fromiter(measured, int)
    best = float(y[idx].max())
    return {"source": source, "seed": seed, "budget": len(idx), "best_found": best,
            "n_better": int((y > best).sum()), "local_fallbacks": rounds_local_empty}


def main() -> None:
    S, y, L, A = load()
    S = S.astype(np.int8)
    print(f"  HIS3 {len(y):,} variants, {L} positions, budget {BUDGET}, dev={DEV}")
    rows = []
    for source in SOURCES:
        for seed in SEEDS:
            r = campaign(S, y, A, source, seed)
            rows.append(r)
            print(f"  {source:7} seed={seed} best={r['best_found']:.3f} "
                  f"n_better={r['n_better']:,} fallbacks={r['local_fallbacks']}", flush=True)
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    def get(s):
        return np.array([r["n_better"] for r in sorted((x for x in rows if x["source"] == s),
                                                       key=lambda x: x["seed"])])
    out = ["# Where should a campaign's candidates come from?", "",
           f"HIS3, {len(y):,} variants over {L} positions, budget **{BUDGET:,}** for every "
           f"arm, rounds of {ROUND}, warm-started MLP, {len(SEEDS)} seeds. The SELECTION "
           "rule is identical throughout — always measure the model's top predictions — "
           "so the only thing varying is the pool those predictions are ranked over.", "",
           "**How many of the 496,137 variants beat the best one found.** Lower is better.", "",
           "| candidate source | median | IQR | best seed |", "|---|---:|---|---:|"]
    for s in SOURCES:
        v = get(s)
        if len(v):
            out.append(f"| {s} | {np.median(v):.0f} | {np.percentile(v,25):.0f}–"
                       f"{np.percentile(v,75):.0f} | {v.min()} |")
    if len(get("random")) and len(get("local")):
        d = get("random") - get("local")
        out += ["", f"Paired against `random` on the same seed, `local` is better on "
                f"**{int((d>0).sum())}/{len(d)}** seeds, median difference "
                f"**{np.median(d):+.0f}**.", ""]
    out += ["> A uniform pool of 60,000 from 496,137 contains about 12 of the true top "
            "100 by chance. Ranking it perfectly cannot do better than what it contains, "
            "which is the ceiling the `random` arm is pressed against and the reason "
            "candidate GENERATION, not candidate scoring, is the world model's job here.", ""]
    OUT_MD.write_text("\n".join(out) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
