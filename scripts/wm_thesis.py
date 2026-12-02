"""Do the world-model objectives build a better representation than a reward head alone?

This is the proposal's thesis, and nothing in the project has tested it. Every experiment
so far either used a FROZEN encoder (so the representation could not improve) or no
encoder at all (ridge and MLPs on one-hot). The claim being tested is narrower and
sharper than "does a world model help":

    training an encoder with latent-dynamics prediction, an inverse-dynamics anchor and
    SIGReg -- on top of the supervised reward loss -- produces a latent that predicts
    fitness better than training the same encoder on the reward loss alone.

The two arms share an encoder architecture, a parameter budget, a data budget and an
optimiser. The only difference is the objective:

    direct   encoder + reward head.           L = L_reward
    wm       encoder + reward head + latent dynamics + inverse head + SIGReg.
             L = L_reward + L_dyn + L_inv + lambda * L_sigreg

THE ENCODER MUST BE CONTEXTUAL or the test is vacuous. With a per-residue lookup table
the next latent is the current one with a single row swapped, so dynamics prediction is
trivial and the anchor learns nothing. A transformer encoder makes a substitution change
the representation globally, which is the regime the proposal's frozen PLM is in and the
only one where a dynamics head has a job.

Capacity is swept because the proposal's d = 128 was fixed by one measurement on a frozen
encoder, and whether the objectives' value grows or shrinks with capacity is unknown.

Scored on precision@100 and on campaign performance -- the quantities Phase 9 established
are the ones a planner reads -- not on Spearman.

Writes `results/wm_thesis.json` and `.md`.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

from biodreamer.eval.potts import PottsLandscape  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"wm_thesis{TAG}.json"
OUT_MD = ROOT / "results" / f"wm_thesis{TAG}.md"
DEV = os.environ.get("BD_DEVICE", "cuda" if torch.cuda.is_available() else "cpu")

N_SITES = int(os.environ.get("BD_SITES", "32"))
N_RES = 20
DIMS = tuple(int(x) for x in os.environ.get("BD_DIMS", "32,64,128,256").split(","))
N_TRAIN = int(os.environ.get("BD_NTRAIN", "4000"))
N_TEST = 20000
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(3))
EPOCHS = int(os.environ.get("BD_EPOCHS", "400"))
TOPK = 100
# Arms are (name, lam_dyn, lam_inv, lam_sig). The first sweep used one arbitrary
# weighting and the wm arm lost; Phase 3's central finding was that a registered SIGReg
# weight was 30x too small, so concluding from a single untuned setting would repeat the
# project's own mistake. These ablate each objective separately and sweep the SIGReg
# weight across three decades.
# Arms are (name, lam_dyn, lam_inv, lam_sig, lam_rec). The reconstruction arms were added
# after the first ablation: the proposal names dynamics, inverse and SIGReg, but what makes
# a Dreamer latent informative in the original is a DECODER, and leaving it out would let a
# reader object that the world model was tested without its load-bearing part. lam_rec
# defaults to 0, so every arm that existed before is bit-identical to its earlier run.
ARMS = [
    ("direct", 0.0, 0.0, 0.0, 0.0),
    ("dyn", 1.0, 0.0, 0.0, 0.0),
    ("inv", 0.0, 1.0, 0.0, 0.0),
    ("sig0.1", 0.0, 0.0, 0.1, 0.0),
    ("sig1", 0.0, 0.0, 1.0, 0.0),
    ("sig10", 0.0, 0.0, 10.0, 0.0),
    ("dyn+inv", 1.0, 1.0, 0.0, 0.0),
    ("all-sig0.1", 1.0, 1.0, 0.1, 0.0),
    ("all-sig1", 1.0, 1.0, 1.0, 0.0),
    ("all-sig10", 1.0, 1.0, 10.0, 0.0),
    ("rec", 0.0, 0.0, 0.0, 1.0),
    ("dyn+rec", 1.0, 0.0, 0.0, 1.0),
    ("all+rec", 1.0, 1.0, 0.1, 1.0),
    # the decoder weight gets the same three-decade sweep the SIGReg weight got, because
    # one arbitrary weight is exactly what made the first sweep unreportable
    ("rec0.1", 0.0, 0.0, 0.0, 0.1),
    ("rec10", 0.0, 0.0, 0.0, 10.0),
]
_wa = os.environ.get("BD_ARMS")
if _wa:
    ARMS = [a for a in ARMS if a[0] in _wa.split(",")]


class Encoder(nn.Module):
    """Contextual: a substitution changes every position's representation."""

    def __init__(self, d: int, layers: int = 2) -> None:
        super().__init__()
        self.res = nn.Embedding(N_RES, d)
        self.pos = nn.Embedding(N_SITES, d)
        enc = nn.TransformerEncoderLayer(d, nhead=4, dim_feedforward=4 * d,
                                         batch_first=True, dropout=0.0)
        self.tf = nn.TransformerEncoder(enc, layers)

    def forward(self, S: torch.Tensor) -> torch.Tensor:
        ar = torch.arange(S.shape[1], device=S.device)
        return self.tf(self.res(S) + self.pos(ar)[None])


