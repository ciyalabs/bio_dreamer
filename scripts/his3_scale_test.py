"""Does the learned representation earn its place at realistic protein scale?

Every landscape used so far varies three or four positions, where one-hot pairwise is
fittable (2,480 parameters) and wins. HIS3 (`HIS7_YEAST_Pokusaeva_2019`) varies **171
positions** across 496,137 measured variants at mutation orders 1 to 28 -- the scale a
real design target has, and the scale at which the one-hot model stops being an option:

    additive        171 x 20                     =       3,420 parameters
    pairwise        + C(171,2) x 400             =   5,817,420 parameters
    factorised-r32  171 x 20 x 33                =     112,860 parameters

Pairwise is not merely expensive here, it is 5.8M parameters against at most a few tens
of thousands of measurements. So this is the first test in the sequence where the
factorised model's parameter efficiency is the POINT rather than a handicap, and where
`results/real_landscape_factorisation.md`'s finding -- that its tying assumption costs
nothing on a real protein -- can actually pay.

Scored on precision@100, which `results/precision_translation.md` puts at ~0.35 for
planning to beat measuring, and which this project has found three times to rank models
correctly where Spearman does not.

Writes `results/his3_scale.json` and `.md`.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data/raw/proteingym/extracted/DMS_ProteinGym_substitutions/HIS7_YEAST_Pokusaeva_2019.csv"
OUT_JSON = ROOT / "results" / "his3_scale.json"
OUT_MD = ROOT / "results" / "his3_scale.md"
DEV = os.environ.get("BD_DEVICE", "cpu")

AA = "ACDEFGHIKLMNPQRSTVWY"
MUT = re.compile(r"^([A-Z])(\d+)([A-Z])$")
BUDGETS = tuple(int(x) for x in os.environ.get("BD_BUDGETS", "2000,8000,32000").split(","))
RANKS = (8, 32)
SEEDS = range(3)
N_TEST = 20000
EPOCHS = int(os.environ.get("BD_EPOCHS", "1500"))
TOPK = 100


def load() -> tuple[np.ndarray, np.ndarray, int, int]:
    """Variants as (n, L) residue indices over the mutated positions only."""
    df = pd.read_csv(CSV)
    parsed, scores = [], []
    for m, s in zip(df["mutant"], df["DMS_score"]):
        toks = [MUT.match(t.strip()) for t in str(m).split(":")]
        if any(t is None for t in toks):
            continue
        parsed.append([(int(t.group(2)), t.group(1), t.group(3)) for t in toks])
        scores.append(float(s))
    positions = sorted({p for row in parsed for p, _, _ in row})
    pidx = {p: i for i, p in enumerate(positions)}
    wt = {}
    for row in parsed:
        for p, w, _ in row:
            wt.setdefault(p, w)
    aai = {a: i for i, a in enumerate(AA)}
    S = np.zeros((len(parsed), len(positions)), dtype=np.int8)
    for i, p in enumerate(positions):
        S[:, i] = aai.get(wt[p], 0)
    for r, row in enumerate(parsed):
        for p, _, m in row:
            S[r, pidx[p]] = aai.get(m, 0)
    return S.astype(np.int64), np.asarray(scores), len(positions), len(AA)


def onehot(S: np.ndarray, A: int) -> np.ndarray:
    n, L = S.shape
    oh = np.zeros((n, L * A), dtype=np.float32)
    rows = np.arange(n)
    for s in range(L):
        oh[rows, s * A + S[:, s]] = 1.0
    return oh


def ridge_predict(Xtr, ytr, Xte, lam: float = 1.0) -> np.ndarray:
    ym = float(ytr.mean())
    yc = ytr - ym
    n, d = Xtr.shape
    A = Xtr.astype(np.float64)
    if d <= n:
        return Xte.astype(np.float64) @ np.linalg.solve(A.T @ A + lam * np.eye(d), A.T @ yc) + ym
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


def main() -> None:
    S, y, L, A = load()
    print(f"  HIS3: {len(y):,} variants, {L} positions, {A} residues")
    npar = {"additive": L * A, "pairwise": L * A + (L * (L - 1) // 2) * A * A,
            **{f"factorised-r{r}": L * A * (r + 1) for r in RANKS}}
    print("  parameters: " + ", ".join(f"{k} {v:,}" for k, v in npar.items()))
    rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        perm = rng.permutation(len(y))
        te, pool = perm[:N_TEST], perm[N_TEST:]
        for budget in BUDGETS:
            tr = pool[:budget]
            res = {"additive": score(ridge_predict(onehot(S[tr], A), y[tr], onehot(S[te], A)), y[te])}
            for rank in RANKS:
                m = fit_factorised(S[tr], y[tr], L, A, rank, seed)
                with torch.no_grad():
                    p = m(torch.tensor(S[te], device=DEV)).cpu().numpy()
                res[f"factorised-r{rank}"] = score(p, y[te])
            for k, v in res.items():
                rows.append({"seed": seed, "budget": budget, "model": k,
                             "n_params": npar[k], **v})
            print(f"  seed={seed} N={budget:6d} " + "  ".join(
                f"{k}=p@{TOPK} {v['precision_at_k']:.3f}/rho {v['rho']:+.3f}"
                for k, v in res.items()), flush=True)
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    kinds = ["additive"] + [f"factorised-r{r}" for r in RANKS]
    L_ = ["# Does a learned representation pay at realistic protein scale?", "",
          f"HIS3 (`HIS7_YEAST_Pokusaeva_2019`): {len(y):,} measured variants over **{L} "
          f"positions**, mutation orders 1-28. Held-out test of {N_TEST:,}. Mean of "
          f"{len(list(SEEDS))} seeds. **The bar is precision@{TOPK} ≈ 0.35** "
          "(`results/precision_translation.md`).", "",
          "One-hot PAIRWISE is absent because it is not an option here: "
          f"{npar['pairwise']:,} parameters against at most {max(BUDGETS):,} measurements. "
          "That is the whole point of the test.", "",
          "| N | " + " | ".join(kinds) + " |", "|---:|" + "---:|" * len(kinds)]
    for b in BUDGETS:
        cells = []
        for k in kinds:
            v = [r["precision_at_k"] for r in rows if r["budget"] == b and r["model"] == k]
            cells.append(f"**{np.mean(v):.3f}**" if v and np.mean(v) >= 0.35
                         else (f"{np.mean(v):.3f}" if v else "—"))
        L_.append(f"| {b:,} | " + " | ".join(cells) + " |")
    L_ += ["", "| model | parameters |", "|---|---:|"]
    for k in ["additive", "pairwise"] + [f"factorised-r{r}" for r in RANKS]:
        L_.append(f"| {k} | {npar[k]:,} |")
    L_.append("")
    OUT_MD.write_text("\n".join(L_) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
