"""Monte Carlo tree search over substitutions — the planner Step 5.1 validates.

Phase 5 asks one question of this file: *does the planner work at all?* Not
whether planning beats greedy on real data, which is H4 and is not decided here.
A planner that cannot find a planted optimum on a landscape with exact ground
truth and free queries has a bug, and finding that out on synthetic data is the
entire reason Phase 5 comes before Phase 6.

The search is plain UCT. A node is a sequence; an action is one substitution; the
tree is rooted at the wild type and capped at `max_mutations` substitutions deep,
which is the mutational budget a trust region will later enforce (Step 6.1).
Every true-fitness read goes through the shared oracle, so the planner is priced
in the same currency as `GreedyWalk` and the additive null -- see
`results/oracle_budget.json` and the Step 6.3 decision it settles.

**Two things that are easy to get wrong and are tested rather than assumed.**

UCT's exploration term assumes values in a bounded range, and fitness is not
bounded. Values are therefore normalised by the running min and max the search
has actually seen, so `c_puct` means the same thing on a landscape scaled in
kcal/mol as on one scaled in log-enrichment. Without it `c_puct` silently becomes
a function of the units.

A tree search that revisits a sequence must not pay for it twice. The oracle
caches, so revisits are free, and a budget counts *distinct* sequences. This is
what makes "B = 100" a statement about laboratory cost rather than about CPU.

That second property has a sharp edge, and it bit: because cache hits are free,
`BudgetExhausted` is *not* a termination guarantee. On a landscape small enough
to exhaust -- the four-sequence sign-epistasis trap, say -- the search measures
everything there is, then spins forever re-reading the cache for free. The loop
therefore also stops when it has measured every sequence inside the mutational
cap, and `max_iterations` is a backstop under both.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from ..eval.baselines import BudgetExhausted, Oracle
from ..eval.landscape import Landscape


@dataclass
class _Node:
    seq: str
    depth: int
    parent: "_Node | None" = None
    children: dict[str, "_Node"] = field(default_factory=dict)
    untried: list[str] = field(default_factory=list)
    visits: int = 0
    total: float = 0.0

    @property
    def mean(self) -> float:
        return self.total / self.visits if self.visits else 0.0


@dataclass
class MCTSPlanner:
    """UCT over single substitutions, under a hard budget of distinct oracle calls.

    `propose` matches the baseline interface in `biodreamer.eval.baselines`, so
    the planner drops into the same harness without a special case.
    """

    # Chosen by `scripts/phase5_tune.py` on synthetic Potts landscapes and FROZEN
    # for Phase 6. Phase 5 is the only place this project may tune a planner: the
    # landscapes here are synthetic and never reported as a result, while TEV,
    # GB1 and TrpB4 are held out for H4. Grid: c_puct x rollout_depth x
    # max_mutations, 6 x 4 x 3, 100 runs per cell, d = 12, epistasis 0.3, B = 100.
    #
    # `rollout_depth = 0` won by a wide margin and the reason is the budget. A
    # rollout of depth k costs k extra TRUE fitness reads per iteration, and this
    # implementation evaluated every step of the walk rather than only its
    # endpoint, so depth 2 tripled the price of an iteration to buy a random
    # triple mutant. Spending that budget on tree nodes instead moved the result
    # from 0.640 to 0.776. `c_puct = 0.25` -- much less exploration than the
    # usual 1.4 -- follows from the same arithmetic: 100 reads over a 4096-point
    # space does not pay for breadth.
    #
    # The grid spread was 0.263, so these are not cosmetic choices. The tuned
    # planner still loses to greedy under this economy (0.776 against 0.967);
    # see results/synthetic_planner.md for why that is a statement about the
    # economy rather than about planning.
    max_mutations: int = 4
    c_puct: float = 0.25
    rollout_depth: int = 0
    seed: int = 0
    max_iterations: int = 200_000

    def propose(
        self,
        landscape: Landscape,
        budget: int,
        oracle: Oracle | None = None,
    ) -> list[str]:
        idx = landscape.index()
        if oracle is None:
            oracle = lambda s: idx.get(s, float("-inf"))  # noqa: E731

        rng = np.random.default_rng(self.seed)
        wt = landscape.wild_type
        n_sites = landscape.n_sites
        # PER-SITE residue sets, not the landscape's global alphabet. The global
        # alphabet is the union over sites, which is the same thing only when every
        # site admits every residue. On a HIS3 hypercube each site admits exactly two
        # residues while the union runs to eight, so expanding over the union
        # proposed 63 single mutants where 9 exist -- and because a sequence outside
        # the landscape still costs a distinct oracle read, 86% of the budget bought
        # nothing. Measured at dimension 9 with 256 of 512 reads: gain 0.358 against
        # random's 0.834 and an optimum hit rate of 0.02 against 0.47. A planner
        # losing to random while spending the same budget is the signature.
        site_alphabet = [
            sorted(set(landscape.variants[:, i].tolist())) for i in range(n_sites)
        ]

        measured: dict[str, float] = {}
        lo = math.inf
        hi = -math.inf

        def evaluate(seq: str) -> float:
            """One true-fitness read. Raises BudgetExhausted when the budget is spent."""
            nonlocal lo, hi
            v = oracle(seq)
            if not np.isfinite(v):
                # Outside the measured landscape: treat as the worst seen rather
                # than as -inf, which would poison the running normalisation.
                return lo if math.isfinite(lo) else 0.0
            measured[seq] = v
            lo, hi = min(lo, v), max(hi, v)
            return v

        def norm(v: float) -> float:
            if hi <= lo:
                return 0.5
            return (v - lo) / (hi - lo)

        def mutations(seq: str) -> list[str]:
            """Single substitutions that EXIST in this landscape.

            Filtered against the index as well as the per-site sets: a site list can
            admit a residue combination the assay never measured, and proposing one
            spends a read to learn nothing.
            """
            out = []
            for i in range(n_sites):
                for a in site_alphabet[i]:
                    if a != seq[i]:
                        cand = seq[:i] + a + seq[i + 1 :]
                        if cand in idx:
                            out.append(cand)
            return out

        def hamming(seq: str) -> int:
            return sum(1 for a, b in zip(seq, wt) if a != b)

        # How many distinct sequences exist inside the mutational cap. Once the
        # search has measured them all there is nothing left to buy, and because
        # repeat reads are free the budget would never stop it.
        #
        # Counted from the landscape rather than from a combinatorial formula. The
        # formula `C(n,d) * (|A|-1)^d` is right only for a complete landscape over a
        # uniform alphabet; on anything else it overcounts, and an overcounted
        # `reachable` is a termination guard that never fires.
        reachable = int((landscape.order() <= self.max_mutations).sum())

        root = _Node(wt, 0)
        root.untried = mutations(wt)
        rng.shuffle(root.untried)

        # A second, blunter guard. The two conditions above -- budget spent, and
        # everything reachable measured -- are the ones that should fire. This
        # one catches whatever else leaves the search unable to buy anything
        # new, rather than letting it burn `max_iterations` to find out.
        stalled = 0

        try:
            evaluate(wt)
            for _ in range(self.max_iterations):
                if len(measured) >= reachable or stalled >= 2_000:
                    break
                before = len(measured)
                node = root

                # --- selection: descend fully expanded nodes by UCT ---
                while not node.untried and node.children:
                    log_n = math.log(max(node.visits, 1))
                    node = max(
                        node.children.values(),
                        key=lambda c: norm(c.mean)
                        + self.c_puct * math.sqrt(log_n / c.visits)
                        if c.visits
                        else math.inf,
                    )

                # --- expansion ---
                if node.untried:
                    seq = node.untried.pop()
                    child = _Node(seq, node.depth + 1, parent=node)
                    # A node at the depth cap gets NO untried list. Giving it one
                    # that expansion then refuses to touch is what made a
                    # max_mutations=2 search spin: every iteration descended to a
                    # capped node, expanded nothing, measured nothing new, and
                    # ran to max_iterations. The guard belongs on the child's
                    # own depth, not on the parent's.
                    if child.depth < self.max_mutations:
                        child.untried = [
                            s for s in mutations(seq) if hamming(s) <= self.max_mutations
                        ]
                        rng.shuffle(child.untried)
                    node.children[seq] = child
                    node = child

                # --- simulation: a short random walk inside the mutational cap ---
                cur, value = node.seq, evaluate(node.seq)
                for _ in range(self.rollout_depth):
                    cand = [s for s in mutations(cur) if hamming(s) <= self.max_mutations]
                    if not cand:
                        break
                    cur = cand[int(rng.integers(len(cand)))]
                    value = max(value, evaluate(cur))

                # --- backup ---
                walk: _Node | None = node
                while walk is not None:
                    walk.visits += 1
                    walk.total += value
                    walk = walk.parent

                stalled = stalled + 1 if len(measured) == before else 0

        except BudgetExhausted:
            pass

        ranked = sorted(measured, key=lambda s: measured[s], reverse=True)
        return ranked[:budget] if budget > 0 else ranked
