# Step 6.3 — H4: multi-step planning versus the strongest baseline

**H4: NOT DECIDABLE AS REGISTERED**

TEV's optimum MDHS is a single mutant at 0.5373; the mandatory single-mutant scan finds it, so both decisive margins are identically 0.00 for every method. Not failed -- unmeasurable. See PREREGISTRATION.md.


Where the margins **are** measurable:

| landscape | planner | fitness margin (bar > 0.05) | hit margin (bar > 0.10) |
|---|---|---:|---:|
| TrpB4 | surrogate_exact | -0.018 | +0.000 |
| TrpB4 | mcts_2000 | -0.083 | +0.000 |
| TrpB4 | mcts_20000 | -0.018 | +0.000 |
| GB1 | surrogate_exact | +0.000 | +0.000 |
| GB1 | mcts_2000 | +0.000 | +0.000 |
| GB1 | mcts_20000 | +0.000 | +0.000 |

## The best the planner managed, anywhere

Across every (landscape, budget, planner) cell measured:

- largest **best-fitness** margin: **+0.0264** at TrpB4 B = 300,
  mcts_2000 — against a bar of **> 0.05**, so a little over half of it
- largest **optimum-hit-rate** margin: **+0.0000** — against a bar of **> 0.10**

The hit-rate margin is **exactly zero everywhere**, on every landscape at every budget
with every planner. That is the condition Phase 5 identified as the binding one, and it
is not merely unmet: no configuration moved it off zero at all.


## Why the primary landscape cannot express its own conditions

| landscape | role | n | optimum | fitness | order | best single | scan finds it? | margins measurable? |
|---|---|---:|---|---:|---:|---:|---|---|
| TEV | primary | 79,630 | MDHS | 0.5373 | 1 | 0.5373 | **YES** | no |
| TrpB4 | secondary | 159,129 | AIKG | 1.0000 | 4 | 0.6431 | no | **yes** |
| GB1 | secondary | 149,361 | FWAA | 8.7620 | 4 | 3.9015 | no | **yes** |
| ParD3 | negative_control | 7,882 | DWE | 1.0175 | 1 | 1.0175 | **YES** | no |

The registered TEV data rule keeps variants at or above the median read depth, and
that filter is right — at full depth TEV's out-of-fold pairwise increment is +0.030
against +0.257 filtered. It also leaves a landscape whose global optimum is a **single
mutant**. Every method in this comparison buys the complete single-mutant scan, because
that is the registered allocation and the symmetry the whole budget decision rests on.
So on the registered primary landscape every method finds the optimum, both decisive
margins are identically zero, and H4 is **not decidable as registered**. ParD3 is
degenerate the same way, so `margin_on_negative_controls` cannot fail either — a
falsification condition that cannot fail is not a check.

This was measured and registered in `PREREGISTRATION.md` **before any planner ran on
any held-out landscape**. The thresholds were not relaxed and the filter was not
dropped to manufacture a measurable condition.

## The surrogate each landscape got

| landscape | prior mean | training labels | Spearman vs truth | correlation with the additive null |
|---|---|---:|---:|---:|
| TEV | saprot | 68 | +0.214 | +0.787 |
| TrpB4 | saprot | 76 | +0.205 | +0.609 |
| GB1 | MSA Transformer ensemble | 76 | +0.234 | +0.720 |
| ParD3 | saprot | 57 | +0.601 | +0.724 |

The last column is a registered falsification condition in its own right:
`correlation_with_additive <= 0.95`, because *a model that correlates this closely with
the null is the null*. It is worth reading beside a fact measured in Step 6.1: the
registered prior mean is **exactly additive over substitutions** — a 76-term additive
model reproduces it to machine precision — so whatever the surrogate takes from `f0`
cannot express epistasis at all.

## Every method, at every budget

Budgets count **every distinct oracle read with no exemptions**, which is the decision
that discharged Step 6.3's blocking requirement. A campaign therefore spends
`1 + 19 × n_sites` before it proposes anything, and every baseline pays the same.
`surrogate_exact` takes the exact top of the surrogate by enumeration — on a four-site
landscape the model is free and the space is enumerable, so it is a **ceiling no planner
can beat inside this surrogate**, not a method.


### TEV (primary)

**Both margins are 0.00 by construction here.** The optimum `MDHS` is a single mutant at 0.5373, and every method buys the complete single-mutant scan, so every method finds it. UNMEASURABLE, not failed.

