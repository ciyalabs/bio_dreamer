"""Steps 3.3 and 3.4 — chain construction and the no-re-anchoring rule."""

import numpy as np
import pytest
import torch

from biodreamer.world_model import Chain, ResidueWorldModelB, build_chains, one_step, rollout

L, D_IN, D_MODEL = 12, 16, 8


class _Tr:
    """A minimal transition graph: a straight path 0->1->2->3->4."""

    def __init__(self, n=5):
        self.src = np.arange(n - 1)
        self.dst = np.arange(1, n)
        self.position = np.arange(n - 1) % L
        self.aa = (np.arange(n - 1) * 3) % 20


def test_chains_have_exactly_k_real_steps():
    c = build_chains(_Tr(), k=3, max_chains=10, seed=0)
    assert c.k == 3
    assert c.actions.shape[1:] == (3, 2)
    # on a 5-node path only starts 0 and 1 can reach 3 steps
    assert len(c) == 2
    assert set(c.start.tolist()) == {0, 1}
    assert set(c.end.tolist()) == {3, 4}


def test_a_walk_that_dies_early_is_dropped_not_padded():
    """A padded short chain would be reported as a k-step result while containing
    fewer than k real mutations, quietly flattering the error growth curve."""
    c = build_chains(_Tr(n=3), k=5, max_chains=10, seed=0)
    assert len(c) == 0


def test_chain_actions_match_the_edges_walked():
    tr = _Tr()
    c = build_chains(tr, k=2, max_chains=10, seed=0)
    for s, acts in zip(c.start, c.actions):
        for step, (pos, aa) in enumerate(acts):
            e = s + step                      # the straight path makes edge ids explicit
            assert pos == tr.position[e]
            assert aa == tr.aa[e]


def test_k_must_be_positive():
    with pytest.raises(ValueError, match="k must be >= 1"):
        build_chains(_Tr(), k=0)


def _model_and_gather(n_states=5, seed=0):
    torch.manual_seed(seed)
    m = ResidueWorldModelB(d_in=D_IN, d_model=D_MODEL, length=L, hidden=16,
                           d_action=8, max_offset=3, seed=seed)
    table = torch.randn(n_states, L, D_IN, generator=torch.Generator().manual_seed(seed))
    return m, (lambda rows: table[torch.as_tensor(np.asarray(rows))]), table


def test_rollout_is_not_re_anchored_between_steps():
    """The failure this guards: re-encoding the TRUE intermediate at each step measures
    one-step error k times and hides compounding entirely. A model whose step() ignores
    its input would then look identical to one that doesn't."""
    m, gather, _ = _model_and_gather()
    c = build_chains(_Tr(), k=3, max_chains=10, seed=0)
    r = rollout(m, gather, c, torch.device("cpu"))

    # reproduce the roll by hand, feeding the model its own output
    with torch.no_grad():
        h = m.encode(gather(c.start))
        for s in range(c.k):
            h = m.step(h, torch.as_tensor(c.actions[:, s, 0]),
                       torch.as_tensor(c.actions[:, s, 1]))
        expected = (h.flatten(1) - m.encode(gather(c.end)).flatten(1)).pow(2).sum(-1).mean()
    assert r["latent_mse"] == pytest.approx(float(expected), rel=1e-5)


def test_rollout_identity_baseline_is_the_unmoved_start():
    """`latent_vs_identity` must compare against doing nothing for k steps, i.e. h_0
    against h_k -- not against h_{k-1}, which would be a far weaker control."""
    m, gather, _ = _model_and_gather()
    c = build_chains(_Tr(), k=2, max_chains=10, seed=0)
    r = rollout(m, gather, c, torch.device("cpu"))
    with torch.no_grad():
        h0 = m.encode(gather(c.start)).flatten(1)
        hk = m.encode(gather(c.end)).flatten(1)
    assert r["identity_latent_mse"] == pytest.approx(
        float((h0 - hk).pow(2).sum(-1).mean()), rel=1e-5)


def test_one_step_reports_reward_through_the_predicted_latent():
    """Step 3.3's registered question is reward error through the PREDICTED latent
    against the TRUE latent -- not latent error, and not reward from the true latent."""
    m, _, table = _model_and_gather()
    pos = torch.tensor([0, 1, 2])
    aa = torch.tensor([3, 4, 5])
    d = one_step(m, table[:3], table[1:4], pos, aa)
    with torch.no_grad():
        h_t, h_next = m.encode(table[:3]), m.encode(table[1:4])
        expect = (m.predict_reward(m.step(h_t, pos, aa))
                  - m.predict_reward(h_next)).abs().mean()
    assert d["reward_mae_through_predicted"] == pytest.approx(float(expect), rel=1e-5)
    assert d["n"] == 3


def test_a_dynamics_head_that_does_nothing_scores_one_against_identity():
    """Anchors the units of every ratio in this module."""
    m, gather, _ = _model_and_gather()
    for p in m.dynamics[-1].parameters():
        torch.nn.init.zeros_(p)
    c = build_chains(_Tr(), k=3, max_chains=10, seed=0)
    r = rollout(m, gather, c, torch.device("cpu"))
    assert r["latent_vs_identity"] == pytest.approx(1.0, abs=1e-5)
