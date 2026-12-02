"""Does the latent dynamics model buy anything a direct reward model does not?

`wm_thesis.py` asked whether the proposal's objectives improve the reward head. They do
not. But that is not the proposal's claim. The proposal wants a world model so it can
PLAN -- roll candidate mutation sequences forward in latent space and pick the best
trajectory -- and a planner can be valuable even on a slightly worse reward head.

The thing to notice is that latent rollout cannot win on information. Predicting z' with
the dynamics head approximates what the encoder computes exactly, so reading
reward(dyn(z,a)) is strictly worse-informed than reading reward(enc(S')). The only
possible advantage is COMPUTE: the dynamics head is ~100x cheaper than an encoder pass,
so for a fixed budget latent rollout can search a much wider tree. That is a real
advantage or a false economy depending on how fast rollout error compounds, and it is
measurable.

So this script does two things.

1. Rollout fidelity vs horizon. How well does reward(dyn^h(z,a_1..a_h)) track
   reward(enc(S_h))? If fidelity collapses by h=2 there is nothing to plan with.

2. A cost-quality frontier. Several search strategies on the same trained system,
   each reporting (a) the true Potts fitness of the design it returns and (b) its cost
   in encoder-sequence-equivalents, counted from actual module parameter shapes:

       exact-greedy       depth-1, every neighbour through the full encoder
       exact-beam-W       beam W, every node through the full encoder
       latent-greedy      depth-1, every neighbour through the dynamics head
       latent-look2       depth-2 lookahead, dynamics head
       latent-beam-W      beam W over depth-2 latent rollouts

Searches run entirely inside the model -- no oracle feedback during the search, which is
the regime the proposal describes -- and the true landscape is read once, at the end, on
whatever the search returns.

Scored against the best of the 20,000-variant random reference sample, so the numbers say
"this design beats X% of what random screening of that size would have found".

    BD_DIMS=128 BD_SEED_LIST=0,1,2 python -I scripts/wm_planning.py
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wm_thesis as W  # noqa: E402
from biodreamer.eval.potts import PottsLandscape  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"wm_planning{TAG}.json"
OUT_MD = ROOT / "results" / f"wm_planning{TAG}.md"

DEV = W.DEV
L, R = W.N_SITES, W.N_RES
DIMS = tuple(int(x) for x in os.environ.get("BD_DIMS", "128").split(","))
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(3))
STEPS = int(os.environ.get("BD_STEPS", "8"))
BEAM = int(os.environ.get("BD_BEAM", "8"))
N_REF = 20000
HORIZONS = (1, 2, 3, 5, 8)


# ---------------------------------------------------------------- cost accounting
def costs(m: W.System, d: int) -> dict:
    """Cost of one call, in multiply-accumulates, from real parameter shapes.

    An encoder pass over one length-L sequence touches every transformer weight once per
    position, so it costs L * (transformer params). The dynamics route costs the act head
    plus the dyn head, once, independent of L -- which is where its advantage comes from.
    """
    p = lambda mod: sum(q.numel() for q in mod.parameters())  # noqa: E731
    enc = L * p(m.enc.tf) + L * d  # attention/ffn per position + embedding lookups
    return {"enc": float(enc), "dyn": float(p(m.act) + p(m.dyn)),
            "reward": float(p(m.reward)), "ratio": enc / (p(m.act) + p(m.dyn))}


# ---------------------------------------------------------------- model helpers
@torch.no_grad()
def enc_reward(m: W.System, S: np.ndarray, bs: int = 4096) -> np.ndarray:
    """Exact: full encoder pass, then the reward head."""
    out = []
    for k in range(0, len(S), bs):
        t = torch.tensor(S[k:k + bs], device=DEV)
        out.append(m.reward(m.enc(t).mean(1)).squeeze(-1).cpu().numpy())
    return np.concatenate(out)


@torch.no_grad()
def all_actions() -> tuple[torch.Tensor, torch.Tensor]:
    pos = torch.arange(L, device=DEV).repeat_interleave(R)
    res = torch.arange(R, device=DEV).repeat(L)
    return pos, res


@torch.no_grad()
def latent_step(m: W.System, zbar: torch.Tensor, pos, res) -> torch.Tensor:
    """One dynamics step in latent space, for a batch of (state, action) pairs.

    `fit` trains dyn to produce a single d-vector added to every position, so the mean
    latent moves by exactly that vector -- the pooled state is all the reward head reads,
    so the rollout can be carried on zbar alone.
    """
    a = m.act(W.action_onehot(pos, res))
    return zbar + m.dyn(torch.cat([zbar, a], -1))


@torch.no_grad()
def latent_reward(m: W.System, zbar: torch.Tensor) -> torch.Tensor:
    return m.reward(zbar).squeeze(-1)


# ---------------------------------------------------------------- search strategies
@torch.no_grad()
def exact_greedy(m, S0, steps, beam=1):
    """Hill-climb with every candidate scored by a full encoder pass."""
    pop = np.repeat(S0[None], beam, 0)
    scores = enc_reward(m, pop)
    n_enc = beam
    for _ in range(steps):
        cand = []
        for s in pop:
            c = np.repeat(s[None], L * R, 0)
            c[np.arange(L * R), np.arange(L).repeat(R)] = np.tile(np.arange(R), L)
            cand.append(c)
        cand = np.unique(np.concatenate(cand), axis=0)
        sc = enc_reward(m, cand)
        n_enc += len(cand)
        order = np.argsort(-sc)[:beam]
        if sc[order[0]] <= scores.max():
            break
        pop, scores = cand[order], sc[order]
    return pop[int(np.argmax(scores))], n_enc, 0


@torch.no_grad()
def latent_search(m, S0, steps, depth=1, beam=1):
    """Hill-climb with candidates scored by rolling the dynamics head forward.

    The current state is encoded once per step; every neighbour (and, at depth 2, every
    neighbour of a neighbour) is scored through the dynamics head instead.
    """
    pos, res = all_actions()
    pop = np.repeat(S0[None], beam, 0)
    n_enc, n_dyn = 0, 0
    best, best_sc = S0, -np.inf
    for _ in range(steps):
        t = torch.tensor(pop, device=DEV)
        zb = m.enc(t).mean(1)
        n_enc += len(pop)
        # depth 1: every single mutant of every beam member
        z1 = latent_step(m, zb.repeat_interleave(L * R, 0),
                         pos.repeat(len(pop)), res.repeat(len(pop)))
        n_dyn += z1.shape[0]
        sc = latent_reward(m, z1)
        if depth >= 2:
            # one more latent step from each depth-1 node, keep the best continuation
            top = torch.argsort(-sc)[:beam * L]
            z2 = latent_step(m, z1[top].repeat_interleave(L * R, 0),
                             pos.repeat(len(top)), res.repeat(len(top)))
            n_dyn += z2.shape[0]
            sc2 = latent_reward(m, z2).reshape(len(top), L * R).max(1).values
            sc = sc.clone()
            sc[top] = torch.maximum(sc[top], sc2)
        # The beam must hold DISTINCT sequences. Every member starts from the same seed
        # sequence, so taking the top `beam` scores returns `beam` copies of one move and
        # the beam never diversifies -- it silently degenerates to greedy at `beam` times
        # the cost. Deduplicate on the resulting sequence instead.
        chosen, seen_seq = [], set()
        for o in torch.argsort(-sc).tolist():
            src, act = divmod(int(o), L * R)
            cand = pop[src].copy()
            cand[act // R] = act % R
            k = cand.tobytes()
            if k in seen_seq:
                continue
            seen_seq.add(k)
            chosen.append(cand)
            if len(chosen) == beam:
                break
        pop = np.stack(chosen)
        # the model's own belief about the new population, read exactly
        ex = enc_reward(m, pop)
        n_enc += len(pop)
        if ex.max() > best_sc:
            best_sc, best = ex.max(), pop[int(np.argmax(ex))].copy()
    return best, n_enc, n_dyn


# ---------------------------------------------------------------- fidelity probe
@torch.no_grad()
def fidelity(m, S0_pool, rng) -> dict:
    """Rollout error vs horizon: reward(dyn^h) against reward(enc(true S_h))."""
    out = {}
    n = min(512, len(S0_pool))
    S = S0_pool[:n].copy()
    zb = m.enc(torch.tensor(S, device=DEV)).mean(1)
    cur = zb.clone()
    Sc = S.copy()
    for h in range(1, max(HORIZONS) + 1):
        p = rng.integers(0, L, size=n)
        r = rng.integers(0, R, size=n)
        cur = latent_step(m, cur, torch.tensor(p, device=DEV), torch.tensor(r, device=DEV))
        Sc[np.arange(n), p] = r
        if h in HORIZONS:
            pred = latent_reward(m, cur).cpu().numpy()
            true = enc_reward(m, Sc)
            out[h] = {"pearson": float(np.corrcoef(pred, true)[0, 1]),
                      "rmse": float(np.sqrt(np.mean((pred - true) ** 2))),
                      "true_sd": float(true.std())}
    return out


# ---------------------------------------------------------------- one cell
def run_cell(d: int, seed: int) -> dict:
    pl = PottsLandscape.random(n_sites=L, n_residues=R, coupling_strength=1.0, seed=seed)
    alpha = list(pl.alphabet)
    seq = lambda a: "".join(alpha[i] for i in a)  # noqa: E731
    rng = np.random.default_rng(seed)
    S = rng.integers(0, R, size=(W.N_TRAIN + N_REF, L))
    y = pl.fitness_many([seq(r) for r in S])
    tr, re = slice(0, W.N_TRAIN), slice(W.N_TRAIN, None)
    ref = y[re]

    Sa = S[tr].copy()
    pos = rng.integers(0, L, size=W.N_TRAIN)
    res = rng.integers(0, R, size=W.N_TRAIN)
    Sb = Sa.copy()
    Sb[np.arange(W.N_TRAIN), pos] = res
    t = lambda a: torch.tensor(a, device=DEV)  # noqa: E731
    mu, sd = y[tr].mean(), (y[tr].std() or 1.0)
    ytr = torch.tensor((y[tr] - mu) / sd, dtype=torch.float32, device=DEV)

    models = {
        "direct": W.fit(0.0, 0.0, 0.0, d, t(S[tr]), ytr, t(Sa), t(Sb), t(pos), t(res), seed),
        "dyn": W.fit(1.0, 0.0, 0.0, d, t(S[tr]), ytr, t(Sa), t(Sb), t(pos), t(res), seed),
    }
    C = costs(models["dyn"], d)
    S0 = S[tr][int(np.argmax(y[tr]))].copy()  # start from the best variant measured

    rows = []
    plans = [
        ("direct", "exact-greedy", lambda m: exact_greedy(m, S0, STEPS, 1)),
        ("direct", f"exact-beam{BEAM}", lambda m: exact_greedy(m, S0, STEPS, BEAM)),
        ("dyn", "exact-greedy", lambda m: exact_greedy(m, S0, STEPS, 1)),
        ("dyn", "latent-greedy", lambda m: latent_search(m, S0, STEPS, 1, 1)),
        ("dyn", "latent-look2", lambda m: latent_search(m, S0, STEPS, 2, 1)),
        ("dyn", f"latent-beam{BEAM}", lambda m: latent_search(m, S0, STEPS, 2, BEAM)),
    ]
    for mname, pname, fn in plans:
        t0 = time.time()
        design, n_enc, n_dyn = fn(models[mname])
        f_true = float(pl.fitness(seq(design)))
        cost = n_enc + n_dyn * (C["dyn"] / C["enc"])
        rows.append({"d": d, "seed": seed, "model": mname, "plan": pname,
                     "true_fitness": f_true,
                     "pct_of_ref": float((ref < f_true).mean()),
                     "beats_ref_best": bool(f_true > ref.max()),
                     "n_hops": int((design != S0).sum()),
                     "n_enc": int(n_enc), "n_dyn": int(n_dyn),
                     "cost_enc_equiv": float(cost), "secs": round(time.time() - t0, 1)})
        print(f"  d={d:4d} s={seed} {mname:6s} {pname:14s} f={f_true:+8.3f} "
              f"pct={rows[-1]['pct_of_ref']:.4f} cost={cost:10.0f} "
              f"({rows[-1]['secs']}s)", flush=True)

    fid = fidelity(models["dyn"], S[re], np.random.default_rng(seed + 7))
    print(f"  d={d:4d} s={seed} fidelity " +
          " ".join(f"h{h}:r={v['pearson']:+.3f}" for h, v in fid.items()) +
          f"  enc/dyn cost ratio={C['ratio']:.0f}", flush=True)
    return {"rows": rows, "fidelity": {str(k): v for k, v in fid.items()},
            "cost_ratio": C["ratio"], "ref_best": float(ref.max()),
            "ref_mean": float(ref.mean()), "train_best": float(y[tr].max()),
            "d": d, "seed": seed}


def main() -> None:
    print(f"  Potts L={L}, dims={DIMS}, seeds={SEEDS}, steps={STEPS}, dev={DEV}")
    cells = [run_cell(d, s) for d in DIMS for s in SEEDS]
    OUT_JSON.write_text(json.dumps(cells, indent=2) + "\n")

    rows = [r for c in cells for r in c["rows"]]
    keys = [(m, p) for m, p, _ in [(r["model"], r["plan"], 0) for r in rows]]
    seen, order = set(), []
    for k in keys:
        if k not in seen:
            seen.add(k)
            order.append(k)
    ratio = float(np.mean([c["cost_ratio"] for c in cells]))

    Lx = ["# Does the latent dynamics model buy anything the reward model does not?", "",
          f"Potts, L={L}, {W.N_TRAIN:,} measured variants to train on, search started from "
          f"the best of them, no oracle feedback during the search. {len(SEEDS)} seeds"
          f"{' x ' + str(len(DIMS)) + ' widths' if len(DIMS) > 1 else ''}. "
          "`pct of ref` is the fraction of a 20,000-variant random sample the returned "
          "design beats. Cost is in encoder-sequence-equivalents, counted from module "
          f"parameter shapes: one encoder pass costs {ratio:.0f}x one dynamics step, "
          "which is the entire case for latent planning.", "",
          "| model | plan | true fitness | pct of ref | cost (enc-equiv) | hops |",
          "|---|---|---:|---:|---:|---:|"]
    for m, p in order:
        sub = [r for r in rows if r["model"] == m and r["plan"] == p]
        Lx.append(f"| {m} | {p} | {np.mean([r['true_fitness'] for r in sub]):+.3f} | "
                  f"{np.mean([r['pct_of_ref'] for r in sub]):.4f} | "
                  f"{np.mean([r['cost_enc_equiv'] for r in sub]):,.0f} | "
                  f"{np.mean([r['n_hops'] for r in sub]):.1f} |")
    Lx += ["", f"Reference: best of 20,000 random = "
           f"{np.mean([c['ref_best'] for c in cells]):+.3f}; best measured variant the "
           f"search starts from = {np.mean([c['train_best'] for c in cells]):+.3f}.", "",
           "## Rollout fidelity vs horizon", "",
           "Pearson between the reward the rollout predicts and the reward the encoder "
           "assigns the sequence actually reached. This is the quantity that decides "
           "whether a deeper latent search is worth anything.", "",
           "| horizon | pearson | rmse / sd |", "|---|---:|---:|"]
    for h in HORIZONS:
        v = [c["fidelity"][str(h)] for c in cells if str(h) in c["fidelity"]]
        if v:
            Lx.append(f"| {h} | {np.mean([x['pearson'] for x in v]):+.3f} | "
                      f"{np.mean([x['rmse'] / max(x['true_sd'], 1e-9) for x in v]):.2f} |")
    Lx.append("")
    OUT_MD.write_text("\n".join(Lx) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