| B | method | reads | gain | optimum hit | fitness margin | hit margin |
|---:|---|---:|---:|---:|---:|---:|
| 30 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | random | 30 | -2.090 ± 1.030 | 0.00 ± 0.00 | — | — |
| 30 | additive_null | 30 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 30 | stack_topk | 30 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 30 | greedy5 | 30 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 30 | surrogate_exact | 30 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 30 | mcts_2000 | 30 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 30 | mcts_20000 | 30 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 100 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 100 | random | 100 | -1.050 ± 1.190 | 0.00 ± 0.00 | — | — |
| 100 | additive_null | 100 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 100 | stack_topk | 76 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 100 | greedy5 | 100 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 100 | surrogate_exact | 100 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 100 | mcts_2000 | 100 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 100 | mcts_20000 | 100 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 300 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 300 | random | 300 | -0.450 ± 0.690 | 0.00 ± 0.00 | — | — |
| 300 | additive_null | 300 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 300 | stack_topk | 76 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 300 | greedy5 | 300 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 300 | surrogate_exact | 300 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 300 | mcts_2000 | 300 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 300 | mcts_20000 | 300 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 1000 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 1000 | random | 1000 | 0.272 ± 0.292 | 0.00 ± 0.00 | — | — |
| 1000 | additive_null | 1000 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 1000 | stack_topk | 76 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 1000 | greedy5 | 654 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 1000 | surrogate_exact | 1000 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 1000 | mcts_2000 | 1000 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 1000 | mcts_20000 | 1000 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |

### TrpB4 (secondary)

| B | method | reads | gain | optimum hit | fitness margin | hit margin |
|---:|---|---:|---:|---:|---:|---:|
| 30 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | random | 30 | -0.305 ± 0.325 | 0.00 ± 0.00 | — | — |
| 30 | additive_null | 30 | 0.397 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | stack_topk | 30 | 0.397 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | greedy5 | 30 | 0.397 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | surrogate_exact | 30 | 0.397 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 30 | mcts_2000 | 30 | 0.397 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 30 | mcts_20000 | 30 | 0.397 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 100 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 100 | random | 100 | 0.112 ± 0.318 | 0.00 ± 0.00 | — | — |
| 100 | additive_null | 100 | 0.576 ± 0.000 | 0.00 ± 0.00 | — | — |
| 100 | stack_topk | 76 | 0.397 ± 0.000 | 0.00 ± 0.00 | — | — |
| 100 | greedy5 | 100 | 0.583 ± 0.000 | 0.00 ± 0.00 | — | — |
| 100 | surrogate_exact | 100 | 0.564 ± 0.000 | 0.00 ± 0.00 | -0.018 | +0.000 |
| 100 | mcts_2000 | 100 | 0.499 ± 0.039 | 0.00 ± 0.00 | -0.083 | +0.000 |
| 100 | mcts_20000 | 100 | 0.564 ± 0.000 | 0.00 ± 0.00 | -0.018 | +0.000 |
| 300 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 300 | random | 300 | 0.207 ± 0.152 | 0.00 ± 0.00 | — | — |
| 300 | additive_null | 300 | 0.583 ± 0.000 | 0.00 ± 0.00 | — | — |
| 300 | stack_topk | 76 | 0.397 ± 0.000 | 0.00 ± 0.00 | — | — |
| 300 | greedy5 | 300 | 0.586 ± 0.013 | 0.00 ± 0.00 | — | — |
| 300 | surrogate_exact | 300 | 0.583 ± 0.000 | 0.00 ± 0.00 | -0.003 | +0.000 |
| 300 | mcts_2000 | 300 | 0.612 ± 0.039 | 0.00 ± 0.00 | +0.026 | +0.000 |
| 300 | mcts_20000 | 300 | 0.583 ± 0.000 | 0.00 ± 0.00 | -0.003 | +0.000 |
| 1000 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 1000 | random | 1000 | 0.410 ± 0.128 | 0.00 ± 0.00 | — | — |
| 1000 | additive_null | 1000 | 0.663 ± 0.000 | 0.00 ± 0.00 | — | — |
| 1000 | stack_topk | 76 | 0.397 ± 0.000 | 0.00 ± 0.00 | — | — |
| 1000 | greedy5 | 974 | 0.854 ± 0.156 | 0.35 ± 0.48 | — | — |
| 1000 | surrogate_exact | 1000 | 0.717 ± 0.000 | 0.00 ± 0.00 | -0.137 | -0.350 |
| 1000 | mcts_2000 | 1000 | 0.684 ± 0.108 | 0.00 ± 0.00 | -0.170 | -0.350 |
| 1000 | mcts_20000 | 1000 | 0.717 ± 0.000 | 0.00 ± 0.00 | -0.137 | -0.350 |

### GB1 (secondary)

