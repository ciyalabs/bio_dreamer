"""Is the factorised model's tying assumption kinder on a real protein than on Potts?

`results/surrogate_scaling_r32.md` refuted the factorised interaction model on Potts
landscapes: it clears rho >= 0.8 only at four sites and loses at every larger one, even
where it has FEWER parameters than the pairwise model beating it. The reason is
identifiable. The model writes

    psi(m_i, m_j) = < u_i(a_i) , u_j(a_j) >

which ties the SAME embedding u_i across every partner site j, so one vector per
(site, residue) has to serve all of that site's couplings at once. A Potts landscape
draws each pair's 20x20 coupling matrix INDEPENDENTLY, so nothing in it rewards that
tying -- the restriction is pure cost.

A real protein need not be so unkind. Couplings there come from shared physics: a
buried residue interacts with its neighbours through the same size, charge and
hydrophobicity that govern all of its contacts. If that is so, the tied embedding is a
reasonable prior rather than a handicap, and the ordering should move in the factorised
model's favour relative to what Potts showed.

This runs the same three model classes on the combinatorially complete landscapes with
their real measured fitness, so the comparison against the Potts table is like for like
apart from where the data came from. GB1, TrpB4 and DHFR are used unfiltered, which was
verified to match `load_campaign` exactly for the first two; TEV is excluded because its
registered depth filter lives in the campaign loader and the raw file would reproduce
the read-noise version that misled an earlier probe.

Writes `results/real_landscape_factorisation.json` and `.md`.
"""
from __future__ import annotations

import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _parallel import workers  # noqa: E402

from biodreamer.eval.landscape import Landscape  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw" / "ssmula" / "extracted" / "data"
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"real_landscape_factorisation{TAG}.json"
OUT_MD = ROOT / "results" / f"real_landscape_factorisation{TAG}.md"
DEV = os.environ.get("BD_DEVICE", "cpu")

_ALL = {
    "GB1": "GB1/fitness_landscape/GB1.csv",
    "TrpB4": "TrpB/fitness_landscape/TrpB4.csv",
    # DHFR's nine sites are NUCLEOTIDES, not residues -- DATA_REGISTER.md line 199,
    # "never quote its nucleotide figures as protein figures". 13.5% of its variants
    # carry a stop codon. It is kept here only as a contrast case and its numbers must
    # not be read as a nine-position protein landscape; the TRANSLATED landscape is
    # 8,000 variants, 78% additive, and a registered negative control.
    "DHFR-nucleotide": "DHFR/fitness_landscape/DHFR.csv",
}
_want = os.environ.get("BD_LANDSCAPES")
LANDSCAPES = {k: v for k, v in _ALL.items() if k in _want.split(",")} if _want else _ALL
BUDGETS = tuple(int(x) for x in os.environ.get('BD_BUDGETS', '500,2000,8000').split(','))
RANKS = (8, 32)
SEEDS = range(3)
N_TEST = 20000
EPOCHS = 2000
TOPK = 100


def onehot(S: np.ndarray, A: int, pairwise: bool) -> np.ndarray:
    n, L = S.shape
    rows = np.arange(n)
    oh = np.zeros((n, L * A), dtype=np.float32)
    for s in range(L):
        oh[rows, s * A + S[:, s]] = 1.0
    if not pairwise:
        return oh
    blocks = [oh]
    for i in range(L):
        for j in range(i + 1, L):
            blk = np.zeros((n, A * A), dtype=np.float32)
            blk[rows, S[:, i] * A + S[:, j]] = 1.0
            blocks.append(blk)
    return np.concatenate(blocks, axis=1)


def ridge_predict(Xtr, ytr, Xte, lam: float = 1.0) -> np.ndarray:
    """Solves in whichever space is smaller; see surrogate_scaling.py for why."""
    ym = float(ytr.mean())
    yc = ytr - ym
    n, d = Xtr.shape
    A = Xtr.astype(np.float64)
    if d <= n:
        w = np.linalg.solve(A.T @ A + lam * np.eye(d), A.T @ yc)
        return Xte.astype(np.float64) @ w + ym
    alpha = np.linalg.solve(A @ A.T + lam * np.eye(n), yc)
    return Xte.astype(np.float64) @ (A.T @ alpha) + ym


class Factorised(nn.Module):
    def __init__(self, L: int, A: int, rank: int) -> None:
        super().__init__()
        self.h = nn.Parameter(torch.zeros(L, A))
        self.u = nn.Parameter(torch.randn(L, A, rank) * 0.1)
        self.b = nn.Parameter(torch.zeros(()))

    def forward(self, S: torch.Tensor) -> torch.Tensor:
        ar = torch.arange(S.shape[1], device=S.device)
        U = self.u[ar, S]
        tot = U.sum(dim=1)
        return (self.h[ar, S].sum(dim=1) + self.b
                + 0.5 * ((tot * tot).sum(-1) - (U * U).sum(-1).sum(-1)))


