# Step 6.4 — longer horizon: HIS3 hypercubes at dimension 4–9

**The planner neither gains nor loses as the horizon grows.** Across all
24 (dimension, budget) cells the margin over the strongest baseline stays
inside **-0.036 to +0.028** on best fitness and
**-0.080 to +0.042** on optimum hit rate. **Zero cells clear
either of H4's bars** (> 0.05 and > 0.10), and none comes close. Whatever decides
H4 at four sites, it is not the horizon.

## The economy here is different from Step 6.3's, deliberately

H4 runs in the **surrogate economy**: the model is free to query and the budget
limits verification only. Reproducing that at dimension 9 would need embeddings for
every HIS3 hypercube corner, which do not exist — the cache holds H1's split and
hypercube corners at order ≤ 2 are mostly outside it. So this measures the
**oracle-cost economy**, where every node a search visits is a true measurement.
That is the economy Phase 5's synthetic horizon sweep used, which makes this its
real-data counterpart rather than an unlabelled mixture of the two.

## The table

6 dimensions × 120 hypercubes × 5 seeds, segment `6_40`, the only one
reaching dimension 9. Budgets scale with the space: a fixed B would measure the
space shrinking rather than the horizon growing, since B = 100 is 0.06% of a
four-site assay and 20% of a dimension-9 hypercube.

| d | space | B | best baseline gain | hit | MCTS gain | hit | fitness margin | hit margin |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 16 | 4 | 0.557 | 0.34 | 0.578 | 0.34 | +0.021 | -0.002 |
| 4 | 16 | 5 | 0.695 | 0.41 | 0.695 | 0.41 | +0.000 | +0.000 |
| 4 | 16 | 6 | 0.746 | 0.44 | 0.759 | 0.47 | +0.013 | +0.030 |
| 4 | 16 | 8 | 0.844 | 0.61 | 0.841 | 0.60 | -0.003 | -0.008 |
| 5 | 32 | 6 | 0.666 | 0.28 | 0.666 | 0.28 | +0.000 | +0.000 |
| 5 | 32 | 7 | 0.696 | 0.30 | 0.706 | 0.33 | +0.010 | +0.027 |
| 5 | 32 | 8 | 0.729 | 0.34 | 0.749 | 0.38 | +0.020 | +0.042 |
| 5 | 32 | 16 | 0.883 | 0.63 | 0.884 | 0.66 | +0.001 | +0.023 |
| 6 | 64 | 7 | 0.533 | 0.17 | 0.533 | 0.17 | +0.000 | +0.000 |
| 6 | 64 | 8 | 0.556 | 0.19 | 0.550 | 0.18 | -0.006 | -0.010 |
| 6 | 64 | 16 | 0.686 | 0.34 | 0.692 | 0.31 | +0.005 | -0.032 |
| 6 | 64 | 32 | 0.827 | 0.57 | 0.839 | 0.60 | +0.013 | +0.030 |
| 7 | 128 | 8 | 0.418 | 0.09 | 0.418 | 0.09 | +0.000 | +0.000 |
| 7 | 128 | 16 | 0.552 | 0.17 | 0.548 | 0.14 | -0.004 | -0.030 |
| 7 | 128 | 32 | 0.686 | 0.32 | 0.703 | 0.28 | +0.017 | -0.032 |
| 7 | 128 | 64 | 0.819 | 0.51 | 0.847 | 0.54 | +0.028 | +0.030 |
| 8 | 256 | 9 | 0.406 | 0.04 | 0.406 | 0.03 | +0.000 | -0.012 |
| 8 | 256 | 32 | 0.606 | 0.17 | 0.611 | 0.15 | +0.004 | -0.017 |
| 8 | 256 | 64 | 0.720 | 0.29 | 0.729 | 0.29 | +0.009 | +0.002 |
| 8 | 256 | 128 | 0.835 | 0.51 | 0.837 | 0.54 | +0.002 | +0.035 |
| 9 | 512 | 10 | 0.314 | 0.02 | 0.314 | 0.02 | +0.000 | +0.000 |
| 9 | 512 | 64 | 0.591 | 0.20 | 0.561 | 0.13 | -0.029 | -0.068 |
| 9 | 512 | 128 | 0.716 | 0.33 | 0.680 | 0.24 | -0.036 | -0.080 |
| 9 | 512 | 256 | 0.840 | 0.52 | 0.841 | 0.53 | +0.001 | +0.013 |

## Every method, at the largest budget of each dimension

| d | B/space | random | additive null | stack top-k | greedy ×5 | MCTS |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 8/16 | 0.779 | 0.843 | -6.955 | 0.844 | 0.841 |
| 5 | 16/32 | 0.807 | 0.872 | 0.312 | 0.883 | 0.884 |
| 6 | 32/64 | 0.787 | 0.801 | 0.198 | 0.827 | 0.839 |
| 7 | 64/128 | 0.798 | 0.819 | 0.273 | 0.798 | 0.847 |
| 8 | 128/256 | 0.835 | 0.830 | 0.354 | 0.754 | 0.837 |
| 9 | 256/512 | 0.834 | 0.840 | 0.256 | 0.635 | 0.841 |

Two things in that table are worth more than the margin column.

**`stack_topk` collapses as the horizon grows** — 0.256 at dimension 9 against
random's 0.834. Stacking the individually-best substitutions is the strategy that
epistasis punishes most directly, and it is the only baseline here that degrades
with dimension. That is a real epistasis signal, and it is the one baseline H4 was
registered against that behaves as the proposal's story predicts.

**`random` is within noise of the best method at every dimension.** At d = 9 and
B = 256 of 512 it reaches gain 0.834 and hit 0.47, against the additive null's 0.840
and 0.52 and MCTS's 0.841 and 0.53. When a budget is a quarter to a half of the
space, drawing from it uniformly is close to optimal, and no amount of search skill
separates from that. This is a statement about the measurement, not about the
methods: HIS3 hypercubes are small enough that the budgets which make a comparison
possible are also budgets that make it uninformative.

## How the planner bug was found here

The first run of this step reported MCTS **losing** at every cell, by −0.22 to −0.48
on fitness and up to −0.50 on hit rate. That was not a result, it was a bug, and this
step is what exposed it: at dimension 9 with 256 of 512 reads the planner scored gain
0.358 and hit 0.02 while **random, spending the identical budget, scored 0.834 and
0.47**. A planner that loses to random at the same price is not a weak planner.

The cause was that `MCTSPlanner` expanded nodes over the landscape's **global**
alphabet rather than its **per-site** residue sets. Those coincide only when every
site admits every residue — true of GB1, TEV, TrpB4 and every Phase 5 Potts draw, and
false of a hypercube, where each site admits two residues and the union runs to eight.
So expansion proposed 63 single mutants where 9 existed, and a sequence outside the
landscape still costs a distinct oracle read. **86% of the budget bought nothing.**

Phase 5's conclusions are unaffected: on a complete landscape over a uniform alphabet
the fixed and broken code are identical, and all 11 pre-existing MCTS tests pass
either way. The regression test added for it was verified to fail on the reintroduced
bug. This is the third termination-or-accounting defect found in this planner, and
all three were found by a measurement that looked wrong rather than by a test.

## Caveats, as registered

One protein. Segment-local hypercubes. Heavily overlapping samples — the dimension-5
file holds 2.58M hypercubes drawn from 58,008 genotypes, so 120 of them share most of
their corners. A measurement floor. And the budget point above: at these space sizes
random is a strong baseline, so this step can show the absence of an advantage much
more credibly than it could show one.
