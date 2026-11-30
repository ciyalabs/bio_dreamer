"""The H3 policy classes — that each one is the method it claims to be.

A policy that silently degenerates to "rank by surrogate mean" would make H3's
null result unfalsifiable: every class would tie, and the tie would look like the
registered expected outcome rather than like a bug. Each test below pins the
property that distinguishes one class from that degenerate case.
"""

from __future__ import annotations

import numpy as np
import pytest

from biodreamer.planning.policies import (
    ExpectedFreeEnergy,
    GFlowNet,
    PPOEntropy,
    SurrogateView,
)

ALPHABET = "ACDE"


def _view(n_sites: int = 3, seed: int = 0, sd_scale: float = 0.0) -> SurrogateView:
    """A complete small landscape with a known additive surrogate."""
    rng = np.random.default_rng(seed)
    seqs, vals = [], []
    w = rng.normal(size=(n_sites, len(ALPHABET)))
    for k in range(len(ALPHABET) ** n_sites):
        idx, s = k, []
        for _ in range(n_sites):
            s.append(idx % len(ALPHABET))
            idx //= len(ALPHABET)
        seqs.append("".join(ALPHABET[i] for i in s))
        vals.append(sum(w[i, a] for i, a in enumerate(s)))
    mean = np.array(vals)
    sd = rng.random(len(mean)) * sd_scale
    return SurrogateView(np.array(seqs), mean, sd, wild_type=ALPHABET[0] * n_sites)


@pytest.mark.parametrize(
    "policy", [ExpectedFreeEnergy(0.0), ExpectedFreeEnergy(2.0),
               PPOEntropy(steps=40, batch=64), GFlowNet(steps=40, batch=64)]
)
def test_every_policy_returns_a_permutation_of_the_candidates(policy):
    v = _view(sd_scale=1.0)
    order = policy.rank(v, seed=0)
    assert sorted(order.tolist()) == list(range(len(v.mean)))


def test_eta_zero_is_EXACTLY_greedy_on_the_mean():
    """The mandatory ablation has to be the thing it is supposed to ablate to."""
    v = _view(sd_scale=5.0)
    order = ExpectedFreeEnergy(0.0).rank(v)
    assert (v.mean[order] == np.sort(v.mean)[::-1]).all()


def test_a_nonzero_eta_actually_changes_the_order():
    """Otherwise the eta sweep measures nothing and H3's ablation is vacuous."""
    v = _view(sd_scale=5.0)
    a = ExpectedFreeEnergy(0.0).rank(v)
    b = ExpectedFreeEnergy(4.0).rank(v)
    assert not np.array_equal(a, b)
    # and the epistemic term must pull HIGH-uncertainty candidates up
    assert v.sd[b[:10]].mean() > v.sd[a[:10]].mean()


@pytest.mark.parametrize("policy", [PPOEntropy(steps=250, batch=128),
                                    GFlowNet(steps=250, batch=128)])
def test_the_trained_policies_find_good_candidates_rather_than_random_ones(policy):
    """A learned policy must beat sampling, or it has learned nothing.

    Deliberately a weak bar: the top 5 of its ranking must beat the landscape
    median. A policy whose optimiser is broken returns its initial uniform
    probabilities and fails this.
    """
    v = _view(n_sites=3, seed=1)
    order = policy.rank(v, seed=0)
    top = v.mean[order[:5]]
    assert top.mean() > np.median(v.mean), f"{policy.name} ranked no better than chance"


def test_gflownet_spreads_its_mass_more_than_eta_zero_does():
    """Sampling proportional to reward is a different objective from maximising it.

    If the GFlowNet collapsed onto the argmax it would be `ExpectedFreeEnergy(0)`
    with extra steps, and H3 would be comparing one method against itself.
    """
    v = _view(n_sites=4, seed=2)
    g = GFlowNet(beta=2.0, steps=250, batch=128).rank(v, seed=0)
    e = ExpectedFreeEnergy(0.0).rank(v)
    assert not np.array_equal(g[:20], e[:20])


def test_the_policies_are_deterministic_given_a_seed():
    v = _view(sd_scale=1.0)
    for p in (PPOEntropy(steps=40, batch=64), GFlowNet(steps=40, batch=64)):
        assert np.array_equal(p.rank(v, seed=3), p.rank(v, seed=3))


def test_site_residues_are_the_action_set_the_policies_search():
    v = _view(n_sites=3)
    res = v.site_residues()
    assert len(res) == 3
    assert all(r == sorted(ALPHABET) for r in res)
