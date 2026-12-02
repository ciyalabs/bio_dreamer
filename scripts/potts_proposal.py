"""Candidate generation where the action space is NOT restricted to measured variants.

`results/his3_proposal.md` found that where a campaign draws its candidates makes no
difference on HIS3: uniform, local and mixed all land at median rank ~8. That null is an
artefact of the benchmark, and the arithmetic says so. HIS3 restricts candidates to the
496,137 variants somebody already measured -- a tiny, heavily enriched slice of 20^171 --
so a uniform draw across 14 rounds already surfaces ~84 of the true top 100 and leaves
nothing for generation to add.

A real campaign can synthesise any sequence. Then the pool is 20^L, a uniform draw
contains nothing good at all, and candidate generation is the whole problem. Potts
landscapes can be evaluated at ANY sequence, so they can test exactly what the
measured-variant benchmarks structurally cannot.

Same surrogate, same selection rule and same budget as the HIS3 run; the only change is
that the candidate space is the full sequence space rather than a measured subset.

  random   uniform random sequences over 20^L.
  local    sequences within MAX_HAM substitutions of the best found so far.
  mixed    half of each.

If `local` dominates here while tying on HIS3, the benchmark's restriction -- not the
method -- is what hid the value of candidate generation, and that is a statement about
how this field evaluates rather than about any model.

Writes `results/potts_proposal.json` and `.md`.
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
from his3_mlp import MLP  # noqa: E402

from biodreamer.eval.potts import PottsLandscape  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results" / "potts_proposal.json"
OUT_MD = ROOT / "results" / "potts_proposal.md"
DEV = os.environ.get("BD_DEVICE", "cuda" if torch.cuda.is_available() else "cpu")

SITES = tuple(int(x) for x in os.environ.get("BD_SITES", "16,32").split(","))
N_RES = 20
BUDGET = int(os.environ.get("BD_BUDGET", "8000"))
SOURCES = ("random", "local", "mixed")
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(5))
SEED_SET = 1000
ROUND = 500
CAND = 20000
ANCHORS = 10
MAX_HAM = 2
EPOCHS_FIRST, EPOCHS_WARM = 300, 100
TAG = os.environ.get("BD_TAG", "")


def onehot(S: np.ndarray, A: int) -> torch.Tensor:
    n, L = S.shape
    oh = torch.zeros(n, L * A)
    idx = torch.tensor(S, dtype=torch.long)
    for s in range(L):
        oh[torch.arange(n), s * A + idx[:, s]] = 1.0
    return oh


def seqs_of(S: np.ndarray, alpha: list[str]) -> list[str]:
    return ["".join(alpha[i] for i in row) for row in S]


def propose(source, rng, L, best_S, n):
    if source == "random":
        return rng.integers(0, N_RES, size=(n, L))
    if source == "local":
        base = best_S[rng.integers(0, len(best_S), size=n)]
        out = base.copy()
        for r in range(n):
            for p in rng.choice(L, size=rng.integers(1, MAX_HAM + 1), replace=False):
                out[r, p] = rng.integers(0, N_RES)
        return out
    half = n // 2
    return np.concatenate([propose("local", rng, L, best_S, half),
                           propose("random", rng, L, best_S, n - half)])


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


def campaign(pl, L, source, seed) -> dict:
    rng = np.random.default_rng(seed)
    alpha = list(pl.alphabet)
    S = rng.integers(0, N_RES, size=(SEED_SET, L))
    y = pl.fitness_many(seqs_of(S, alpha))
    model, first = None, True
    while len(y) < BUDGET:
        X = onehot(S, N_RES)
        yt = torch.tensor((y - y.mean()) / (y.std() or 1.0), dtype=torch.float32)
        if model is None:
            model = MLP(X.shape[1]).to(DEV)
        model = train(model, X, yt, EPOCHS_FIRST if first else EPOCHS_WARM, seed)
        first = False
        best_S = S[np.argsort(-y)[:ANCHORS]]
        cand = propose(source, rng, L, best_S, CAND)
        with torch.no_grad():
            Xc = onehot(cand, N_RES)
            mu = torch.cat([model(Xc[k:k + 8192].to(DEV)).cpu()
                            for k in range(0, len(Xc), 8192)]).numpy()
        take = cand[np.argsort(-mu)[:min(ROUND, BUDGET - len(y))]]
        S = np.concatenate([S, take])
        y = np.concatenate([y, pl.fitness_many(seqs_of(take, alpha))])
    return {"n_sites": L, "source": source, "seed": seed, "budget": len(y),
            "best_found": float(y.max())}


def main() -> None:
    rows = []
    for L in SITES:
        for seed in SEEDS:
            pl = PottsLandscape.random(n_sites=L, n_residues=N_RES,
                                       coupling_strength=1.0, seed=seed)
            for source in SOURCES:
                r = campaign(pl, L, source, seed)
                rows.append(r)
                print(f"  L={L:3d} seed={seed} {source:7} best={r['best_found']:+.3f}",
                      flush=True)
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    out = ["# Candidate generation when the action space is the full sequence space", "",
           f"Potts landscapes, {N_RES} residues per site, budget **{BUDGET:,}** oracle "
           f"calls, rounds of {ROUND}, warm-started MLP, {len(SEEDS)} seeds. Fitness is "
           "exact for ANY sequence, so candidates are not restricted to a measured "
           "subset — which is the one thing `results/his3_proposal.md` could not vary.", "",
           "Higher is better; these are Potts energies, compare within a row.", "",
           "| sites | " + " | ".join(SOURCES) + " |", "|---:|" + "---:|" * len(SOURCES)]
    for L in SITES:
        cells = []
        for s in SOURCES:
            v = [r["best_found"] for r in rows if r["n_sites"] == L and r["source"] == s]
            cells.append(f"{np.mean(v):+.3f}" if v else "—")
        best = max(range(len(SOURCES)),
                   key=lambda i: float(cells[i]) if cells[i] != "—" else -9e9)
        cells[best] = f"**{cells[best]}**"
        out.append(f"| {L} | " + " | ".join(cells) + " |")
    out += ["", "On HIS3 all three sources tied at median rank ~8, because the benchmark "
            "restricts candidates to 496,137 already-measured variants and a uniform draw "
            "over 14 rounds already surfaces ~84 of the true top 100. Here a uniform draw "
            "is over 20^L and contains nothing good. A gap that appears here and not there "
            "is a property of the EVALUATION, not of the method.", ""]
    OUT_MD.write_text("\n".join(out) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
