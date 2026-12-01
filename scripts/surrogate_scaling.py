"""Can a surrogate actually REACH rho >= 0.8 as the variable region grows?

`results/dimension_sweep.md` says planning beats measuring from about 8 variable sites
upward, provided the surrogate reaches rho >= 0.8. That proviso was assumed there, not
earned: the surrogate was synthetic and held at a target. This asks whether a real one
can be fitted to that standard at a realistic measurement budget.

It matters because the winning model from `results/reward_precision.md` does not scale.
One-hot pairwise carries `n_sites*20 + C(n_sites,2)*400` parameters:

    4 sites    2,480      8 sites   10,560      16 sites   48,320      32 sites  198,400

At four sites that is borderline-fittable from ~2,000 measurements, which is why it won.
At sixteen it is twenty-four parameters per measurement, and it cannot be.

So the comparison is against a FACTORISED interaction model: every (site, residue) pair
gets an embedding, and the interaction between two substitutions is the inner product of
theirs. That carries `n_sites*20*rank` parameters -- 2,560 at sixteen sites and rank 8,
nineteen times fewer than one-hot pairwise -- and it is exactly the structure a learned
per-residue representation supplies. If it wins at scale, the encoder's job in this
architecture is **parameter efficiency**, which is a different claim from the fitness
prediction and transfer this project has been testing, and one that has not been refuted.

Writes `results/surrogate_scaling.json` and `.md`.

A CEILING, NOT AN ESTIMATE, and the numbers mean nothing without this. A Potts
landscape IS exactly a field plus pairwise couplings, so the `pairwise` learner here is
PERFECTLY SPECIFIED -- given enough data it recovers the truth and scores rho = 1.000,
which it does at 8,000 measurements. Real landscapes are not purely pairwise: GB1's own
audit puts cross-validated r2 at 0.610 for pairwise against 0.885 at order three, so a
third of its structure is beyond this model class however much data it is given.

So read these as the DATA COST UNDER IDEAL SPECIFICATION -- a lower bound on how many
measurements rho >= 0.8 takes, and an upper bound on the accuracy a pairwise model can
reach. On a real target both move the wrong way.
"""
from __future__ import annotations

import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _parallel import workers  # noqa: E402

import numpy as np
import torch
import torch.nn as nn
from scipy.stats import spearmanr

from biodreamer.eval.potts import PottsLandscape

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"surrogate_scaling{TAG}.json"
OUT_MD = ROOT / "results" / f"surrogate_scaling{TAG}.md"
# CPU by default, and deliberately. The factorised model has at most n_sites*20*(rank+1)
# parameters -- 5,760 at 32 sites -- trained on <= 2,000 samples, so a GPU buys nothing
# and costs correctness: touching CUDA at import time initialises it in the parent, and
# a forked pool worker then dies with "Cannot re-initialize CUDA in forked subprocess".
# Set BD_DEVICE=cuda to override for a single-process run.
DEV = os.environ.get("BD_DEVICE", "cpu")

SITES = (4, 8, 16, 32)
N_RES = 20
BUDGETS = tuple(int(x) for x in os.environ.get('BD_BUDGETS', '500,2000').split(','))
RANK = int(os.environ.get('BD_RANK', '8'))
SEEDS = range(3)
N_TEST = 4000
EPOCHS = int(os.environ.get('BD_EPOCHS', '400'))
TARGET = 0.80          # the bar dimension_sweep.md says planning needs


def encode(seqs: list[str], alphabet: list[str]) -> np.ndarray:
    idx = {a: i for i, a in enumerate(alphabet)}
    return np.array([[idx[c] for c in s] for s in seqs], dtype=np.int64)


def onehot(S: np.ndarray, n_res: int, pairwise: bool) -> np.ndarray:
    n, L = S.shape
    rows = np.arange(n)
    oh = np.zeros((n, L * n_res), dtype=np.float32)
    for s in range(L):
        oh[rows, s * n_res + S[:, s]] = 1.0
    if not pairwise:
        return oh
    blocks = [oh]
    for i in range(L):
        for j in range(i + 1, L):
            blk = np.zeros((n, n_res * n_res), dtype=np.float32)
            blk[rows, S[:, i] * n_res + S[:, j]] = 1.0
            blocks.append(blk)
    return np.concatenate(blocks, axis=1)


