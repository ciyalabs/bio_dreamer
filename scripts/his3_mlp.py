"""Is HIS3's top findable by a model that can represent high-order interactions?

`results/his3_scale.md` finds additive and factorised-pairwise models scoring Spearman
~0.8 on HIS3 and precision@100 of ~0.01 -- a correlation that looks excellent and a
complete failure at the only question design asks. The diagnosis is that HIS3's top-100
are variants carrying **5 to 9 simultaneous mutations** across 171 positions, sitting in
a thin tail (1.447-2.327) far above the 99.9th percentile (1.308). Finding them needs
interactions beyond second order, which neither of those model classes can represent at
any data budget.

That is a hypothesis about MODEL CLASS, and it is testable by changing only the model
class. An MLP over the same one-hot input can represent arbitrary-order interactions.
If it finds the top, the ceiling was representational and the proposal's direction -- a
learned latent with a deep head -- is the right one. If it does not, the ceiling is the
data or the landscape, and no architecture rescues it.

Everything else is held fixed: the same splits, the same seeds, the same budgets and the
same metric as `his3_scale_test.py`, so the comparison is like for like.

Runs on the GPU and in one process, because touching CUDA before a fork kills pooled
workers -- see the note in `surrogate_scaling.py`.

Writes `results/his3_mlp.json` and `.md`.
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
from his3_scale_test import AA, MUT, N_TEST, TOPK, load, score  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results" / "his3_mlp.json"
OUT_MD = ROOT / "results" / "his3_mlp.md"
DEV = os.environ.get("BD_DEVICE", "cuda" if torch.cuda.is_available() else "cpu")

BUDGETS = tuple(int(x) for x in os.environ.get("BD_BUDGETS", "2000,8000,32000").split(","))
SEEDS = range(3)
EPOCHS = int(os.environ.get("BD_EPOCHS", "3000"))
HIDDEN = (512, 256)
VAL_FRAC = 0.15


class MLP(nn.Module):
    def __init__(self, d_in: int, hidden=HIDDEN, p: float = 0.1) -> None:
        super().__init__()
        layers, d = [], d_in
        for h in hidden:
            layers += [nn.Linear(d, h), nn.GELU(), nn.Dropout(p)]
            d = h
        layers.append(nn.Linear(d, 1))
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x).squeeze(-1)


def onehot_t(S: np.ndarray, A: int) -> torch.Tensor:
    n, L = S.shape
    oh = torch.zeros(n, L * A)
    idx = torch.tensor(S, dtype=torch.long)
    for s in range(L):
        oh[torch.arange(n), s * A + idx[:, s]] = 1.0
    return oh


def fit(Xtr, ytr, seed: int):
    """Early-stopped on a held-out slice of TRAIN, never on the test set."""
    torch.manual_seed(seed)
    n = len(ytr)
    perm = torch.randperm(n)
    nval = max(64, int(VAL_FRAC * n))
    vi, ti = perm[:nval], perm[nval:]
    m = MLP(Xtr.shape[1]).to(DEV)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
    Xt, yt = Xtr[ti].to(DEV), ytr[ti].to(DEV)
    Xv, yv = Xtr[vi].to(DEV), ytr[vi].to(DEV)
    best, best_state, bad = float("inf"), None, 0
    bs = min(1024, len(yt))
    for ep in range(EPOCHS):
        m.train()
        idx = torch.randperm(len(yt), device=DEV)
        for k in range(0, len(yt), bs):
            b = idx[k:k + bs]
            opt.zero_grad()
            nn.functional.mse_loss(m(Xt[b]), yt[b]).backward()
            opt.step()
        if ep % 10 == 0:
            m.eval()
            with torch.no_grad():
                v = float(nn.functional.mse_loss(m(Xv), yv))
            if v < best - 1e-4:
                best, bad = v, 0
                best_state = {k: t.detach().clone() for k, t in m.state_dict().items()}
            else:
                bad += 1
                if bad >= 15:
                    break
    if best_state:
        m.load_state_dict(best_state)
    return m.eval()


def main() -> None:
    S, y, L, A = load()
    print(f"  HIS3: {len(y):,} variants, {L} positions; MLP on {L*A} one-hot inputs, dev={DEV}")
    rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)          # same split as his3_scale_test
        perm = rng.permutation(len(y))
        te, pool = perm[:N_TEST], perm[N_TEST:]
        Xte = onehot_t(S[te], A)
        for budget in BUDGETS:
            tr = pool[:budget]
            ytr = torch.tensor((y[tr] - y[tr].mean()) / (y[tr].std() or 1.0), dtype=torch.float32)
            m = fit(onehot_t(S[tr], A), ytr, seed)
            with torch.no_grad():
                pred = torch.cat([m(Xte[k:k + 8192].to(DEV)).cpu()
                                  for k in range(0, len(te), 8192)]).numpy()
            s = score(pred, y[te])
            rows.append({"seed": seed, "budget": budget, "model": "mlp",
                         "n_params": sum(p.numel() for p in m.parameters()), **s})
            print(f"  seed={seed} N={budget:6d} mlp p@{TOPK}={s['precision_at_k']:.3f} "
                  f"rho={s['rho']:+.3f}", flush=True)
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    prev = {}
    f = ROOT / "results" / "his3_scale.json"
    if f.exists():
        for r in json.loads(f.read_text()):
            prev.setdefault((r["budget"], r["model"]), []).append(r["precision_at_k"])

    out = [f"# Can a high-order model find HIS3's top?", "",
           f"Same splits, seeds, budgets and metric as `results/his3_scale.md`; the only "
           f"change is the model class. An MLP over the same {L*A} one-hot inputs can "
           "represent interactions of any order, where additive represents none and the "
           "factorised model represents pairwise. Early stopping uses a slice of TRAIN, "
           f"never the test set. Mean of {len(list(SEEDS))} seeds. "
           f"**The bar is precision@{TOPK} ≈ 0.35.**", "",
           f"| N | additive | factorised-r32 | **mlp** |", "|---:|---:|---:|---:|"]
    for b in BUDGETS:
        mv = [r["precision_at_k"] for r in rows if r["budget"] == b]
        cells = []
        for k in ("additive", "factorised-r32"):
            v = prev.get((b, k))
            cells.append(f"{np.mean(v):.3f}" if v else "—")
        cells.append(f"**{np.mean(mv):.3f}**" if mv and np.mean(mv) >= 0.35
                     else (f"{np.mean(mv):.3f}" if mv else "—"))
        out.append(f"| {b:,} | " + " | ".join(cells) + " |")
    out += ["", "HIS3's top-100 carry 5-9 simultaneous mutations across 171 positions and "
            "sit between 1.447 and 2.327 where the 99.9th percentile is 1.308 — a real, "
            "thin tail rather than measurement noise. Whether an arbitrary-order model "
            "reaches it is the question this table answers.", ""]
    OUT_MD.write_text("\n".join(out) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