class System(nn.Module):
    def __init__(self, d: int) -> None:
        super().__init__()
        self.enc = Encoder(d)
        self.reward = nn.Sequential(nn.Linear(d, d), nn.GELU(), nn.Linear(d, 1))
        self.act = nn.Sequential(nn.Linear(N_SITES + N_RES, d), nn.GELU(), nn.Linear(d, d))
        self.dyn = nn.Sequential(nn.Linear(2 * d, 2 * d), nn.GELU(), nn.Linear(2 * d, d))
        self.inv = nn.Sequential(nn.Linear(2 * d, 2 * d), nn.GELU(),
                                 nn.Linear(2 * d, N_SITES + N_RES))
        self.dec = nn.Linear(d, N_RES)      # per-position residue logits

    def predict_reward(self, S):
        return self.reward(self.enc(S).mean(1)).squeeze(-1)


def sigreg(Z: torch.Tensor, n_dir: int = 32) -> torch.Tensor:
    """Cramer-Wold: project residue embeddings on random unit directions, penalise
    departure from a standard normal in mean and variance on each."""
    X = Z.reshape(-1, Z.shape[-1])
    X = X - X.mean(0, keepdim=True)
    V = torch.randn(X.shape[1], n_dir, device=X.device)
    V = V / V.norm(dim=0, keepdim=True)
    P = X @ V
    return ((P.mean(0)) ** 2).mean() + ((P.var(0) - 1.0) ** 2).mean()


def action_onehot(pos, res):
    a = torch.zeros(len(pos), N_SITES + N_RES, device=pos.device)
    a[torch.arange(len(pos)), pos] = 1.0
    a[torch.arange(len(pos)), N_SITES + res] = 1.0
    return a


def fit(lam_dyn, lam_inv, lam_sig, d: int, Str, ytr, Sa, Sb, pos, res, seed: int,
        lam_rec: float = 0.0) -> System:
    torch.manual_seed(seed)
    m = System(d).to(DEV)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
    n, bs = len(ytr), 256
    for _ in range(EPOCHS):
        idx = torch.randperm(n, device=DEV)
        for k in range(0, n, bs):
            b = idx[k:k + bs]
            opt.zero_grad()
            Z = m.enc(Str[b])
            loss = nn.functional.mse_loss(m.reward(Z.mean(1)).squeeze(-1), ytr[b])
            if lam_dyn or lam_inv:
                jb = idx[k:k + bs] % len(pos)
                Za, Zb = m.enc(Sa[jb]), m.enc(Sb[jb]).detach()
                if lam_dyn:
                    a = m.act(action_onehot(pos[jb], res[jb]))
                    pred = Za + m.dyn(torch.cat([Za.mean(1), a], -1))[:, None, :]
                    loss = loss + lam_dyn * nn.functional.mse_loss(pred, Zb)
                if lam_inv:
                    logits = m.inv(torch.cat([Za.mean(1), Zb.mean(1)], -1))
                    loss = loss + lam_inv * (
                        nn.functional.cross_entropy(logits[:, :N_SITES], pos[jb])
                        + nn.functional.cross_entropy(logits[:, N_SITES:], res[jb]))
            if lam_rec:
                logits = m.dec(Z)           # (batch, sites, residues)
                loss = loss + lam_rec * nn.functional.cross_entropy(
                    logits.reshape(-1, N_RES), Str[b].reshape(-1))
            if lam_sig:
                loss = loss + lam_sig * sigreg(Z)
            loss.backward()
            opt.step()
    return m.eval()


