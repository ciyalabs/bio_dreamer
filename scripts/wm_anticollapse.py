"""E3 -- which anti-collapse mechanism, judged on prediction and rollout rather than rank?

The proposal specifies SIGReg. The project never asked whether it is the right choice:
Phase 3 swept its WEIGHT across three decades and Phase 10 swept it again, but SIGReg was
never run against the alternatives under matched architecture, data, compute and seeds.
Step 7.1 measured an EMA target once, at **+0.0893 on `rank_preserved_vs_input`** -- and
`results/ablations.md` flags that run as "one seed, one assay, recorded in prose rather
than in the ledger". Rank is also the wrong criterion: it is the metric whose ratio form
is unbounded above (CAPSD read 2.5668) and which Step 3.2 had to be re-scoped around.

So: five mechanisms, one architecture, scored on what a user of the model would get.

    none         latent prediction with NO stop-gradient and no regulariser -- the target
                 encoder receives gradient, which is the configuration that collapses
    sg           stop-gradient target (what `wm_thesis` already does)
    sg+sigreg    stop-gradient + SIGReg at 0.1, the one weight Phase 10 found positive
    ema          EMA target encoder at 0.996, the Step 7.1 setting, at 5 seeds
    ema+varcov   EMA + a VICReg-style variance/covariance penalty, never run here

Selection rule, fixed in advance: a mechanism is preferred only if it improves ONE-STEP
LATENT ERROR and ROLLOUT and does not cost precision@100. Effective rank and latent
variance are reported as diagnostics and are explicitly NOT selection criteria -- choosing
on rank is the mistake this experiment exists to avoid repeating.

Writes `results/wm_anticollapse{BD_TAG}.json`.
"""
from __future__ import annotations

import copy
import json
import os
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wm_thesis as W                                     # noqa: E402
from biodreamer.eval.potts import PottsLandscape          # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"wm_anticollapse{TAG}.json"
DEV = W.DEV
L, R = W.N_SITES, W.N_RES
EPOCHS = int(os.environ.get("BD_EPOCHS", "400"))
DIMS = tuple(int(x) for x in os.environ.get("BD_DIMS", "64,128").split(","))
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(5))
N_TRAIN = int(os.environ.get("BD_NTRAIN", "4000"))
N_TEST = int(os.environ.get("BD_NTEST", "20000"))
HORIZONS = (1, 2, 4, 8)
EMA_DECAY = float(os.environ.get("BD_EMA", "0.996"))
TOPK = 100

# (name, dyn_on, detach_target, lam_sig, use_ema, lam_varcov)
ARMS = [
    ("direct", 0, 1, 0.0, 0, 0.0),
    ("none", 1, 0, 0.0, 0, 0.0),
    ("sg", 1, 1, 0.0, 0, 0.0),
    ("sg+sigreg", 1, 1, 0.1, 0, 0.0),
    ("ema", 1, 1, 0.0, 1, 0.0),
    ("ema+varcov", 1, 1, 0.0, 1, 1.0),
]
_wa = os.environ.get("BD_ARMS")
if _wa:
    ARMS = [a for a in ARMS if a[0] in _wa.split(",")]


def varcov(Z: torch.Tensor) -> torch.Tensor:
    """VICReg variance + covariance terms on the residue embeddings."""
    X = Z.reshape(-1, Z.shape[-1])
    X = X - X.mean(0, keepdim=True)
    std = torch.sqrt(X.var(0) + 1e-4)
    v = torch.relu(1.0 - std).mean()
    n, d = X.shape
    C = (X.T @ X) / max(n - 1, 1)
    c = (C.pow(2).sum() - C.pow(2).diagonal().sum()) / d
    return v + c


def effective_rank(Z: torch.Tensor) -> float:
    X = Z.reshape(-1, Z.shape[-1]).float()
    X = X - X.mean(0, keepdim=True)
    s = torch.linalg.svdvals(X)
    p = s / (s.sum() + 1e-12)
    return float(torch.exp(-(p * torch.log(p + 1e-12)).sum()))


def fit_arm(cfg, d, Str, ytr, Sa, Sb, pos, res, seed):
    _, dyn_on, detach_t, lam_sig, use_ema, lam_vc = cfg
    torch.manual_seed(seed)
    m = W.System(d).to(DEV)
    tgt = copy.deepcopy(m.enc).to(DEV) if use_ema else None
    if tgt is not None:
        for q in tgt.parameters():
            q.requires_grad_(False)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
    n, bs = len(ytr), 256
    for _ in range(EPOCHS):
        idx = torch.randperm(n, device=DEV)
        for k in range(0, n, bs):
            b = idx[k:k + bs]
            opt.zero_grad()
            Z = m.enc(Str[b])
            loss = nn.functional.mse_loss(m.reward(Z.mean(1)).squeeze(-1), ytr[b])
            if dyn_on:
                jb = b % len(pos)
                Za = m.enc(Sa[jb])
                if tgt is not None:
                    with torch.no_grad():
                        Zb = tgt(Sb[jb])
                else:
                    Zb = m.enc(Sb[jb])
                    if detach_t:
                        Zb = Zb.detach()
                a = m.act(W.action_onehot(pos[jb], res[jb]))
                pred = Za + m.dyn(torch.cat([Za.mean(1), a], -1))[:, None, :]
                loss = loss + nn.functional.mse_loss(pred, Zb)
            if lam_sig:
                loss = loss + lam_sig * W.sigreg(Z)
            if lam_vc:
                loss = loss + lam_vc * varcov(Z)
            loss.backward()
            opt.step()
            if tgt is not None:
                with torch.no_grad():
                    for pt, ps in zip(tgt.parameters(), m.enc.parameters()):
                        pt.mul_(EMA_DECAY).add_(ps, alpha=1.0 - EMA_DECAY)
    return m.eval()


