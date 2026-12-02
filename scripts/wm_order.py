"""E1 -- does a mutation-conditioned latent model generalise to UNSEEN mutation orders?

`results/claim.md` row 11 names this as the one experiment that would change the project's
answer: "a surrogate that beats ridge+count by more than +0.019 on held-out order >= 3".
It has never been run. Phase 3's rollout re-read (`results/rollout_B.md`) measures error
over k applications of the transition on the SAME assay's variants, which is rollout error,
not order generalisation: nothing in the project has trained on low-order variants and
tested on high-order ones.

The design is wild-type centred, unlike `wm_thesis.py`, whose training set is uniform random
sequences (expected order ~ L). Training sees orders 1 and 2 only. Test is stratified by
order 3, 4, 5-6 and 7+, so a model cannot be credited for interpolating.

    TRAIN   all 608 singles + a sample of doubles, from one wild type
    TEST    held-out variants at order >= 3, stratified

Two readings are measured, because the plan's stage 2 asks both:

    reward     can the arm RANK high-order variants it has never seen?
               precision@100 and Spearman per order stratum.
    transition does composing the latent transition k times track the encoder's own
               latent of the true k-order mutant? Reported against a FIXED reference
               (the wild-type latent), never a baseline that moves with k -- the defect
               that broke both Phase 3 metrics (RESEARCH_PLAN "What remains" item 12).

Baselines are the ones the +0.019 was measured against: additive one-hot ridge, the same
ridge plus a mutation-count feature, and an order-2 kernel (correctly specified on Potts,
so it is a ceiling, not a competitor).

Writes `results/wm_order{BD_TAG}.json` and `.md`.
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
from sklearn.linear_model import RidgeCV

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wm_thesis as W                                     # noqa: E402
from biodreamer.eval.potts import PottsLandscape          # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"wm_order{TAG}.json"
OUT_MD = ROOT / "results" / f"wm_order{TAG}.md"
DEV = W.DEV
# Potts is the CONTROL, not the primary. Step 11.2 established that an order-2 kernel is a
# CORRECTLY SPECIFIED model of a Potts landscape, so a synthetic benchmark cannot measure
# what happens when the model class is wrong -- and measuring order generalisation only
# there would repeat the project's own documented mistake. HIS3 is the primary: real
# epistasis, and only 168 singles + 1,475 doubles exist to train on, which is exactly the
# regime the question is about (train on what is cheap to measure, predict what you want
# to design).
LANDSCAPE = os.environ.get("BD_LANDSCAPE", "potts")
L, R = W.N_SITES, W.N_RES
EPOCHS = int(os.environ.get("BD_EPOCHS", "400"))
# HIS3 has only 1,643 variants at order <= 2, so a fixed EPOCH count gives its arms ~2,800
# optimiser steps against Potts's ~6,400 -- and the baselines it is judged against are
# closed-form ridge, which is not under-trained at all. Step 10.4 held STEPS constant for
# exactly this reason. BD_STEPS overrides the epoch count to hit a step target, so a
# negative cannot be bought with less training than the comparison deserves.
STEP_TARGET = int(os.environ.get("BD_STEPS", "0"))
DIMS = tuple(int(x) for x in os.environ.get("BD_DIMS", "64,128").split(","))
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(5))
N_DOUBLE_TRAIN = int(os.environ.get("BD_NDOUBLE", "3392"))   # + 608 singles = 4,000 reads
N_TEST_PER_ORDER = int(os.environ.get("BD_NTEST", "5000"))
STRATA = [(3, 3), (4, 4), (5, 6), (7, 8), (9, 28)]
TOPK = 100

# (name, lam_dyn, lam_inv, lam_sig, per_position)
ARMS = [
    ("direct", 0.0, 0.0, 0.0, 0),
    ("dyn", 1.0, 0.0, 0.0, 0),
    ("dyn-pp", 1.0, 0.0, 0.0, 1),
    ("inv-pp", 0.0, 1.0, 0.0, 1),
    ("sig0.1", 0.0, 0.0, 0.1, 0),
    ("all-pp", 1.0, 1.0, 0.1, 1),
]
_wa = os.environ.get("BD_ARMS")
if _wa:
    ARMS = [a for a in ARMS if a[0] in _wa.split(",")]


class System(W.System):
    """Adds a per-position dynamics head. Arms with per_position=0 build no extra module,
    so `manual_seed(seed); System(d)` consumes an RNG stream identical to W.System(d) and
    must reproduce `wm_thesis`-style arms exactly."""

    def __init__(self, d: int, per_position: bool = False) -> None:
        super().__init__(d)
        if per_position:
            self.dyn_pp = nn.Sequential(nn.Linear(2 * d, 2 * d), nn.GELU(),
                                        nn.Linear(2 * d, d))

    def step(self, Za: torch.Tensor, a: torch.Tensor) -> torch.Tensor:
        """One latent transition. Per-position when the head exists, else the proposal's
        single delta broadcast to every site."""
        if hasattr(self, "dyn_pp"):
            A = a[:, None, :].expand(-1, Za.shape[1], -1)
            return Za + self.dyn_pp(torch.cat([Za, A], -1))
        return Za + self.dyn(torch.cat([Za.mean(1), a], -1))[:, None, :]

    def inverse_pp(self, Za, Zb):
        h = torch.cat([Za, Zb], -1)
        return self.inv(h.mean(1))


def mutate(wt: np.ndarray, rng, order: int, n: int) -> np.ndarray:
    """n variants at exactly `order` substitutions from wt."""
    out = np.repeat(wt[None], n, axis=0)
    for i in range(n):
        p = rng.choice(L, size=order, replace=False)
        for q in p:
            r = rng.integers(0, R - 1)
            out[i, q] = r + (r >= wt[q])          # never the wild-type residue
    return out


def build_his3(seed: int):
    """Real protein. Train on every variant at order <= 2 that exists (1,643 of them);
    test on held-out order >= 3, stratified. The wild type is the modal residue per
    position, which is what the loader fills unmutated positions with."""
    import his3_scale_test as H
    from collections import Counter
    S, y, Lh, Rh = H.load()
    global L, R
    L, R = Lh, Rh
    W.N_SITES, W.N_RES = Lh, Rh
    wt = np.array([Counter(S[:, i]).most_common(1)[0][0] for i in range(Lh)])
    order = (S != wt[None]).sum(1)
    rng = np.random.default_rng(1000 + seed)

    tr_mask = order <= 2
    Xtr, ytr = S[tr_mask], y[tr_mask]
    test = {}
    for lo, hi in STRATA:
        m = (order >= lo) & (order <= hi)
        idx = np.flatnonzero(m)
        if len(idx) == 0:
            continue
        rng.shuffle(idx)
        idx = idx[:N_TEST_PER_ORDER]
        test[f"{lo}" if lo == hi else f"{lo}-{hi}"] = (S[idx], y[idx])
    return None, wt, Xtr, ytr, test, None, rng


def build(seed: int):
    if LANDSCAPE == "his3":
        return build_his3(seed)
    pl = PottsLandscape.random(n_sites=L, n_residues=R, coupling_strength=1.0, seed=seed)
    alpha = list(pl.alphabet)
    fit = lambda A: pl.fitness_many(["".join(alpha[i] for i in r) for r in A])  # noqa: E731
    rng = np.random.default_rng(1000 + seed)
    wt = rng.integers(0, R, size=L)

    # every single: L sites x (R-1) alternatives
    rows = []
    for p in range(L):
        for r in range(R):
            if r == wt[p]:
                continue
            s = wt.copy()
            s[p] = r
            rows.append(s)
    singles = np.array(rows)
    doubles = mutate(wt, rng, 2, N_DOUBLE_TRAIN)
    Xtr = np.concatenate([singles, doubles])
    ytr = fit(Xtr)

    test = {}
    for lo, hi in STRATA:
        A = np.concatenate([mutate(wt, rng, o, N_TEST_PER_ORDER // (hi - lo + 1))
                            for o in range(lo, hi + 1)])
        test[f"{lo}" if lo == hi else f"{lo}-{hi}"] = (A, fit(A))
    return pl, wt, Xtr, ytr, test, fit, rng


def onehot(A: np.ndarray) -> np.ndarray:
    X = np.zeros((len(A), L * R), dtype=np.float32)
    X[np.arange(len(A))[:, None], np.arange(L)[None] * R + A] = 1.0
    return X


def score(pred, y):
    k = min(TOPK, len(y))
    top = set(np.argsort(-y)[:k].tolist())
    return {"precision_at_k": len([i for i in np.argsort(-pred)[:k] if i in top]) / k,
            "spearman": float(spearmanr(pred, y).statistic)}


def baselines(Xtr, ytr, test, wt):
    """additive ridge, additive ridge + mutation count, and an order-2 kernel ceiling."""
    out = {}
    Ztr = onehot(Xtr)
    ctr = (Xtr != wt[None]).sum(1, keepdims=True).astype(np.float32)
    alphas = [0.1, 1.0, 10.0, 100.0]
    fits = {"additive": RidgeCV(alphas=alphas).fit(Ztr, ytr),
            "additive+count": RidgeCV(alphas=alphas).fit(
                np.concatenate([Ztr, ctr], 1), ytr)}
    # order-2 kernel in the dual: Gram entries are m and m + m(m-1)/2 in matching
    # positions, so pairwise needs no design matrix (171 positions would be 5,817,420
    # columns). Correctly specified on Potts, which is why it is a ceiling there and a
    # genuine competitor on HIS3.
    K = np.empty((len(Xtr), len(Xtr)))
    for c in range(0, len(Xtr), 512):
        M = (Xtr[c:c + 512, None, :] == Xtr[None, :, :]).sum(-1).astype(np.float64)
        K[c:c + 512] = M + M * (M - 1) / 2.0
    lam = 1e-3 * len(ytr)
    a2 = np.linalg.solve(K + lam * np.eye(len(K)), ytr - ytr.mean())
    for name, (A, y) in test.items():
        Z = onehot(A)
        c = (A != wt[None]).sum(1, keepdims=True).astype(np.float32)
        out.setdefault("additive", {})[name] = score(fits["additive"].predict(Z), y)
        out.setdefault("additive+count", {})[name] = score(
            fits["additive+count"].predict(np.concatenate([Z, c], 1)), y)
        # chunked: the full (n_test, n_train, L) comparison is ~0.6 GB per stratum at
        # Potts sizes, and ten shards share one box
        pk = np.empty(len(A))
        for c in range(0, len(A), 512):
            Mt = (A[c:c + 512, None, :] == Xtr[None, :, :]).sum(-1).astype(np.float64)
            pk[c:c + 512] = (Mt + Mt * (Mt - 1) / 2.0) @ a2
        out.setdefault("kernel-order2", {})[name] = score(pk + ytr.mean(), y)
    return out


def fit_arm(ld, li, ls, pp, d, Xtr, ytr, Sa, Sb, pos, res, seed):
    torch.manual_seed(seed)
    m = System(d, per_position=bool(pp)).to(DEV)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
    t = lambda a: torch.tensor(a, device=DEV)                               # noqa: E731
    X, Y = t(Xtr), torch.tensor(ytr, dtype=torch.float32, device=DEV)
    Y = (Y - Y.mean()) / (Y.std() or 1.0)
    SA, SB, P, Rs = t(Sa), t(Sb), t(pos), t(res)
    n, bs = len(ytr), 256
    per_epoch = max(1, (n + bs - 1) // bs)
    epochs = max(1, -(-STEP_TARGET // per_epoch)) if STEP_TARGET else EPOCHS
    for _ in range(epochs):
        idx = torch.randperm(n, device=DEV)
        for k in range(0, n, bs):
            b = idx[k:k + bs]
            opt.zero_grad()
            Z = m.enc(X[b])
            loss = nn.functional.mse_loss(m.reward(Z.mean(1)).squeeze(-1), Y[b])
            if ld or li:
                jb = b % len(pos)
                Za, Zb = m.enc(SA[jb]), m.enc(SB[jb]).detach()
                if ld:
                    a = m.act(W.action_onehot(P[jb], Rs[jb]))
                    loss = loss + ld * nn.functional.mse_loss(m.step(Za, a), Zb)
                if li:
                    lo = m.inverse_pp(Za, Zb)
                    loss = loss + li * (
                        nn.functional.cross_entropy(lo[:, :L], P[jb])
                        + nn.functional.cross_entropy(lo[:, L:], Rs[jb]))
            if ls:
                loss = loss + ls * W.sigreg(Z)
            loss.backward()
            opt.step()
    return m.eval()


def rollout_error(m, wt, test, rng):
    """Does composing the transition k times track the encoder's latent of the true
    k-order mutant? Error is normalised by a FIXED reference -- the distance from the
    wild-type latent to the true mutant latent -- so the denominator does not move with k."""
    out = {}
    with torch.no_grad():
        zwt = m.enc(torch.tensor(wt[None], device=DEV))
        for name, (A, _) in test.items():
            A = A[:256]
            errs, refs = [], []
            for row in A:
                diff = np.flatnonzero(row != wt)
                z = zwt.clone()
                for p in diff:                      # apply one transition per substitution
                    a = m.act(W.action_onehot(
                        torch.tensor([p], device=DEV),
                        torch.tensor([row[p]], device=DEV)))
                    z = m.step(z, a)
                ztrue = m.enc(torch.tensor(row[None], device=DEV))
                errs.append(float(((z - ztrue) ** 2).mean()))
                refs.append(float(((zwt - ztrue) ** 2).mean()))
            out[name] = {"latent_mse": float(np.mean(errs)),
                         "latent_mse_vs_fixed_ref": float(np.mean(errs) / (np.mean(refs) or 1.0))}
    return out


def run_cell(d: int, seed: int) -> list[dict]:
    pl, wt, Xtr, ytr, test, fit, rng = build(seed)
    # transitions for the auxiliary heads: one substitution from each training variant
    Sa = Xtr.copy()
    pos = rng.integers(0, L, size=len(Xtr))
    res = rng.integers(0, R, size=len(Xtr))
    Sb = Sa.copy()
    Sb[np.arange(len(Xtr)), pos] = res

    rows = []
    bl = baselines(Xtr, ytr, test, wt) if d == DIMS[0] else {}
    for name, per in bl.items():
        for stratum, sc in per.items():
            rows.append({"d": None, "seed": seed, "arm": name, "order": stratum, **sc})
            print(f"  seed={seed} {name:15} order={stratum:4} "
                  f"p@{TOPK}={sc['precision_at_k']:.3f} rho={sc['spearman']:+.3f}", flush=True)

    for arm, ld, li, ls, pp in ARMS:
        m = fit_arm(ld, li, ls, pp, d, Xtr, ytr, Sa, Sb, pos, res, seed)
        roll = rollout_error(m, wt, test, rng) if ld else {}
        for stratum, (A, y) in test.items():
            with torch.no_grad():
                p = torch.cat([m.predict_reward(
                    torch.tensor(A[k:k + 4096], device=DEV)).cpu()
                    for k in range(0, len(A), 4096)]).numpy()
            sc = score(p, y)
            rows.append({"d": d, "seed": seed, "arm": arm, "order": stratum,
                         "n_params": sum(q.numel() for q in m.parameters()),
                         **sc, **roll.get(stratum, {})})
            print(f"  d={d:4d} seed={seed} {arm:8} order={stratum:4} "
                  f"p@{TOPK}={sc['precision_at_k']:.3f} rho={sc['spearman']:+.3f}"
                  + (f" roll={roll[stratum]['latent_mse_vs_fixed_ref']:.3f}"
                     if stratum in roll else ""), flush=True)
    return rows


def main() -> None:
    print(f"  E1 order generalisation on {LANDSCAPE}: L={L}, test order >= 3, "
          f"{'steps=' + str(STEP_TARGET) if STEP_TARGET else 'epochs=' + str(EPOCHS)}, "
          f"dev={DEV}")
    rows = []
    for d in DIMS:
        for seed in SEEDS:
            rows.extend(run_cell(d, seed))
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"wrote {OUT_JSON.relative_to(ROOT)}  ({len(rows)} rows)")


if __name__ == "__main__":
    main()
