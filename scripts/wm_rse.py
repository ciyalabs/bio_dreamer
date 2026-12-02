"""E2 -- does the reward model recognise reciprocal sign epistasis?

This is the mechanism by which a latent world model could beat an additive one, and the
project never tested it. Steps 5.1/5.2 showed the PLANNER crosses reciprocal sign epistasis
on synthetic landscapes (`results/synthetic_planner.md`: AA = 1.0 wild type, AB = BA = 0.2,
BB above both). Nothing ever asked whether the REWARD MODEL ranks such combinations
correctly -- and an additive model cannot, by construction: it predicts the sum of two
deleterious singles and must place the beneficial double below the wild type.

    RSE double   f(wt + m_i) < f(wt),  f(wt + m_j) < f(wt),  f(wt + m_i + m_j) > f(wt)

Every arm trains on SINGLES ONLY, so no model has seen any double. Three questions:

    1. over all held-out doubles, which arm ranks best?           (p@100, rho)
    2. restricted to doubles whose BOTH singles are deleterious, how many of the true
       RSE doubles does the arm recover in its top-N?             (the sharp test)
    3. does any arm place an RSE double above the wild type at all?

The additive baseline's score on question 2 is the floor the test is built around: it is
not low by accident, it is zero by construction, which is what makes a non-zero score
evidence of something the additive null cannot do.

Writes `results/wm_rse{BD_TAG}.json`.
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
OUT_JSON = ROOT / "results" / f"wm_rse{TAG}.json"
DEV = W.DEV
L, R = W.N_SITES, W.N_RES
EPOCHS = int(os.environ.get("BD_EPOCHS", "400"))
DIMS = tuple(int(x) for x in os.environ.get("BD_DIMS", "64,128").split(","))
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(5))
N_DOUBLE_TEST = int(os.environ.get("BD_NDOUBLE_TEST", "20000"))
N_RSE_SET = int(os.environ.get("BD_NRSE_SET", "40000"))
# Coupling strength 1.0 leaves this landscape too additive to carry the question: 0.5% of
# both-deleterious pairs are RSE, which is too few to measure. 4.0 puts the realised
# epistatic fraction at ~0.85, inside the range Step 1.1's audit measured on real
# landscapes (up to 0.9723), and RSE prevalence at ~1.5%. `calibrated_to` cannot be used
# -- it is binary-alphabet only, and `variance_split` enumerates 20^32 sequences -- so the
# closed form its docstring states is applied directly and the realised fraction is
# measured by Monte Carlo and reported per seed, rather than assumed.
COUPLING = float(os.environ.get("BD_COUPLING", "4.0"))
# Training on singles only is what makes every test double unseen -- but it leaves the
# neural arms with 608 reads, a regime where ridge wins on everything, so a loss there
# reads as "data-starved" as much as "cannot represent sign reversal". BD_RSE_EXTRA adds
# random sequences (labelled, uniform over the space, as wm_thesis trains) to the training
# set. No double is ever added, so the test set stays unseen at any budget.
EXTRA = int(os.environ.get("BD_RSE_EXTRA", "0"))
# BD_RSE_LOCAL=k draws the extra sequences from the LOCAL neighbourhood instead -- Hamming
# distance in [3, k] from the wild type -- which separates "more data" from "data from a
# different part of the space". Uniform draws sit ~L*(1-1/R) mutations out, where a
# strongly-coupled Potts landscape is mostly floored, and a one-hot ridge fit on them loses
# the single-mutation resolution the RSE ranking depends on. hd >= 3 by construction here,
# so no double can enter the training set -- no filtering step is needed.
LOCAL = int(os.environ.get("BD_RSE_LOCAL", "0"))
if LOCAL and LOCAL < 3:
    raise SystemExit("BD_RSE_LOCAL must be >= 3: a draw at distance 2 is a test double")
TOPK = 100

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
    def __init__(self, d: int, per_position: bool = False) -> None:
        super().__init__(d)
        if per_position:
            self.dyn_pp = nn.Sequential(nn.Linear(2 * d, 2 * d), nn.GELU(),
                                        nn.Linear(2 * d, d))

    def step(self, Za, a):
        if hasattr(self, "dyn_pp"):
            A = a[:, None, :].expand(-1, Za.shape[1], -1)
            return Za + self.dyn_pp(torch.cat([Za, A], -1))
        return Za + self.dyn(torch.cat([Za.mean(1), a], -1))[:, None, :]


def epistatic_fraction(pl, rng, n: int = 4000) -> float:
    """Monte-Carlo additive/pair variance split over the uniform sequence measure."""
    S = rng.integers(0, R, size=(n, L))
    add = pl.field[np.arange(L), S].sum(1)
    pair = np.zeros(n)
    for i in range(L):
        for j in range(i + 1, L):
            pair += pl.coupling[i, j][S[:, i], S[:, j]]
    va, vp = float(np.var(add)), float(np.var(pair))
    return vp / (va + vp) if (va + vp) else 0.0


def build(seed: int):
    pl = PottsLandscape.random(n_sites=L, n_residues=R, coupling_strength=COUPLING,
                               seed=seed)
    alpha = list(pl.alphabet)
    fit = lambda A: pl.fitness_many(["".join(alpha[i] for i in r) for r in A])  # noqa: E731
    rng = np.random.default_rng(2000 + seed)
    wt = rng.integers(0, R, size=L)
    f_wt = float(fit(wt[None])[0])

    # every single substitution: L x (R-1)
    rows, key = [], []
    for p in range(L):
        for r in range(R):
            if r == wt[p]:
                continue
            s = wt.copy()
            s[p] = r
            rows.append(s)
            key.append((p, r))
    singles = np.array(rows)
    y_singles = fit(singles)
    f_single = {k: float(v) for k, v in zip(key, y_singles)}

    def pairs(keys_a, keys_b, n):
        rows, ks, seen = [], [], set()
        tries = 0
        while len(rows) < n and tries < 40 * n:
            tries += 1
            (i, ri) = keys_a[rng.integers(0, len(keys_a))]
            (j, rj) = keys_b[rng.integers(0, len(keys_b))]
            if i == j:
                continue
            k = (int(i), int(ri), int(j), int(rj)) if i < j else (int(j), int(rj), int(i), int(ri))
            if k in seen:
                continue
            seen.add(k)
            v = wt.copy()
            v[i], v[j] = ri, rj
            rows.append(v)
            ks.append(k)
        return np.array(rows), ks

    # Q1: doubles sampled uniformly over all (site, residue) pairs -- the ordinary task
    doubles, d_key = pairs(key, key, N_DOUBLE_TEST)
    y_doubles = fit(doubles)
    both_del = np.array([f_single[(i, ri)] < f_wt and f_single[(j, rj)] < f_wt
                         for i, ri, j, rj in d_key])
    is_rse = both_del & (y_doubles > f_wt)

    # Q2: the RSE set, built ONLY from deleterious singles, so every member has both
    # singles deleterious by construction and the subset is large enough to measure.
    # Sampling uniformly gives ~0.5% both-deleterious members, which is why Q1 alone
    # cannot carry the question.
    dele = [k for k in key if f_single[k] < f_wt]
    rse_X, rse_key = pairs(dele, dele, N_RSE_SET)
    y_rse = fit(rse_X)
    rse_lab = y_rse > f_wt
    return dict(pl=pl, wt=wt, f_wt=f_wt, singles=singles, y_singles=y_singles,
                doubles=doubles, y_doubles=y_doubles, both_del=both_del, is_rse=is_rse,
                rse_X=rse_X, y_rse=y_rse, rse_lab=rse_lab, n_deleterious=len(dele),
                epistatic_fraction=epistatic_fraction(pl, np.random.default_rng(seed)),
                rng=rng)


def onehot(A):
    X = np.zeros((len(A), L * R), dtype=np.float32)
    X[np.arange(len(A))[:, None], np.arange(L)[None] * R + A] = 1.0
    return X


def rse_metrics(pred_q1, pred_q2, B) -> dict:
    """Q1 scores the ordinary task over uniformly sampled doubles. Q2 is the sharp test:
    over a set in which EVERY member has both singles deleterious, how many of the true
    RSE doubles land in the arm's top-N, with N set to the true count so the metric is
    recall at the natural operating point and chance is exactly the prevalence."""
    y = B["y_doubles"]
    k = min(TOPK, len(y))
    top = set(np.argsort(-y)[:k].tolist())
    out = {"precision_at_k": len([i for i in np.argsort(-pred_q1)[:k] if i in top]) / k,
           "spearman": float(spearmanr(pred_q1, y).statistic),
           "n_both_deleterious_q1": int(B["both_del"].sum()),
           "n_rse_q1": int(B["is_rse"].sum()),
           "n_deleterious_singles": int(B["n_deleterious"]),
           "epistatic_fraction": float(B["epistatic_fraction"])}
    lab, yr = B["rse_lab"], B["y_rse"]
    n = int(lab.sum())
    out.update({"rse_set_size": int(len(lab)), "n_rse": n,
                "rse_chance": float(n / len(lab)) if len(lab) else 0.0})
    if n:
        hit = lab[np.argsort(-pred_q2)[:n]].sum()
        out["rse_recall_at_n"] = float(hit / n)
        out["rse_lift"] = float((hit / n) / (n / len(lab)))
        out["rse_spearman"] = float(spearmanr(pred_q2, yr).statistic)
        # Q3: does the arm rank ANY true RSE double above its median prediction on the
        # set? A model that cannot represent sign reversal should not.
        med = float(np.median(pred_q2))
        out["rse_above_median"] = float((pred_q2[lab] > med).mean())
    return out


def fit_arm(ld, li, ls, pp, d, Xtr, ytr, Sa, Sb, pos, res, seed):
    torch.manual_seed(seed)
    m = System(d, per_position=bool(pp)).to(DEV)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
    t = lambda a: torch.tensor(a, device=DEV)                               # noqa: E731
    X = t(Xtr)
    Y = torch.tensor(ytr, dtype=torch.float32, device=DEV)
    Y = (Y - Y.mean()) / (Y.std() or 1.0)
    SA, SB, P, Rs = t(Sa), t(Sb), t(pos), t(res)
    n, bs = len(ytr), 256
    for _ in range(EPOCHS):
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
                    lo = m.inv(torch.cat([Za, Zb], -1).mean(1))
                    loss = loss + li * (
                        nn.functional.cross_entropy(lo[:, :L], P[jb])
                        + nn.functional.cross_entropy(lo[:, L:], Rs[jb]))
            if ls:
                loss = loss + ls * W.sigreg(Z)
            loss.backward()
            opt.step()
    return m.eval()


def run_cell(d: int, seed: int) -> list[dict]:
    B = build(seed)
    Xtr, ytr = B["singles"], B["y_singles"]
    rng = B["rng"]
    if EXTRA:
        pl = B["pl"]
        alpha = list(pl.alphabet)
        if LOCAL:
            Xe = np.repeat(B["wt"][None], EXTRA, axis=0)
            for i, h in enumerate(rng.integers(3, LOCAL + 1, size=EXTRA)):
                for pp in rng.choice(L, size=int(h), replace=False):
                    cand = [r for r in range(R) if r != B["wt"][pp]]
                    Xe[i, pp] = cand[int(rng.integers(0, len(cand)))]
        else:
            Xe = rng.integers(0, R, size=(EXTRA, L))
        # guard: a drawn sequence at Hamming distance 2 from the wild type would put a
        # double in the training set and void the experiment
        hd = (Xe != B["wt"][None]).sum(1)
        Xe = Xe[hd > 2]
        ye = pl.fitness_many(["".join(alpha[i] for i in r) for r in Xe])
        Xtr = np.concatenate([Xtr, Xe])
        ytr = np.concatenate([ytr, ye])
    # self-supervised transitions from the training singles
    Sa = Xtr.copy()
    pos = rng.integers(0, L, size=len(Xtr))
    res = rng.integers(0, R, size=len(Xtr))
    Sb = Sa.copy()
    Sb[np.arange(len(Xtr)), pos] = res

    rows = []
    if d == DIMS[0]:
        Ztr, Zte = onehot(Xtr), onehot(B["doubles"])
        ctr = (Xtr != B["wt"][None]).sum(1, keepdims=True).astype(np.float32)
        cte = (B["doubles"] != B["wt"][None]).sum(1, keepdims=True).astype(np.float32)
        al = [0.1, 1.0, 10.0, 100.0]
        Zr = onehot(B["rse_X"])
        cr = (B["rse_X"] != B["wt"][None]).sum(1, keepdims=True).astype(np.float32)
        for name, Xa, Xb, Xc in (("additive", Ztr, Zte, Zr),
                                 ("additive+count", np.concatenate([Ztr, ctr], 1),
                                  np.concatenate([Zte, cte], 1),
                                  np.concatenate([Zr, cr], 1))):
            f = RidgeCV(alphas=al).fit(Xa, ytr)
            sc = rse_metrics(f.predict(Xb), f.predict(Xc), B)
            rows.append({"d": None, "seed": seed, "arm": name, **sc})
            print(f"  seed={seed} {name:15} p@{TOPK}={sc['precision_at_k']:.3f} "
                  f"rse_recall={sc.get('rse_recall_at_n', float('nan')):.3f} "
                  f"(chance {sc.get('rse_chance', float('nan')):.3f}, "
                  f"n_rse={sc['n_rse']})", flush=True)

    for arm, ld, li, ls, pp in ARMS:
        m = fit_arm(ld, li, ls, pp, d, Xtr, ytr, Sa, Sb, pos, res, seed)
        with torch.no_grad():
            pr = []
            for Dt in (B["doubles"], B["rse_X"]):
                pr.append(torch.cat([
                    m.predict_reward(torch.tensor(Dt[k:k + 4096], device=DEV)).cpu()
                    for k in range(0, len(Dt), 4096)]).numpy())
        sc = rse_metrics(pr[0], pr[1], B)
        rows.append({"d": d, "seed": seed, "arm": arm, "n_train": int(len(ytr)),
                     "extra": EXTRA, "local": LOCAL,
                     "n_params": sum(q.numel() for q in m.parameters()), **sc})
        print(f"  d={d:4d} seed={seed} {arm:8} p@{TOPK}={sc['precision_at_k']:.3f} "
              f"rse_recall={sc.get('rse_recall_at_n', float('nan')):.3f} "
              f"lift={sc.get('rse_lift', float('nan')):.2f}", flush=True)
    return rows


def main() -> None:
    print(f"  E2 reciprocal sign epistasis: Potts L={L}, train = singles only "
          f"({L * (R - 1):,} reads), test = {N_DOUBLE_TEST:,} unseen doubles, dev={DEV}")
    rows = []
    for d in DIMS:
        for seed in SEEDS:
            rows.extend(run_cell(d, seed))
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"wrote {OUT_JSON.relative_to(ROOT)}  ({len(rows)} rows)")


if __name__ == "__main__":
    main()
