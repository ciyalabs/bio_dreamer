"""Train an actor inside the latent world model, which is what the proposal actually asks for.

`wm_thesis.py` tested the world-model objectives as representation learning and
`wm_planning.py` tested the dynamics model as a search accelerator. Neither builds the
thing the proposal names: a Dreamer-style agent whose policy is trained on IMAGINED
rollouts -- latent trajectories produced by the dynamics model, never decoded to
sequences and never scored by the oracle.

That distinction is the whole claim, so it is the thing to isolate. Three actors, same
architecture, same reward model, same number of policy-gradient updates:

    actor-latent    rollouts are latent. Encode the start states once, then roll the
                    dynamics head forward T steps. This is imagination: no re-encoding.
    actor-decoded   rollouts are real. Apply each sampled substitution to the sequence
                    and re-encode. Exact, and ~T x 78 times the compute.
    actor-direct    rollouts are real, against the reward-only model, so the dynamics
                    objective is absent from training as well as from rollout.

If `actor-latent` matches `actor-decoded` it has bought the proposal's advantage: the same
policy for a fraction of the compute, which is the case for a world model. If it falls
short, imagination error is the binding constraint and a protein actor should be trained
on re-encoded states, which is a concrete architectural finding either way.

Two references price the result. `search-greedy` is exact hill-climbing on the same reward
model -- no policy, no training -- and `random-screen` is the best of as many random draws
as the actor's training consumed in encoder-equivalents. An actor that cannot beat
spending its own training budget on random measurement has not earned its existence.

Capacity is swept because the proposal fixed d=128 from a single frozen-encoder
measurement, and an actor's appetite for capacity need not match a regressor's.

    BD_DIMS=64,128,256 BD_SEED_LIST=0,1,2 python -I scripts/wm_rl.py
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

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wm_planning as P  # noqa: E402
import wm_thesis as W  # noqa: E402
from biodreamer.eval.potts import PottsLandscape  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"wm_rl{TAG}.json"
OUT_MD = ROOT / "results" / f"wm_rl{TAG}.md"
DEV = W.DEV
L, R = W.N_SITES, W.N_RES

DIMS = tuple(int(x) for x in os.environ.get("BD_DIMS", "64,128,256").split(","))
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(3))
HORIZON = int(os.environ.get("BD_HORIZON", "8"))
UPDATES = int(os.environ.get("BD_UPDATES", "300"))
EPISODES = int(os.environ.get("BD_EPISODES", "128"))
ENTROPY = float(os.environ.get("BD_ENTROPY", "0.01"))
N_REF = 20000


class Actor(nn.Module):
    """A distribution over (position, residue) given the pooled latent state."""

    def __init__(self, d: int) -> None:
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d, 2 * d), nn.GELU(), nn.Linear(2 * d, L * R))

    def forward(self, zbar: torch.Tensor) -> torch.Tensor:
        return self.net(zbar)


def enc_cost(m: W.System, d: int) -> tuple[float, float]:
    p = lambda mod: sum(q.numel() for q in mod.parameters())  # noqa: E731
    return float(L * p(m.enc.tf) + L * d), float(p(m.act) + p(m.dyn))


def rollout(m: W.System, actor: Actor, S0, z0, r0, latent: bool):
    """T substitutions chosen by the actor. Returns (logp, entropy, return, seqs, cost).

    `latent=True` never decodes: the next state is the dynamics head's prediction, which
    is imagination. `latent=False` writes the substitution into the sequence and
    re-encodes, which is exact and costs an encoder pass per step.

    Start latents are supplied already encoded in BOTH arms -- a replay buffer stores
    them, as Dreamer's does -- so the only thing that differs is per-step re-encoding.
    Charging the start encode to each update instead would hide the effect being
    measured behind a constant both arms pay.
    """
    n = S0.shape[0]
    Scur, zb = S0.clone(), z0
    logps, ents = [], []
    n_enc = n_dyn = 0
    for _ in range(HORIZON):
        logits = actor(zb)
        dist = torch.distributions.Categorical(logits=logits)
        a = dist.sample()
        logps.append(dist.log_prob(a))
        ents.append(dist.entropy())
        pos, res = a // R, a % R
        if latent:
            zb = P.latent_step(m, zb, pos, res)
            n_dyn += n
        else:
            Scur = Scur.clone()
            Scur[torch.arange(n, device=DEV), pos] = res
            with torch.no_grad():
                zb = m.enc(Scur).mean(1)
            n_enc += n
    with torch.no_grad():
        ret = m.reward(zb).squeeze(-1) - r0        # improvement over the start state
    return (torch.stack(logps).sum(0), torch.stack(ents).sum(0), ret,
            Scur, n_enc, n_dyn)


def train_actor(m: W.System, d: int, S0_pool: torch.Tensor, latent: bool, seed: int):
    torch.manual_seed(seed + 1234)
    actor = Actor(d).to(DEV)
    opt = torch.optim.AdamW(actor.parameters(), lr=3e-4, weight_decay=0.0)
    with torch.no_grad():                      # the replay buffer, encoded once
        Zpool = m.enc(S0_pool).mean(1)
        Rpool = m.reward(Zpool).squeeze(-1)
    n_enc, n_dyn = S0_pool.shape[0], 0
    for _ in range(UPDATES):
        idx = torch.randint(0, S0_pool.shape[0], (EPISODES,), device=DEV)
        logp, ent, ret, _, ne, nd = rollout(
            m, actor, S0_pool[idx], Zpool[idx], Rpool[idx], latent)
        n_enc += ne
        n_dyn += nd
        adv = ret - ret.mean()
        sd = ret.std()
        if sd > 1e-6:
            adv = adv / sd
        loss = -(adv.detach() * logp).mean() - ENTROPY * ent.mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return actor.eval(), n_enc, n_dyn


@torch.no_grad()
def deploy(m: W.System, actor: Actor, S0: torch.Tensor, latent: bool) -> torch.Tensor:
    """Greedy deployment: always take the actor's most probable substitution.

    Deployment decodes in every arm -- the design has to be a real sequence -- so the
    latent actor is not advantaged here. Only its TRAINING was imagined.

    The best state along the trajectory is kept, not the last one. `exact_greedy` stops at
    a local optimum, so returning the actor's step-8 state would penalise it for any
    downhill move after step 3 and the comparison would be measuring stopping rules rather
    than policies. Kept by the model's OWN belief, which costs no oracle read.
    """
    n = S0.shape[0]
    Scur = S0.clone()
    best = S0.clone()
    best_v = m.predict_reward(Scur)
    for _ in range(HORIZON):
        zb = m.enc(Scur).mean(1)
        a = actor(zb).argmax(-1)
        Scur[torch.arange(n, device=DEV), a // R] = a % R
        v = m.predict_reward(Scur)
        take = v > best_v
        if take.any():
            best[take] = Scur[take]
            best_v = torch.where(take, v, best_v)
    return best


def run_cell(d: int, seed: int) -> dict:
    pl = PottsLandscape.random(n_sites=L, n_residues=R, coupling_strength=1.0, seed=seed)
    alpha = list(pl.alphabet)
    seq = lambda a: "".join(alpha[i] for i in a)  # noqa: E731
    rng = np.random.default_rng(seed)
    S = rng.integers(0, R, size=(W.N_TRAIN + N_REF, L))
    y = pl.fitness_many([seq(r) for r in S])
    tr, re = slice(0, W.N_TRAIN), slice(W.N_TRAIN, None)
    ref = y[re]

    pos = rng.integers(0, L, size=W.N_TRAIN)
    res = rng.integers(0, R, size=W.N_TRAIN)
    Sb = S[tr].copy()
    Sb[np.arange(W.N_TRAIN), pos] = res
    t = lambda a: torch.tensor(a, device=DEV)  # noqa: E731
    mu, sd = y[tr].mean(), (y[tr].std() or 1.0)
    ytr = torch.tensor((y[tr] - mu) / sd, dtype=torch.float32, device=DEV)

    models = {
        "dyn": W.fit(1.0, 0.0, 0.0, d, t(S[tr]), ytr, t(S[tr]), t(Sb), t(pos), t(res), seed),
        "direct": W.fit(0.0, 0.0, 0.0, d, t(S[tr]), ytr, t(S[tr]), t(Sb), t(pos), t(res), seed),
    }
    c_enc, c_dyn = enc_cost(models["dyn"], d)
    # start states: the top 256 measured variants, which is what a campaign would hold
    top = np.argsort(-y[tr])[:256]
    pool = t(S[tr][top])
    S0 = t(S[tr][np.argmax(y[tr])][None])

    rows = []
    arms = [("actor-latent", "dyn", True), ("actor-decoded", "dyn", False),
            ("actor-direct", "direct", False)]
    for name, mk, latent in arms:
        t0 = time.time()
        actor, ne, nd = train_actor(models[mk], d, pool, latent, seed)
        design = deploy(models[mk], actor, pool.clone(), latent)
        with torch.no_grad():
            pred = models[mk].predict_reward(design)
        best = design[int(pred.argmax())].cpu().numpy()
        f_model = float(pl.fitness(seq(best)))
        f_pop = pl.fitness_many([seq(r) for r in design.cpu().numpy()])
        cost = ne + nd * (c_dyn / c_enc) + len(design)
        rows.append({"d": d, "seed": seed, "arm": name, "model": mk, "latent": latent,
                     "true_fitness": f_model, "pop_best": float(np.max(f_pop)),
                     "pop_mean": float(np.mean(f_pop)),
                     "pct_of_ref": float((ref < f_model).mean()),
                     "train_enc": int(ne), "train_dyn": int(nd),
                     "cost_enc_equiv": float(cost), "secs": round(time.time() - t0, 1)})
        print(f"  d={d:4d} s={seed} {name:14s} f={f_model:+8.3f} "
              f"popbest={np.max(f_pop):+8.3f} pct={rows[-1]['pct_of_ref']:.4f} "
              f"cost={cost:12,.0f} ({rows[-1]['secs']}s)", flush=True)

    # references, priced in the same currency
    for mk in ("dyn", "direct"):
        des, ne, nd = P.exact_greedy(models[mk], S[tr][int(np.argmax(y[tr]))].copy(),
                                     HORIZON, 1)
        f = float(pl.fitness(seq(des)))
        rows.append({"d": d, "seed": seed, "arm": f"search-greedy-{mk}", "model": mk,
                     "latent": False, "true_fitness": f, "pop_best": f, "pop_mean": f,
                     "pct_of_ref": float((ref < f).mean()), "train_enc": 0, "train_dyn": 0,
                     "cost_enc_equiv": float(ne + nd * (c_dyn / c_enc)), "secs": 0.0})
        print(f"  d={d:4d} s={seed} {'search-greedy-' + mk:14s} f={f:+8.3f} "
              f"pct={rows[-1]['pct_of_ref']:.4f} cost={rows[-1]['cost_enc_equiv']:12,.0f}",
              flush=True)

    budget = int(np.mean([r["cost_enc_equiv"] for r in rows if r["arm"].startswith("actor")]))
    draws = min(budget, len(ref))
    f = float(np.max(ref[:draws]))
    rows.append({"d": d, "seed": seed, "arm": "random-screen", "model": "none",
                 "latent": False, "true_fitness": f, "pop_best": f, "pop_mean": f,
                 "pct_of_ref": float((ref < f).mean()), "train_enc": draws,
                 "train_dyn": 0, "cost_enc_equiv": float(draws), "secs": 0.0})
    print(f"  d={d:4d} s={seed} {'random-screen':14s} f={f:+8.3f} "
          f"pct={rows[-1]['pct_of_ref']:.4f} draws={draws:,} "
          f"(= the actors' own training cost, spent on measurement instead)", flush=True)
    return {"rows": rows, "ref_best": float(ref.max()), "train_best": float(y[tr].max()),
            "cost_ratio": c_enc / c_dyn}


def main() -> None:
    print(f"  Potts L={L}, dims={DIMS}, seeds={SEEDS}, horizon={HORIZON}, "
          f"updates={UPDATES}x{EPISODES} episodes, dev={DEV}", flush=True)
    cells = [run_cell(d, s) for d in DIMS for s in SEEDS]
    OUT_JSON.write_text(json.dumps(cells, indent=2) + "\n")
    rows = [r for c in cells for r in c["rows"]]

    arms, seen = [], set()
    for r in rows:
        if r["arm"] not in seen:
            seen.add(r["arm"])
            arms.append(r["arm"])
    Lx = ["# An actor trained inside the latent world model", "",
          f"Potts, L={L}, {W.N_TRAIN:,} measured variants, horizon {HORIZON} "
          f"substitutions, {UPDATES} policy-gradient updates of {EPISODES} episodes, "
          f"{len(SEEDS)} seeds. `actor-latent` trains on imagined latent rollouts and "
          "never re-encodes; `actor-decoded` re-encodes every step. Deployment decodes in "
          "every arm, so only training differs. Cost is in encoder-sequence-equivalents; "
          f"one encoder pass is {np.mean([c['cost_ratio'] for c in cells]):.0f} dynamics "
          "steps.", "",
          "| arm | " + " | ".join(f"d={d}" for d in DIMS) + " | mean pct | cost |",
          "|---|" + "---:|" * (len(DIMS) + 2)]
    for a in arms:
        cells_s = []
        for d in DIMS:
            v = [r["pct_of_ref"] for r in rows if r["arm"] == a and r["d"] == d]
            cells_s.append(f"{np.mean(v):.4f}" if v else "—")
        sub = [r for r in rows if r["arm"] == a]
        Lx.append(f"| {a} | " + " | ".join(cells_s) +
                  f" | {np.mean([r['pct_of_ref'] for r in sub]):.4f} | "
                  f"{np.mean([r['cost_enc_equiv'] for r in sub]):,.0f} |")
    Lx += ["", "`pct` is the fraction of a 20,000-variant random reference sample the "
           "design beats. `random-screen` is given as many real measurements as the "
           "actors spent on training, which is the comparison that decides whether "
           "model-based RL is worth doing at all at this scale.", "",
           f"Reference: best of 20,000 random = "
           f"{np.mean([c['ref_best'] for c in cells]):+.3f}; best measured variant every "
           f"arm starts from = {np.mean([c['train_best'] for c in cells]):+.3f}.", ""]
    OUT_MD.write_text("\n".join(Lx) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