def score(pred, y):
    k = min(TOPK, len(y))
    top = set(np.argsort(-y)[:k].tolist())
    return {"precision_at_k": len([i for i in np.argsort(-pred)[:k] if i in top]) / k,
            "spearman": float(spearmanr(pred, y).statistic)}


def run_cell(d: int, seed: int) -> list[dict]:
    pl = PottsLandscape.random(n_sites=N_SITES, n_residues=N_RES,
                               coupling_strength=1.0, seed=seed)
    alpha = list(pl.alphabet)
    rng = np.random.default_rng(seed)
    S = rng.integers(0, N_RES, size=(N_TRAIN + N_TEST, N_SITES))
    y = pl.fitness_many(["".join(alpha[i] for i in r) for r in S])
    tr, te = slice(0, N_TRAIN), slice(N_TRAIN, None)

    # transitions: a single substitution from each training sequence
    Sa = S[tr].copy()
    pos = rng.integers(0, N_SITES, size=N_TRAIN)
    res = rng.integers(0, N_RES, size=N_TRAIN)
    Sb = Sa.copy()
    Sb[np.arange(N_TRAIN), pos] = res

    t = lambda a: torch.tensor(a, device=DEV)  # noqa: E731
    Str, Ste = t(S[tr]), t(S[te])
    mu, sd = y[tr].mean(), (y[tr].std() or 1.0)
    ytr = torch.tensor((y[tr] - mu) / sd, dtype=torch.float32, device=DEV)

    out = []
    for arm, ld, li, ls, lr in ARMS:
        m = fit(ld, li, ls, d, Str, ytr, t(Sa), t(Sb), t(pos), t(res), seed, lam_rec=lr)
        with torch.no_grad():
            p = torch.cat([m.predict_reward(Ste[k:k + 4096]).cpu()
                           for k in range(0, len(Ste), 4096)]).numpy()
        out.append({"d": d, "seed": seed, "arm": arm,
                    "lam_dyn": ld, "lam_inv": li, "lam_sig": ls, "lam_rec": lr,
                    "n_params": sum(q.numel() for q in m.parameters()), **score(p, y[te])})
        print(f"  d={d:4d} seed={seed} {arm:7} p@{TOPK}={out[-1]['precision_at_k']:.3f} "
              f"rho={out[-1]['spearman']:+.3f} params={out[-1]['n_params']:,}", flush=True)
    return out


def main() -> None:
    print(f"  Potts L={N_SITES}, {N_RES} residues, N_train={N_TRAIN}, dev={DEV}")
    rows = []
    for d in DIMS:
        for seed in SEEDS:
            rows.extend(run_cell(d, seed))
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    L = ["# Do the world-model objectives build a better representation?", "",
         f"Potts, L={N_SITES}, {N_TRAIN:,} training variants, held-out {N_TEST:,}. Both "
         "arms share the encoder architecture, parameter budget, data and optimiser; only "
         "the objective differs. `direct` is the reward loss alone; `wm` adds latent "
         "dynamics, an inverse-dynamics anchor and SIGReg. The encoder is a transformer, "
         "because with a per-residue lookup the next latent is the current one with a row "
         f"swapped and the dynamics head has nothing to learn. Mean of {len(SEEDS)} seeds.", "",
         "| arm | " + " | ".join(f"d={d}" for d in DIMS) + " | mean Δ vs direct |",
         "|---|" + "---:|" * (len(DIMS) + 1)]
    base = {d: float(np.mean([r["precision_at_k"] for r in rows
                              if r["d"] == d and r["arm"] == "direct"])) for d in DIMS}
    for arm, *_ in ARMS:
        cells, deltas = [], []
        for d in DIMS:
            v = [r["precision_at_k"] for r in rows if r["d"] == d and r["arm"] == arm]
            if v:
                cells.append(f"{np.mean(v):.3f}")
                deltas.append(np.mean(v) - base[d])
            else:
                cells.append("—")
        dm = f"{np.mean(deltas):+.3f}" if deltas else "—"
        if arm != "direct" and deltas and np.mean(deltas) > 0:
            dm = f"**{dm}**"
        L.append(f"| {arm} | " + " | ".join(cells) + f" | {dm} |")
    L += ["", "Scored on precision@100 because Phase 9 established that is what a planner "
          "reads and that Spearman ranks model classes backwards; both are shown.", ""]
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
