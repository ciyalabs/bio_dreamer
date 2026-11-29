"""Steps 3.3 and 3.4 — one-step accuracy and multi-step rollout error growth.

Step 3.2 asks whether the latent survives training. These ask whether it is any *use*:
can the dynamics head predict where a mutation lands, and does that prediction survive
being applied repeatedly to its own output?

**The control that matters is the identity baseline.** A variant differs from its parent
at one residue out of 118-735, so `h_{t+1}` is very close to `h_t` and "predict no change"
is a strong predictor by any absolute error measure. Every number here is therefore
reported as a ratio to that baseline: below 1 the dynamics head beats "nothing happened",
at or above 1 it does not, whatever the raw MSE looks like.

**On reward error (Step 3.3).** The registered question is not latent error but reward
error *through* the predicted latent against the true latent, because that difference is
what a planner actually consumes. A model can be mediocre in latent space and fine in
reward space if its errors are orthogonal to the reward head's sensitive directions, and
the opposite is equally possible.

**On chains (Step 3.4).** A k-step chain is a path in the transition graph: variants
v_0 -> v_1 -> ... -> v_k where each step adds one substitution and every intermediate is
measured. The model is rolled forward from `encode(v_0)` through the k actions WITHOUT
being re-anchored, and compared against `encode(v_k)`. Re-anchoring at each step would
measure one-step error k times over and is the easy mistake here.

Chains come from the planning assays' own transition graph rather than from the
registered GB1 all-doubles and HIS3 hypercubes. Both of those are in `splits/heldout.yaml`
("excluded from BOTH reward-head and dynamics training"), and World Model B is per-protein
-- its adapter and position embedding are fitted to one protein's states -- so it cannot be
rolled out on a protein it never saw without either breaking the firewall or inventing a
transfer mechanism the plan does not specify. Logged as a deviation.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import torch


@dataclass
class Chain:
    """Paths of equal length k through the transition graph."""

    start: np.ndarray      # (n,) state index of v_0
    end: np.ndarray        # (n,) state index of v_k
    actions: np.ndarray    # (n, k, 2) columns are (position, amino-acid index)

    @property
    def k(self) -> int:
        return self.actions.shape[1]

    def __len__(self) -> int:
        return len(self.start)


def build_chains(tr, k: int, max_chains: int = 2000, seed: int = 0) -> Chain:
    """Sample `max_chains` paths of exactly k steps from a `Transitions` graph.

    Walks forward from a random start, choosing one outgoing edge at a time. Every
    intermediate variant is a measured one, because an edge only exists where both
    endpoints were encoded -- so a k-step chain is k real mutations, not an extrapolation
    through states that were never observed.
    """
    if k < 1:
        raise ValueError(f"k must be >= 1, got {k}")
    rng = np.random.default_rng(seed)
    out: dict[int, list[int]] = {}
    for i, (s, d) in enumerate(zip(tr.src, tr.dst)):
        out.setdefault(int(s), []).append(i)
    if not out:
        return Chain(np.zeros(0, np.int64), np.zeros(0, np.int64),
                     np.zeros((0, k, 2), np.int64))

    starts = np.array(sorted(out))
    rng.shuffle(starts)
    chains, acts = [], []
    # try each start once; a start whose walk dies before k steps is dropped rather than
    # padded, so every returned chain is exactly k real mutations
    for s0 in starts:
        node, path = int(s0), []
        for _ in range(k):
            edges = out.get(node)
            if not edges:
                break
            e = edges[rng.integers(len(edges))]
            path.append((int(tr.position[e]), int(tr.aa[e])))
            node = int(tr.dst[e])
        if len(path) == k:
            chains.append((int(s0), node))
            acts.append(path)
        if len(chains) >= max_chains:
            break
    if not chains:
        return Chain(np.zeros(0, np.int64), np.zeros(0, np.int64),
                     np.zeros((0, k, 2), np.int64))
    return Chain(
        np.array([c[0] for c in chains], np.int64),
        np.array([c[1] for c in chains], np.int64),
        np.array(acts, np.int64),
    )


@torch.no_grad()
def one_step(model, z_src: torch.Tensor, z_dst: torch.Tensor,
             pos: torch.Tensor, aa: torch.Tensor,
             y_true: torch.Tensor | None = None) -> dict:
    """Step 3.3. Latent error against the encoder, and reward error through it."""
    model.eval()
    h_t = model.encode(z_src)
    h_next = model.encode(z_dst)
    pred = model.step(h_t, pos, aa)

    flat = (lambda x: x.flatten(1)) if h_next.ndim == 3 else (lambda x: x)
    err = (flat(pred) - flat(h_next)).pow(2).sum(-1)
    null = (flat(h_t) - flat(h_next)).pow(2).sum(-1)

    r_pred = model.predict_reward(pred)
    r_true = model.predict_reward(h_next)
    r_null = model.predict_reward(h_t)

    out = {
        "n": int(len(err)),
        "latent_mse": float(err.mean()),
        "identity_latent_mse": float(null.mean()),
        "latent_vs_identity": float(err.mean() / null.mean().clamp(min=1e-12)),
        # the quantity a planner actually consumes
        "reward_mae_through_predicted": float((r_pred - r_true).abs().mean()),
        "reward_mae_identity": float((r_null - r_true).abs().mean()),
        "reward_vs_identity": float(
            (r_pred - r_true).abs().mean() / (r_null - r_true).abs().mean().clamp(min=1e-12)
        ),
        "reward_corr_predicted_vs_true": _corr(r_pred, r_true),
    }
    if y_true is not None:
        # against the MEASURED fitness, not just against the head's own output: a head
        # that is wrong about the assay can still be self-consistent
        out["reward_mae_vs_measured_through_predicted"] = float((r_pred - y_true).abs().mean())
        out["reward_mae_vs_measured_through_true"] = float((r_true - y_true).abs().mean())
        out["reward_corr_vs_measured_through_predicted"] = _corr(r_pred, y_true)
        out["reward_corr_vs_measured_through_true"] = _corr(r_true, y_true)
    model.train()
    return out


def _corr(a: torch.Tensor, b: torch.Tensor) -> float:
    a = a.flatten().double()
    b = b.flatten().double()
    a = a - a.mean()
    b = b - b.mean()
    den = (a.norm() * b.norm()).clamp(min=1e-12)
    return float((a @ b) / den)


@torch.no_grad()
def rollout(model, gather, chain: Chain, device) -> dict:
    """Step 3.4. Roll k steps from `encode(v_0)` without re-anchoring, then compare.

    `gather(rows)` returns the encoder states for those state indices, so this works the
    same on an in-memory table and on a disk-backed memmap.
    """
    model.eval()
    z0 = gather(chain.start)
    zk = gather(chain.end)
    h = model.encode(z0)
    h_true_k = model.encode(zk)
    h0 = h.clone()

    for step in range(chain.k):
        pos = torch.as_tensor(chain.actions[:, step, 0], device=device)
        aa = torch.as_tensor(chain.actions[:, step, 1], device=device)
        h = model.step(h, pos, aa)          # fed its OWN output, never re-anchored

    flat = (lambda x: x.flatten(1)) if h.ndim == 3 else (lambda x: x)
    err = (flat(h) - flat(h_true_k)).pow(2).sum(-1)
    null = (flat(h0) - flat(h_true_k)).pow(2).sum(-1)

    r_roll = model.predict_reward(h)
    r_true = model.predict_reward(h_true_k)
    r_null = model.predict_reward(h0)
    model.train()
    return {
        "k": chain.k,
        "n_chains": len(chain),
        "latent_mse": float(err.mean()),
        "identity_latent_mse": float(null.mean()),
        "latent_vs_identity": float(err.mean() / null.mean().clamp(min=1e-12)),
        "reward_mae": float((r_roll - r_true).abs().mean()),
        "reward_mae_identity": float((r_null - r_true).abs().mean()),
        "reward_vs_identity": float(
            (r_roll - r_true).abs().mean() / (r_null - r_true).abs().mean().clamp(min=1e-12)
        ),
        "reward_corr": _corr(r_roll, r_true),
    }