def ridge_predict(Xtr: np.ndarray, ytr: np.ndarray, Xte: np.ndarray,
                  lam: float = 1.0) -> np.ndarray:
    """Ridge in whichever space is smaller, returning test predictions directly.

    The primal form builds a feature-by-feature matrix. One-hot pairwise at 32 sites has
    198,400 features, so that matrix is 198,401^2 doubles -- 315 GB, and 18.7 GB already
    at 16 sites. The dual form solves in SAMPLE space instead, which is 2,000 x 2,000
    here whatever the feature count, and gives identical predictions. Centring replaces
    the intercept so neither form needs an unpenalised column.
    """
    ym = float(ytr.mean())
    yc = ytr - ym
    n, d = Xtr.shape
    if d <= n:
        A = Xtr.astype(np.float64)
        w = np.linalg.solve(A.T @ A + lam * np.eye(d), A.T @ yc)
        return Xte.astype(np.float64) @ w + ym
    A = Xtr.astype(np.float64)
    K = A @ A.T
    alpha = np.linalg.solve(K + lam * np.eye(n), yc)
    return (Xte.astype(np.float64) @ (A.T @ alpha)) + ym


class Factorised(nn.Module):
    """Additive field plus a rank-r factorised interaction over (site, residue)."""

    def __init__(self, n_sites: int, n_res: int, rank: int) -> None:
        super().__init__()
        self.h = nn.Parameter(torch.zeros(n_sites, n_res))
        self.u = nn.Parameter(torch.randn(n_sites, n_res, rank) * 0.1)
        self.b = nn.Parameter(torch.zeros(()))

    def forward(self, S: torch.Tensor) -> torch.Tensor:
        n, L = S.shape
        ar = torch.arange(L, device=S.device)
        out = self.h[ar, S].sum(dim=1) + self.b
        U = self.u[ar, S]                                  # (n, L, r)
        tot = U.sum(dim=1)
        # sum over i<j of <U_i, U_j> = (|sum|^2 - sum|U_i|^2) / 2
        return out + 0.5 * ((tot * tot).sum(-1) - (U * U).sum(-1).sum(-1))


def fit_factorised(S: np.ndarray, y: np.ndarray, n_sites: int, rank: int, seed: int) -> Factorised:
    torch.manual_seed(seed)
    m = Factorised(n_sites, N_RES, rank).to(DEV)
    St = torch.tensor(S, device=DEV)
    yt = torch.tensor((y - y.mean()) / (y.std() or 1.0), dtype=torch.float32, device=DEV)
    opt = torch.optim.Adam(m.parameters(), lr=0.05, weight_decay=1e-4)
    for _ in range(EPOCHS):
        opt.zero_grad()
        nn.functional.mse_loss(m(St), yt).backward()
        opt.step()
    return m.eval()


