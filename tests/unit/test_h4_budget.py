"""The one currency H4 is priced in.

Step 6.3's blocking requirement was that every baseline be priced in the same
units before anything is compared, and the decision that discharged it was that
**B counts every distinct oracle read, with no exemptions**. If the scan were free
for one method and charged to another, H4 would be won or lost by the accounting
rather than by the planning, and nothing downstream would reveal it.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from biodreamer.eval.baselines import BudgetExhausted, CountingOracle
from biodreamer.eval.potts import PottsLandscape


@pytest.fixture(scope="module")
def four_by_twenty():
    """The real H4 shape: 4 sites, 20 residues, 160,000 sequences."""
    return PottsLandscape.random(n_sites=4, n_residues=20, coupling_strength=1.0,
                                 seed=0).to_landscape()


def test_the_scan_costs_exactly_one_plus_nineteen_per_site(four_by_twenty):
    from phase6_h4 import buy_the_scan

    ls = four_by_twenty
    o = CountingOracle(ls)
    buy_the_scan(ls, o)
    assert o.distinct == 1 + 19 * ls.n_sites == 77


def test_at_the_registered_budget_the_scan_leaves_twenty_three_reads(four_by_twenty):
    """B = 100 is the registered decisive budget. 100 - 77 = 23, and that is the
    whole verification allowance a campaign surrogate gets."""
    from phase6_h4 import buy_the_scan

    ls = four_by_twenty
    o = CountingOracle(ls, budget=100)
    buy_the_scan(ls, o)
    spent = o.distinct
    assert spent == 77
    left = 100 - spent
    assert left == 23
    seqs = np.array(ls.sequences())
    extra = seqs[ls.order() > 1][:left]
    for s in extra:
        o(s)
    assert o.distinct == 100
    with pytest.raises(BudgetExhausted):
        for s in seqs:
            o(s)


def test_a_repeat_read_is_free_which_is_why_budget_is_not_a_termination_guarantee(
    four_by_twenty,
):
    """The property that made the first MCTS implementation spin forever.

    `BudgetExhausted` fires on DISTINCT sequences, so re-reading one costs nothing
    and a search that stops proposing new candidates never trips the budget. Pinned
    here because two Phase 5 bugs came from assuming the opposite.
    """
    ls = four_by_twenty
    o = CountingOracle(ls, budget=3)
    wt = ls.wild_type
    for _ in range(1000):
        o(wt)
    assert o.distinct == 1
    assert o.queries == 1000


def test_the_scan_is_charged_to_the_planner_too(four_by_twenty):
    """The asymmetry that would make H4 unfalsifiable in the easy direction.

    Step 1.1 found that holding the planner to 100 calls while the baseline paid
    none would hand H4 a win for free. Every method in `phase6_h4` goes through one
    `CountingOracle`, so this checks the planner branch pays the scan like the rest.
    """
    import inspect

    import phase6_h4

    src = inspect.getsource(phase6_h4.run_method)
    planner_branch = src.split("elif method in PLANNERS:")[1]
    assert "buy_the_scan" in planner_branch.split("else:")[0], (
        "the planner branch must buy the scan through the same oracle as the "
        "baselines, or H4 is priced in two currencies"
    )