def fit_factorised(S, y, L, A, rank, seed):
    torch.manual_seed(seed)
    m = Factorised(L, A, rank).to(DEV)
    St = torch.tensor(S, device=DEV)
    yt = torch.tensor((y - y.mean()) / (y.std() or 1.0), dtype=torch.float32, device=DEV)
    opt = torch.optim.Adam(m.parameters(), lr=0.05, weight_decay=1e-4)
    for _ in range(EPOCHS):
        opt.zero_grad()
        nn.functional.mse_loss(m(St), yt).backward()
        opt.step()
    return m.eval()


def score(pred, y) -> dict:
    k = min(TOPK, len(y))
    top_true = set(np.argsort(-y)[:k].tolist())
    return {"rho": float(spearmanr(pred, y).statistic),
            "precision_at_k": len([i for i in np.argsort(-pred)[:k] if i in top_true]) / k}


def _cell(args) -> list[dict]:
    name, seed = args
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    torch.set_num_threads(1)
    ls = Landscape.from_csv(DATA / LANDSCAPES[name], name=name)
    alpha = ls.alphabet
    code = {a: i for i, a in enumerate(alpha)}
    S_all = np.array([[code[c] for c in row] for row in ls.variants], dtype=np.int64)
    A, L = len(alpha), ls.n_sites
    y_all = ls.fitness
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(y_all))
    te = perm[:min(N_TEST, len(perm) // 3)]
    pool = perm[len(te):]
    rows = []
    for budget in BUDGETS:
        if budget > len(pool):
            continue
        tr = pool[:budget]
        npar = {"additive": L * A, "pairwise": L * A + (L * (L - 1) // 2) * A * A}
        res = {}
        for kind, pw in (("additive", False), ("pairwise", True)):
            res[kind] = score(ridge_predict(onehot(S_all[tr], A, pw), y_all[tr],
                                            onehot(S_all[te], A, pw)), y_all[te])
        for rank in RANKS:
            m = fit_factorised(S_all[tr], y_all[tr], L, A, rank, seed)
            with torch.no_grad():
                p = m(torch.tensor(S_all[te], device=DEV)).cpu().numpy()
            res[f"factorised-r{rank}"] = score(p, y_all[te])
            npar[f"factorised-r{rank}"] = L * A * (rank + 1)
        for k, v in res.items():
            rows.append({"landscape": name, "seed": seed, "budget": budget, "model": k,
                         "n_sites": L, "alphabet": A, "n_params": npar[k], **v})
        print(f"  {name:6} seed={seed} N={budget:5d} " + "  ".join(
            f"{k}={v['rho']:+.3f}" for k, v in res.items()), flush=True)
    return rows


def main() -> None:
    tasks = [(n, s) for n in LANDSCAPES for s in SEEDS]
    nw = workers(cap=len(tasks))
    print(f"  {len(tasks)} (landscape, seed) cells on {nw} workers")
    with Pool(nw) as pool:
        rows = [r for chunk in pool.map(_cell, tasks) for r in chunk]
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    kinds = ["additive", "pairwise"] + [f"factorised-r{r}" for r in RANKS]
    L = ["# Does the factorised model do better on real landscapes than on Potts?", "",
         "Same three model classes as `results/surrogate_scaling_r32.md`, on the "
         "combinatorially complete landscapes with their real measured fitness. The "
         "factorised model ties one embedding per (site, residue) across all of that "
         "site's couplings; Potts draws every pair's coupling independently and so "
         "rewards that tying not at all, while a real protein's couplings share physics "
         "and might. Spearman on held-out variants, mean of 3 seeds.", "",
         "| landscape | sites | N | " + " | ".join(kinds) + " |",
         "|---|---:|---:|" + "---:|" * len(kinds)]
    for name in LANDSCAPES:
        for b in BUDGETS:
            cells, got = [], False
            for k in kinds:
                v = [r["rho"] for r in rows if r["landscape"] == name
                     and r["budget"] == b and r["model"] == k]
                if v:
                    got = True
                cells.append(f"{np.mean(v):+.3f}" if v else "—")
            if got:
                ns = next(r["n_sites"] for r in rows if r["landscape"] == name)
                L.append(f"| {name} | {ns} | {b} | " + " | ".join(cells) + " |")
    L += ["", "The comparison that matters is the GAP between `pairwise` and the best "
          "`factorised` column, against the same gap on Potts. A real protein narrowing "
          "it supports the shared-physics reading; the gap holding supports the tying "
          "assumption simply being wrong.", ""]
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