def _cell(args) -> list[dict]:
    """One (n_sites, seed) landscape, both budgets. Self-contained so it can be pooled."""
    n_sites, seed = args
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    torch.set_num_threads(1)
    rows = []
    if True:
        if True:
            pl = PottsLandscape.random(n_sites=n_sites, n_residues=N_RES,
                                       coupling_strength=1.0, seed=seed)
            alpha = list(pl.alphabet)
            rng = np.random.default_rng(seed)
            test = ["".join(rng.choice(alpha, size=n_sites)) for _ in range(N_TEST)]
            yte = pl.fitness_many(test)
            Ste = encode(test, alpha)
            for budget in BUDGETS:
                why = skip_reason(n_sites, budget)
                if why:
                    print(f"  sites={n_sites:3d} budget={budget} SKIPPED ({why})", flush=True)
                    continue
                tr = ["".join(rng.choice(alpha, size=n_sites)) for _ in range(budget)]
                ytr = pl.fitness_many(tr)
                Str = encode(tr, alpha)
                npar = {
                    "additive": n_sites * N_RES,
                    "pairwise": n_sites * N_RES + (n_sites * (n_sites - 1) // 2) * N_RES ** 2,
                    f"factorised-r{RANK}": n_sites * N_RES * (RANK + 1),
                }
                res = {}
                for kind in ("additive", "pairwise"):
                    pw = kind == "pairwise"
                    pred = ridge_predict(onehot(Str, N_RES, pw), ytr,
                                         onehot(Ste, N_RES, pw))
                    res[kind] = float(spearmanr(pred, yte).statistic)
                m = fit_factorised(Str, ytr, n_sites, RANK, seed)
                with torch.no_grad():
                    pf = m(torch.tensor(Ste, device=DEV)).cpu().numpy()
                res[f"factorised-r{RANK}"] = float(spearmanr(pf, yte).statistic)
                for k, v in res.items():
                    rows.append({"n_sites": n_sites, "budget": budget, "model": k,
                                 "seed": seed, "rho": v, "n_params": npar[k]})
            print(f"  sites={n_sites:3d} seed={seed} " + "  ".join(
                f"{k}={v:+.3f}" for k, v in res.items()), flush=True)
    return rows


MAX_CELL_GB = 8.0      # per-worker feature-matrix budget; see skip_reason()


def skip_reason(n_sites: int, budget: int) -> str | None:
    """Refuse cells whose feature matrix cannot be held, rather than thrashing on them.

    The dual ridge needs the full n x d training matrix. At 32 sites d = 199,040, so
    32,000 measurements is 25 GB in float32 PER WORKER -- three workers exceeded the
    pod's 94 GB and the run stalled without finishing a cell or reporting anything.
    Cells over the limit are recorded as skipped so the gap in the table is visible
    rather than looking like a result that was never run.
    """
    d = n_sites * N_RES + (n_sites * (n_sites - 1) // 2) * N_RES ** 2
    gb = (budget + N_TEST) * d * 4 / 1e9
    return f"{gb:.0f} GB feature matrix" if gb > MAX_CELL_GB else None


def main() -> None:
    tasks = [(n, s) for n in SITES for s in SEEDS]
    nw = workers(cap=len(tasks))
    print(f"  {len(tasks)} landscapes on {nw} workers")
    with Pool(nw) as pool:
        rows = [r for chunk in pool.map(_cell, tasks) for r in chunk]
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    def m_(n, b, k):
        v = [r["rho"] for r in rows if r["n_sites"] == n
             and r["budget"] == b and r["model"] == k]
        return float(np.mean(v)) if v else float("nan")
    kinds = ("additive", "pairwise", f"factorised-r{RANK}")
    L = ["# Can a fitted surrogate reach the accuracy planning needs, as the region grows?", "",
         f"Potts landscapes, {N_RES} residues per site. Trained on `budget` random "
         f"measurements, scored by Spearman against exact fitness on {N_TEST} held-out "
         f"random sequences. Mean of {len(list(SEEDS))} seeds. "
         f"**The bar is ρ ≥ {TARGET}**, from `results/dimension_sweep.md`.", "",
         "| sites | budget | " + " | ".join(kinds) + " | params (add / pair / fact) |",
         "|---:|---:|" + "---:|" * (len(kinds) + 1)]
    for n in SITES:
        for b in BUDGETS:
            cells = []
            for k in kinds:
                v = m_(n, b, k)
                cells.append("—" if np.isnan(v)
                             else (f"**{v:+.3f}**" if v >= TARGET else f"{v:+.3f}"))
            pa = {k: next(r["n_params"] for r in rows if r["n_sites"] == n
                          and r["model"] == k) for k in kinds}
            L.append(f"| {n} | {b} | " + " | ".join(cells)
                     + f" | {pa['additive']:,} / {pa['pairwise']:,} / {pa[kinds[2]]:,} |")
    L += ["", "**Bold** clears the bar planning needs.", ""]
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