def rollout(m, S0, wt_like, rng):
    """Compose k transitions from a start sequence and compare with the encoder's latent
    of the sequence actually reached. Normalised by a FIXED reference -- the start latent's
    distance to the true latent -- so the denominator does not grow with k."""
    out = {}
    with torch.no_grad():
        z0 = m.enc(S0)
        for H in HORIZONS:
            cur = S0.clone().cpu().numpy()
            z = z0.clone()
            for _ in range(H):
                p = rng.integers(0, L, size=len(cur))
                r = rng.integers(0, R, size=len(cur))
                a = m.act(W.action_onehot(torch.tensor(p, device=DEV),
                                          torch.tensor(r, device=DEV)))
                z = z + m.dyn(torch.cat([z.mean(1), a], -1))[:, None, :]
                cur[np.arange(len(cur)), p] = r
            ztrue = m.enc(torch.tensor(cur, device=DEV))
            err = float(((z - ztrue) ** 2).mean())
            ref = float(((z0 - ztrue) ** 2).mean())
            out[f"rollout_k{H}"] = err
            out[f"rollout_k{H}_vs_fixed_ref"] = err / (ref or 1.0)
    return out


def run_cell(d: int, seed: int) -> list[dict]:
    pl = PottsLandscape.random(n_sites=L, n_residues=R, coupling_strength=1.0, seed=seed)
    alpha = list(pl.alphabet)
    rng = np.random.default_rng(seed)
    S = rng.integers(0, R, size=(N_TRAIN + N_TEST, L))
    y = pl.fitness_many(["".join(alpha[i] for i in r) for r in S])
    tr, te = slice(0, N_TRAIN), slice(N_TRAIN, None)
    Sa = S[tr].copy()
    pos = rng.integers(0, L, size=N_TRAIN)
    res = rng.integers(0, R, size=N_TRAIN)
    Sb = Sa.copy()
    Sb[np.arange(N_TRAIN), pos] = res

    t = lambda a: torch.tensor(a, device=DEV)                               # noqa: E731
    Str, Ste = t(S[tr]), t(S[te])
    mu, sd = y[tr].mean(), (y[tr].std() or 1.0)
    ytr = torch.tensor((y[tr] - mu) / sd, dtype=torch.float32, device=DEV)

    rows = []
    for cfg in ARMS:
        arm = cfg[0]
        m = fit_arm(cfg, d, Str, ytr, t(Sa), t(Sb), t(pos), t(res), seed)
        with torch.no_grad():
            p = torch.cat([m.predict_reward(Ste[k:k + 4096]).cpu()
                           for k in range(0, len(Ste), 4096)]).numpy()
            Zs = m.enc(Ste[:min(2048, len(Ste))])
            # one-step latent error on HELD-OUT transitions
            h = min(2048, len(Ste))
            ps = rng.integers(0, L, size=h)
            rs = rng.integers(0, R, size=h)
            Sh = S[te][:h].copy()
            Sh2 = Sh.copy()
            Sh2[np.arange(h), ps] = rs
            Za, Zb = m.enc(t(Sh)), m.enc(t(Sh2))
            a = m.act(W.action_onehot(t(ps), t(rs)))
            one = float(((Za + m.dyn(torch.cat([Za.mean(1), a], -1))[:, None, :]
                          - Zb) ** 2).mean())
            one_ref = float(((Za - Zb) ** 2).mean())
            # inverse recovery from the pooled latent pair, as the probe reads it
            lo = m.inv(torch.cat([Za.mean(1), Zb.mean(1)], -1))
            acc_p = float((lo[:, :L].argmax(-1).cpu().numpy() == ps).mean())
            acc_r = float((lo[:, L:].argmax(-1).cpu().numpy() == rs).mean())
            roll = rollout(m, t(S[te][:min(512, len(S[te]))]), None, rng)
        k = min(TOPK, len(y[te]))
        top = set(np.argsort(-y[te])[:k].tolist())
        row = {"d": d, "seed": seed, "arm": arm,
               "precision_at_k": len([i for i in np.argsort(-p)[:k] if i in top]) / k,
               "spearman": float(spearmanr(p, y[te]).statistic),
               "one_step_latent_mse": one,
               "one_step_vs_do_nothing": one / (one_ref or 1.0),
               "inv_acc_pos": acc_p, "inv_acc_res": acc_r,
               "inv_chance_pos": 1.0 / L, "inv_chance_res": 1.0 / R,
               "latent_var": float(Zs.var().item()),
               "effective_rank": effective_rank(Zs),
               "effective_rank_ratio": effective_rank(Zs) / d, **roll}
        rows.append(row)
        print(f"  d={d:4d} seed={seed} {arm:11} p@{TOPK}={row['precision_at_k']:.3f} "
              f"1step={one:.4f} (rel {row['one_step_vs_do_nothing']:.3f}) "
              f"k8={row['rollout_k8_vs_fixed_ref']:.3f} "
              f"effrank={row['effective_rank_ratio']:.3f}", flush=True)
    return rows


def main() -> None:
    print(f"  E3 anti-collapse head-to-head: Potts L={L}, N_train={N_TRAIN}, "
          f"EMA={EMA_DECAY}, dev={DEV}")
    rows = []
    for d in DIMS:
        for seed in SEEDS:
            rows.extend(run_cell(d, seed))
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"wrote {OUT_JSON.relative_to(ROOT)}  ({len(rows)} rows)")


if __name__ == "__main__":
    main()
