"""Step 5.1 planner correctness: does it find known optima where they are known?

This is the registered check, and it is the reason Phase 5 exists at all. The
tests below are deliberately of the kind that a *bounded but wrong* planner
fails: each one names a specific sequence the planner must return, or a specific
budget it must not exceed. Earlier in this project a DDPM sampler shipped into a
GPU run behind tests that only asserted its output was finite and did not
explode, so "it produced some sequences and did not crash" is not a test here.
"""

from __future__ import annotations

import numpy as np
import pytest

from biodreamer.eval.baselines import BudgetExhausted, CountingOracle, GreedyWalk
from biodreamer.eval.landscape import Landscape
from biodreamer.eval.potts import PottsLandscape
from biodreamer.planning.mcts import MCTSPlanner


def test_it_finds_the_optimum_of_an_additive_landscape():
    ls = Landscape.synthetic_additive(n_sites=4, alphabet="ACDE", seed=0)
    opt_seq, opt = ls.global_optimum()
    oracle = CountingOracle(ls, budget=250)
    got = MCTSPlanner(max_mutations=4, seed=0).propose(ls, budget=5, oracle=oracle)
    assert got[0] == opt_seq, (got[:3], opt_seq)
    assert oracle.cache[got[0]] == pytest.approx(opt)


def test_it_CROSSES_the_valley_that_greedy_cannot():
    """Reciprocal sign epistasis: both single steps are deleterious, the double is best.

    AA = 1.0 (wild type), AB = 0.2, BA = 0.2, BB = 2.0. This is the trap H4 is
    about, so a planner that cannot cross it on four sequences with exact ground
    truth has nothing to say about epistasis.
    """
    ls = Landscape.synthetic_sign_epistasis()

    stuck = GreedyWalk(max_steps=10, restarts=1).propose(ls, budget=10)
    assert stuck[-1] == "AA", "greedy is supposed to be trapped here"

    found = MCTSPlanner(max_mutations=2, seed=0).propose(ls, budget=4)
    assert found[0] == "BB", found


def test_it_never_spends_more_than_the_budget():
    """The whole comparison rests on this number being honest."""
    ls = PottsLandscape.random(n_sites=5, n_residues=4, coupling_strength=1.5, seed=2).to_landscape()
    for b in (1, 5, 20, 100, 400):
        oracle = CountingOracle(ls, budget=b)
        MCTSPlanner(max_mutations=5, seed=0).propose(ls, budget=10, oracle=oracle)
        assert oracle.distinct <= b, (b, oracle.distinct)


def test_a_budget_of_one_buys_only_the_wild_type():
    """A planner that returns more than it measured is reporting fitness it never read."""
    ls = PottsLandscape.random(n_sites=4, n_residues=3, coupling_strength=1.0, seed=0).to_landscape()
    oracle = CountingOracle(ls, budget=1)
    got = MCTSPlanner(seed=0).propose(ls, budget=10, oracle=oracle)
    assert got == [ls.wild_type]


def test_it_only_proposes_sequences_it_actually_measured():
    ls = PottsLandscape.random(n_sites=4, n_residues=4, coupling_strength=1.0, seed=1).to_landscape()
    oracle = CountingOracle(ls, budget=120)
    got = MCTSPlanner(max_mutations=4, seed=0).propose(ls, budget=50, oracle=oracle)
    assert set(got) <= set(oracle.cache)


def test_it_respects_the_mutational_cap():
    """Step 6.1's trust region enforces a mutational budget; the planner must honour it."""
    ls = PottsLandscape.random(n_sites=6, n_residues=3, coupling_strength=1.0, seed=3).to_landscape()
    cap = 2
    oracle = CountingOracle(ls, budget=300)
    got = MCTSPlanner(max_mutations=cap, rollout_depth=3, seed=0).propose(ls, budget=100, oracle=oracle)
    wt = ls.wild_type
    for s in got:
        assert sum(a != b for a, b in zip(s, wt)) <= cap, s


def test_the_same_seed_gives_the_same_search():
    ls = PottsLandscape.random(n_sites=5, n_residues=3, coupling_strength=1.0, seed=4).to_landscape()

    def run(seed):
        o = CountingOracle(ls, budget=150)
        return MCTSPlanner(max_mutations=4, seed=seed).propose(ls, budget=20, oracle=o)

    assert run(0) == run(0)
    assert run(0) != run(1)


def test_more_budget_is_not_worse():
    """The DDPM sampler's bug showed itself as 'more steps is worse'. Same shape of check.

    Search is stochastic, so this is asserted on the mean over seeds rather than
    per run -- but a planner whose expected result degrades with budget is broken,
    and nothing else in this file would notice.
    """
    ls = PottsLandscape.random(n_sites=6, n_residues=3, coupling_strength=1.5, seed=5).to_landscape()
    wt = ls.wild_type_fitness()
    _, opt = ls.global_optimum()

    def mean_gain(b):
        out = []
        for seed in range(6):
            o = CountingOracle(ls, budget=b)
            got = MCTSPlanner(max_mutations=6, seed=seed).propose(ls, budget=1, oracle=o)
            out.append((o.cache[got[0]] - wt) / (opt - wt))
        return float(np.mean(out))

    curve = [mean_gain(b) for b in (20, 60, 200, 600)]
    assert all(b >= a - 1e-9 for a, b in zip(curve, curve[1:])), curve
    assert curve[-1] > curve[0], curve


def test_the_budgeted_oracle_actually_stops_the_caller():
    ls = Landscape.synthetic_additive(n_sites=3, alphabet="AC", seed=0)
    o = CountingOracle(ls, budget=2)
    o("AAA")
    o("CAA")
    with pytest.raises(BudgetExhausted):
        o("ACA")
    # a repeat of something already measured is still free
    assert o("AAA") == pytest.approx(o.cache["AAA"])
