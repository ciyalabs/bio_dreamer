"""E4 -- does rollout fidelity decay with SEQUENCE LENGTH, holding everything else fixed?

RESEARCH_PLAN "What remains" item 11: nine-step rollout holds on a 118-residue protein
(PHOT, reward correlation 0.9747) and collapses on a 735-residue one (CAPSD, 0.9886 ->
0.7240), at every SIGReg weight, and NOT through memorisation -- CAPSD had 89% of its chain
edges in training and collapses, PHOT had 5% and holds. Length is the obvious suspect and
is untested, because two real proteins differ in everything at once.

A synthetic sweep separates length from protein identity: the same generative process, the
same per-site alphabet, the same training budget, the same optimiser and epoch count, with
only L varied. If fidelity degrades monotonically in L here, length is sufficient to
produce the real-protein observation. If it does not, length is not the mechanism and the
CAPSD/PHOT gap is about something else -- and either answer closes an open question.

Two controls matter, because length changes more than one thing at once:

    reads per site   a fixed training budget over more sites means fewer observations per
                     site, so the arm `fixed-per-site` scales N_train with L to separate
                     "longer" from "less data per position"
    fixed reference  error is normalised by the start latent's distance to the true latent,
                     never by a baseline that moves with the horizon -- the defect that
                     broke both Phase 3 metrics (item 12)

Writes `results/wm_length{BD_TAG}.json`.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from scipy.stats import pearsonr, spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wm_thesis as W                                     # noqa: E402
from biodreamer.eval.potts import PottsLandscape          # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"wm_length{TAG}.json"
DEV = W.DEV
R = W.N_RES
LENGTHS = tuple(int(x) for x in os.environ.get("BD_LENGTHS", "32,64,128,256").split(","))
D = int(os.environ.get("BD_D", "128"))
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(3))
N_TRAIN = int(os.environ.get("BD_NTRAIN", "4000"))
N_TEST = int(os.environ.get("BD_NTEST", "8000"))
HORIZONS = (1, 2, 4, 8, 9)
# reads-per-site at the reference length, used by the fixed-per-site arm
REF_L = 32
SCALE_ARMS = os.environ.get("BD_SCALE_ARMS", "fixed-budget,fixed-per-site").split(",")


def build(L: int, seed: int, n_train: int):
    pl = PottsLandscape.random(n_sites=L, n_residues=R, coupling_strength=1.0, seed=seed)
    alpha = list(pl.alphabet)
    rng = np.random.default_rng(seed)
    S = rng.integers(0, R, size=(n_train + N_TEST, L))
    y = pl.fitness_many(["".join(alpha[i] for i in r) for r in S])
    return pl, S, y, rng


def fit(L: int, d: int, seed: int, Str, ytr, Sa, Sb, pos, res):
    W.N_SITES = L                      # Encoder and action_onehot read this
    torch.manual_seed(seed)
    m = W.System(d).to(DEV)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
    n, bs = len(ytr), 256
    for _ in range(W.EPOCHS):
        idx = torch.randperm(n, device=DEV)
        for k in range(0, n, bs):
            b = idx[k:k + bs]
            opt.zero_grad()
            Z = m.enc(Str[b])
            loss = nn.functional.mse_loss(m.reward(Z.mean(1)).squeeze(-1), ytr[b])
            jb = b % len(pos)
            Za, Zb = m.enc(Sa[jb]), m.enc(Sb[jb]).detach()
            a = m.act(W.action_onehot(pos[jb], res[jb]))
            pred = Za + m.dyn(torch.cat([Za.mean(1), a], -1))[:, None, :]
            loss = loss + nn.functional.mse_loss(pred, Zb)
            loss.backward()
            opt.step()
    return m.eval()


@torch.no_grad()
def rollout(m, L, S0, y0_pred, rng, pl, alpha):
    """Walk k random substitutions in latent space and compare with the encoder's own
    latent of the sequence reached, plus the reward the rollout predicts against the
    reward the encoder assigns -- the quantity the CAPSD/PHOT observation is about."""
    out = {}
    z0 = m.enc(S0)
    cur0 = S0.cpu().numpy()
    for H in HORIZONS:
        cur = cur0.copy()
        z = z0.clone()
        for _ in range(H):
            p = rng.integers(0, L, size=len(cur))
            r = rng.integers(0, R, size=len(cur))
            a = m.act(W.action_onehot(torch.tensor(p, device=DEV),
                                      torch.tensor(r, device=DEV)))
            z = z + m.dyn(torch.cat([z.mean(1), a], -1))[:, None, :]
            cur[np.arange(len(cur)), p] = r
        St = torch.tensor(cur, device=DEV)
        ztrue = m.enc(St)
        err = float(((z - ztrue) ** 2).mean())
        ref = float(((z0 - ztrue) ** 2).mean())
        r_roll = m.reward(z.mean(1)).squeeze(-1).cpu().numpy()
        r_true = m.reward(ztrue.mean(1)).squeeze(-1).cpu().numpy()
        y_true = pl.fitness_many(["".join(alpha[i] for i in row) for row in cur])
        out[f"k{H}"] = {
            "latent_mse": err,
            "latent_mse_vs_fixed_ref": err / (ref or 1.0),
            "reward_corr_rollout_vs_encoder": float(pearsonr(r_roll, r_true).statistic),
            "reward_corr_rollout_vs_true": float(pearsonr(r_roll, y_true).statistic),
            "reward_corr_encoder_vs_true": float(pearsonr(r_true, y_true).statistic),
        }
    return out


def run_cell(L: int, seed: int, scale: str) -> list[dict]:
    n_train = N_TRAIN if scale == "fixed-budget" else int(round(N_TRAIN * L / REF_L))
    pl, S, y, rng = build(L, seed, n_train)
    alpha = list(pl.alphabet)
    tr, te = slice(0, n_train), slice(n_train, None)
    Sa = S[tr].copy()
    pos = rng.integers(0, L, size=n_train)
    res = rng.integers(0, R, size=n_train)
    Sb = Sa.copy()
    Sb[np.arange(n_train), pos] = res

    t = lambda a: torch.tensor(a, device=DEV)                               # noqa: E731
    Str, Ste = t(S[tr]), t(S[te])
    mu, sd = y[tr].mean(), (y[tr].std() or 1.0)
    ytr = torch.tensor((y[tr] - mu) / sd, dtype=torch.float32, device=DEV)

    t0 = time.time()
    m = fit(L, D, seed, Str, ytr, t(Sa), t(Sb), t(pos), t(res))
    with torch.no_grad():
        p = torch.cat([m.predict_reward(Ste[k:k + 2048]).cpu()
                       for k in range(0, len(Ste), 2048)]).numpy()
    roll = rollout(m, L, Ste[:512], None, rng, pl, alpha)
    k = min(100, len(y[te]))
    top = set(np.argsort(-y[te])[:k].tolist())
    base = {"L": L, "seed": seed, "scale": scale, "d": D, "n_train": n_train,
            "reads_per_site": n_train / L, "fit_s": round(time.time() - t0, 1),
            "precision_at_k": len([i for i in np.argsort(-p)[:k] if i in top]) / k,
            "spearman": float(spearmanr(p, y[te]).statistic)}
    rows = [{**base, "horizon": int(h[1:]), **v} for h, v in roll.items()]
    r9 = roll.get("k9", roll[f"k{HORIZONS[-1]}"])
    print(f"  L={L:4d} seed={seed} {scale:15} reads/site={base['reads_per_site']:6.1f} "
          f"p@100={base['precision_at_k']:.3f} "
          f"k1_corr={roll['k1']['reward_corr_rollout_vs_encoder']:.4f} "
          f"k9_corr={r9['reward_corr_rollout_vs_encoder']:.4f} "
          f"k9_rel={r9['latent_mse_vs_fixed_ref']:.3f} ({base['fit_s']}s)", flush=True)
    return rows


def main() -> None:
    print(f"  E4 length sweep: Potts, lengths={LENGTHS}, d={D}, epochs={W.EPOCHS}, "
          f"dev={DEV}")
    rows = []
    for scale in SCALE_ARMS:
        for L in LENGTHS:
            for seed in SEEDS:
                rows.extend(run_cell(L, seed, scale))
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"wrote {OUT_JSON.relative_to(ROOT)}  ({len(rows)} rows)")


if __name__ == "__main__":
    main()