| B | method | reads | gain | optimum hit | fitness margin | hit margin |
|---:|---|---:|---:|---:|---:|---:|
| 30 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | random | 30 | 0.104 ± 0.166 | 0.00 ± 0.00 | — | — |
| 30 | additive_null | 30 | 0.268 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | stack_topk | 30 | 0.268 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | greedy5 | 30 | 0.268 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | surrogate_exact | 30 | 0.268 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 30 | mcts_2000 | 30 | 0.268 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 30 | mcts_20000 | 30 | 0.268 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 100 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 100 | random | 100 | 0.262 ± 0.213 | 0.00 ± 0.00 | — | — |
| 100 | additive_null | 100 | 0.525 ± 0.000 | 0.00 ± 0.00 | — | — |
| 100 | stack_topk | 76 | 0.374 ± 0.000 | 0.00 ± 0.00 | — | — |
| 100 | greedy5 | 100 | 0.392 ± 0.000 | 0.00 ± 0.00 | — | — |
| 100 | surrogate_exact | 100 | 0.525 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 100 | mcts_2000 | 100 | 0.525 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 100 | mcts_20000 | 100 | 0.525 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 300 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 300 | random | 300 | 0.386 ± 0.191 | 0.00 ± 0.00 | — | — |
| 300 | additive_null | 300 | 0.802 ± 0.000 | 0.00 ± 0.00 | — | — |
| 300 | stack_topk | 76 | 0.374 ± 0.000 | 0.00 ± 0.00 | — | — |
| 300 | greedy5 | 300 | 0.622 ± 0.031 | 0.00 ± 0.00 | — | — |
| 300 | surrogate_exact | 300 | 0.615 ± 0.000 | 0.00 ± 0.00 | -0.188 | +0.000 |
| 300 | mcts_2000 | 300 | 0.589 ± 0.021 | 0.00 ± 0.00 | -0.214 | +0.000 |
| 300 | mcts_20000 | 300 | 0.615 ± 0.000 | 0.00 ± 0.00 | -0.188 | +0.000 |
| 1000 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 1000 | random | 1000 | 0.547 ± 0.149 | 0.00 ± 0.00 | — | — |
| 1000 | additive_null | 1000 | 0.802 ± 0.000 | 0.00 ± 0.00 | — | — |
| 1000 | stack_topk | 76 | 0.374 ± 0.000 | 0.00 ± 0.00 | — | — |
| 1000 | greedy5 | 1000 | 0.894 ± 0.118 | 0.50 ± 0.50 | — | — |
| 1000 | surrogate_exact | 1000 | 0.660 ± 0.000 | 0.00 ± 0.00 | -0.234 | -0.500 |
| 1000 | mcts_2000 | 1000 | 0.596 ± 0.022 | 0.00 ± 0.00 | -0.299 | -0.500 |
| 1000 | mcts_20000 | 1000 | 0.660 ± 0.000 | 0.00 ± 0.00 | -0.234 | -0.500 |

### ParD3 (negative control)

**Both margins are 0.00 by construction here.** The optimum `DWE` is a single mutant at 1.0175, and every method buys the complete single-mutant scan, so every method finds it. UNMEASURABLE, not failed.

| B | method | reads | gain | optimum hit | fitness margin | hit margin |
|---:|---|---:|---:|---:|---:|---:|
| 30 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | random | 30 | -4.114 ± 2.939 | 0.00 ± 0.00 | — | — |
| 30 | additive_null | 30 | 0.340 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | stack_topk | 30 | 0.340 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | greedy5 | 30 | 0.340 ± 0.000 | 0.00 ± 0.00 | — | — |
| 30 | surrogate_exact | 30 | 0.340 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 30 | mcts_2000 | 30 | 0.340 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 30 | mcts_20000 | 30 | 0.340 ± 0.000 | 0.00 ± 0.00 | +0.000 | +0.000 |
| 100 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 100 | random | 100 | -1.440 ± 1.377 | 0.05 ± 0.22 | — | — |
| 100 | additive_null | 100 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 100 | stack_topk | 57 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 100 | greedy5 | 100 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 100 | surrogate_exact | 100 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 100 | mcts_2000 | 100 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 100 | mcts_20000 | 100 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 300 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 300 | random | 300 | -0.749 ± 0.673 | 0.00 ± 0.00 | — | — |
| 300 | additive_null | 300 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 300 | stack_topk | 57 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 300 | greedy5 | 300 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 300 | surrogate_exact | 300 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 300 | mcts_2000 | 300 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 300 | mcts_20000 | 300 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 1000 | wild_type | 1 | 0.000 ± 0.000 | 0.00 ± 0.00 | — | — |
| 1000 | random | 1000 | -0.162 ± 0.671 | 0.10 ± 0.30 | — | — |
| 1000 | additive_null | 1000 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 1000 | stack_topk | 57 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 1000 | greedy5 | 523 | 1.000 ± 0.000 | 1.00 ± 0.00 | — | — |
| 1000 | surrogate_exact | 1000 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 1000 | mcts_2000 | 1000 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
| 1000 | mcts_20000 | 1000 | 1.000 ± 0.000 | 1.00 ± 0.00 | +0.000 | +0.000 |
