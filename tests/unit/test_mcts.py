"""Step 5.1 planner correctness: does it find known optima where they are known?

This is the registered check, and it is the reason Phase 5 exists at all. The
tests below are deliberately of the kind that a *bounded but wrong* planner
fails: each one names a specific sequence the planner must return, or a specific
budget it must not exceed. Earlier in this project a DDPM sampler shipped into a
GPU run behind tests that only asserted its output was finite and did not
explode, so "it produced some sequences and did not crash" is not a test here.
"""

from __future__ import annotations

import time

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
    """Determinism is the requirement; seed-sensitivity is how we know it is wired.

    The second assertion used to compare the top-20 on a 243-sequence space. Once
    the tuned defaults made the search more exploitative (rollout_depth=0), it
    measured most of that space whatever the seed and the top-20 came out
    identical -- so the test failed while nothing was wrong. It now asks the
    question it meant to ask, on a space large enough for the answer to mean
    something: does the seed change WHICH sequences get measured?
    """
    ls = PottsLandscape.random(n_sites=12, n_residues=2, coupling_strength=1.0, seed=4).to_landscape()

    def run(seed):
        o = CountingOracle(ls, budget=100)
        got = MCTSPlanner(max_mutations=12, seed=seed).propose(ls, budget=20, oracle=o)
        return got, set(o.cache)

    a, b, c = run(0), run(0), run(1)
    assert a == b, "same seed must reproduce exactly"
    assert a[1] != c[1], "the seed must change which sequences are measured"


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


def test_a_TIGHT_mutational_cap_terminates_instead_of_spinning():
    """Found by the Phase 5 tuning sweep, which hung on max_mutations=2.

    A node at the depth cap used to be handed an `untried` list that expansion
    then refused to touch, so every iteration descended to a capped node,
    measured nothing new, and the search ran to `max_iterations` -- 200,000
    iterations of string building for a reachable set of 79 sequences.

    The budget cannot catch this: repeat oracle reads are free by design, so a
    search that measures nothing new costs nothing and never raises. The timing
    bound is deliberate -- correctness assertions all passed while it hung.
    """
    ls = PottsLandscape.random(n_sites=12, n_residues=2, coupling_strength=1.0, seed=0).to_landscape()
    reachable = 1 + 12 + 66  # Hamming 0, 1 and 2 on 12 binary sites

    t0 = time.perf_counter()
    oracle = CountingOracle(ls, budget=10_000)
    got = MCTSPlanner(max_mutations=2, rollout_depth=0, seed=0).propose(ls, budget=5, oracle=oracle)
    elapsed = time.perf_counter() - t0

    assert elapsed < 5.0, f"took {elapsed:.1f}s; it used to run to max_iterations"
    assert oracle.distinct <= reachable, (oracle.distinct, reachable)
    wt = ls.wild_type
    for s in got:
        assert sum(a != b for a, b in zip(s, wt)) <= 2, s


def test_every_cap_from_one_to_d_terminates():
    """The spin only showed up at one cap value, so check the whole range."""
    ls = PottsLandscape.random(n_sites=8, n_residues=2, coupling_strength=1.0, seed=1).to_landscape()
    for cap in range(1, 9):
        t0 = time.perf_counter()
        o = CountingOracle(ls, budget=5_000)
        MCTSPlanner(max_mutations=cap, rollout_depth=0, seed=0).propose(ls, budget=1, oracle=o)
        assert time.perf_counter() - t0 < 5.0, cap


def test_a_NON_UNIFORM_alphabet_does_not_burn_the_budget_on_absent_sequences():
    """The defect Step 6.4 exposed: the global alphabet is not the per-site one.

    A landscape whose sites admit different residues has a union alphabet larger
    than any single site's. Expanding over the union proposes sequences the assay
    never measured, and a sequence outside the landscape still costs a distinct
    oracle read, so the budget buys nothing. On a HIS3 hypercube at dimension 9 that
    was 86% of every expansion, and the planner scored a 0.02 optimum hit rate where
    random -- spending the identical budget -- scored 0.47.

    The bar here is deliberately the one that failure violated: with half the space
    in its budget, the planner must not lose to random.
    """
    import numpy as np

    from biodreamer.eval.baselines import CountingOracle, RandomSearch
    from biodreamer.eval.landscape import Landscape

    # 8 sites, two residues each, drawn from a union of 16 distinct letters
    letters = "ABCDEFGHIJKLMNOP"
    pairs = [(letters[2 * i], letters[2 * i + 1]) for i in range(8)]
    rng = np.random.default_rng(0)
    w = rng.normal(size=8)
    seqs, vals = [], []
    for k in range(2 ** 8):
        bits = [(k >> i) & 1 for i in range(8)]
        seqs.append("".join(pairs[i][b] for i, b in enumerate(bits)))
        vals.append(float(sum(w[i] * b for i, b in enumerate(bits))))
    ls = Landscape("nonuniform", np.array([list(s) for s in seqs]),
                   np.array(vals), seqs[0])
    assert len(ls.alphabet) == 16, "the union must be wider than any site"

    B = 2 ** 7
    o = CountingOracle(ls, budget=B)
    MCTSPlanner(seed=0, max_mutations=8).propose(ls, B, o)
    _, mcts_best = o.best()

    ro = CountingOracle(ls, budget=B)
    for s in RandomSearch(seed=0).propose(ls, B):
        ro(s)
    _, rand_best = ro.best()

    assert mcts_best >= rand_best, (
        f"with {B} of {ls.n} reads the planner scored {mcts_best:.3f} against "
        f"random's {rand_best:.3f} -- it is spending the budget on sequences that "
        "are not in the landscape"
    )
