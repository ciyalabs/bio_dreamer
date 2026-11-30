# Step 6.1 — what the reward model knows about a held-out landscape

Phase 5 registered the prediction that H4 fails, and registered the quantity that
decides it: **the surrogate's Spearman against the truth has to reach about
0.69** at B = 100 for both H4 margins to clear. Phase 5 could only estimate the
requirement, on synthetic Potts draws. This measures the left-hand side, on the real
landscapes, with the real reward model, in the campaign the registered budget rule
defines.

Calibration is measured **before** the trust region, which is the order Phase 5
registered as its recommendation for this step.

## The headline

The surrogate is `gp_structure_kernel` from Step 2.4 — Kermut eq. 4 with the
ProteinMPNN site kernel, the configuration that passed H1 at +0.574 — refitted on the
complete single-mutant scan of each landscape, which is the registered allocation.

| landscape | prior mean | scan | prior alone | **GP on the scan** | order ≥ 3 only | top-23 gain | hit |
|---|---|---:|---:|---:|---:|---:|---:|
| GB1 | MSA Transformer ensemble | 76 | +0.171 | **+0.234** | +0.221 | +0.525 | 0 |
| ParD3 | saprot | 57 | +0.495 | **+0.601** | +0.553 | +1.000 | 1 |
| TEV | saprot | 68 | +0.192 | **+0.214** | +0.190 | +0.435 | 0 |
| TrpB4 | saprot | 76 | +0.213 | **+0.205** | +0.195 | +0.553 | 0 |

Against a requirement of **0.690**.

## How many labels would it take?

This is the question Phase 5 said Phase 6 should spend its effort on. These training
sets draw from order ≤ 2 and are **budget-illegal** at any B this project reports —
no configuration here could be entered into the H4 comparison. They answer a different
question: how far the surrogate is from the accuracy H4 needs, measured in labels.
Scored on order ≥ 3 only, so a training point is never also a test point.

| landscape | n=76 | n=150 | n=300 | n=600 | n=1200 | n=2167 |
|---|---:|---:|---:|---:|---:|---:|
| GB1 | +0.211 | +0.245 | +0.300 | +0.225 | +0.319 | +0.253 |
| ParD3 | +0.769 | +0.836 | +0.837 | +0.852 | +0.864 | +0.864 |
| TEV | +0.166 | +0.193 | +0.211 | +0.208 | +0.206 | +0.205 |
| TrpB4 | +0.202 | +0.178 | +0.223 | +0.228 | +0.230 | +0.238 |

**This is the clearest result in Step 6.1.** The surrogate *can* learn a landscape to
high accuracy — it reaches +0.86 on ParD3 — so neither its capacity nor the fitting
procedure is the limit. On the three landscapes H4 is about it plateaus at roughly a
quarter of that, and more labels do not move it: 28× the registered allocation buys
GB1 +0.042, TEV +0.039 and TrpB4 +0.036. **The one landscape it learns is the
near-additive negative control.** A model that excels precisely where there is no
epistasis to represent, and plateaus wherever there is, is behaving like an additive
model — which is what H4's `correlation_with_additive` clause exists to detect.

**A confound, stated rather than left for a reader to find.** ParD3 is 7,882 variants
and the others are 80,000–150,000, so the same `n` is a much larger *fraction* of
ParD3. That cannot be the whole story: at the registered allocation ParD3 gets 57
labels against GB1's 76 and still scores +0.601 against +0.234, and at n = 76 it scores
+0.769 against GB1's +0.211 — three times the accuracy on a comparable label count. But
the comparison is not clean, and the honest claim is that additivity explains most of
the gap rather than all of it.

**The non-monotonicity is real, not noise in the reporting.** GB1 peaks at n = 1,200
(+0.319) and falls to +0.253 at n = 2,167. The GP's hyperparameters are fitted by
marginal likelihood on a training set that becomes increasingly order-2-dominated while
the test set is order ≥ 3, so more labels can move the fit further from the regime it
is scored on.

## What substituting the prior costs

`f0` was registered as the MSA Transformer ensemble, which exists only for ProteinGym
assays — so TEV and TrpB4 cannot have it, and the masked-marginal prior is substituted
there. GB1 is the one landscape where both can be read, so the penalty is measured
rather than assumed:

| landscape | MSA-T alone | masked-marginal alone | GP w/ MSA-T | GP w/ masked-marginal |
|---|---:|---:|---:|---:|
| GB1 | +0.171 | +0.106 | +0.234 | +0.236 |

## Over-optimism, and whether the uncertainty finds its own mistakes

Offline model-based optimisation's characteristic failure is that the optimiser finds
precisely the points where the surrogate is over-optimistic. The first two columns
measure that directly, on the surrogate's own top 100. The last two ask whether the
posterior sd knows where the errors are — `spearman_top1000` is the one that matters,
because the top of the distribution is the only region a planner visits.

| landscape | over-optimism (top 100) | in posterior sd | 1-sd coverage | z sd | ρ(sd, \|err\|) all | ρ(sd, \|err\|) top 1000 |
|---|---:|---:|---:|---:|---:|---:|
| GB1 | -0.220 | -0.44 | 0.060 | 1.22 | +0.197 | +0.179 |
| ParD3 | +0.530 | +15.48 | 0.046 | 584319.19 | +0.108 | +0.596 |
| TEV | +0.227 | +5.43 | 0.281 | 360984.86 | -0.073 | -0.488 |
| TrpB4 | -0.075 | -0.63 | 0.191 | 0.94 | -0.100 | -0.024 |

A calibrated 1-sd interval contains 0.683 of the truth.

## The trust region, and why its premise is weak here

The registered predicate has three parts. One of them **cannot be built**: no world
model exists for a held-out landscape and none can be trained for one, since every
checkpoint is per-assay and all five landscapes are banned from training. Fitting one
on a landscape's own labels would make it part of the campaign surrogate rather than an
independent check, which is the opposite of what the component is for. `f0` substitutes,
declared as a deviation; the registered predicate is not claimed to have been tested.

Rejection rate at each threshold, with `*` marking a setting that **rejects the global
optimum**. Mutational thresholds are distances; the others are percentiles of the
training points' own values.

| landscape | optimum's distance | mutational (t) | posterior sd (q) | f0 plausibility (q) |
|---|---:|---|---|---|
| GB1 | 3 | 0:100%*, 1:99%*, 2:81%*, 3:0% | 50:100%*, 75:99%*, 90:99%*, 100:98%* | 0:99%*, 10:100%*, 25:100%*, 50:100%* |
| ParD3 | 0 | 0:99%, 1:86%, 2:0%, 3:0% | 50:93%*, 75:93%*, 90:93%, 100:93% | 0:37%, 10:64%, 25:78%, 50:90% |
| TEV | 0 | 0:100%, 1:98%, 2:79%, 3:0% | 50:1%, 75:0%, 90:0%, 100:0% | 0:76%, 10:91%, 25:96%, 50:99%* |
| TrpB4 | 3 | 0:100%*, 1:99%*, 2:81%*, 3:0% | 50:100%*, 75:100%*, 90:100%*, 100:100%* | 0:64%, 10:77%, 25:87%, 50:95% |

Phase 5 registered the expectation that a mutational trust region is close to vacuous
at this shape, because the training set is the complete single-mutant scan and so every
variant sits within Hamming 3 of a training point. That is confirmed — but the data says
something sharper and worse. **On GB1 and TrpB4, the two landscapes where H4's margins
are measurable at all, every component rejects the global optimum at every threshold
short of the one that rejects nothing.** On TEV and ParD3 the optimum survives only
because it *is* a training point: their optima are single mutants sitting at distance 0.

## The ablation

Each predicate against taking the surrogate's top-k outright. `inflation` is predicted
minus true fitness over the picks — the over-optimism the safeguard exists to prevent.

| landscape | predicate | rejected | optimum | gain at B=100 | inflation at B=100 |
|---|---|---:|---|---:|---:|
| GB1 | off | 0.0% | kept | +0.525 | -0.790 |
| GB1 | mutational_only | 81.1% | **REJECTED** | +0.525 | -0.790 |
| GB1 | posterior_sd_only | 98.3% | **REJECTED** | +0.525 | -0.315 |
| GB1 | f0_only | 99.4% | **REJECTED** | +0.525 | +0.246 |
| GB1 | all_three | 99.5% | **REJECTED** | +0.525 | -0.208 |
| ParD3 | off | 0.0% | kept | +1.000 | +0.554 |
| ParD3 | mutational_only | 0.0% | kept | +1.000 | +0.554 |
| ParD3 | posterior_sd_only | 93.1% | kept | +1.000 | +0.185 |
| ParD3 | f0_only | 36.8% | kept | +1.000 | +0.554 |
| ParD3 | all_three | 93.1% | kept | +1.000 | +0.183 |
| TEV | off | 0.0% | kept | +0.435 | +0.240 |
| TEV | mutational_only | 78.5% | kept | +0.435 | +0.240 |
| TEV | posterior_sd_only | 0.1% | kept | +0.435 | +0.240 |
| TEV | f0_only | 75.8% | kept | +0.435 | +0.240 |
| TEV | all_three | 88.1% | kept | +0.435 | +0.240 |
| TrpB4 | off | 0.0% | kept | +0.553 | -0.044 |
| TrpB4 | mutational_only | 81.4% | **REJECTED** | +0.553 | -0.044 |
| TrpB4 | posterior_sd_only | 100.0% | **REJECTED** | +0.397 | -0.010 |
| TrpB4 | f0_only | 64.4% | kept | +0.553 | -0.044 |
| TrpB4 | all_three | 100.0% | **REJECTED** | +0.397 | -0.010 |

**The safeguard does reduce over-optimism, and it costs more than it buys.** On GB1 it
pulls inflation from −0.790 to −0.208 and leaves the gain unchanged at 0.525; on ParD3
from +0.554 to +0.183 with the gain unchanged at 1.000. But on TrpB4 it *lowers* the
gain, 0.553 to 0.397, and on both GB1 and TrpB4 it throws the optimum out of the
candidate set entirely. A trust region that excludes the thing you are searching for is
not a conservative version of the search; it is a different and worse search.

### A leakage bug in the first version of this analysis, and what it faked

The first run set the mutational threshold to **the optimum's own distance from the
training set**. That uses knowledge of where the optimum is, and on a landscape whose
optimum is a single mutant it collapses to "admit only sequences already measured" —
which made the safeguard appear to rescue TEV from a gain of 0.435 to 1.000. It did not;
it was re-reporting the scan. Every threshold above is now fixed from the training points
alone, and the full sweep is reported instead of one point.

## The dead fraction, which the standing rule makes mandatory

A Spearman over a landscape where most values sit on a floor mostly measures the
dead/alive split, not the ranking a planner needs. `PREREGISTRATION.md`: *any
non-additive figure quoted without its dead fraction is inadmissible*. Dead means
fitness below 10% of the wild type, which is the definition behind DATA_REGISTER's
committed "GB1 is 92% dead".

| landscape | dead | ρ overall | ρ among live variants | ρ vs the dead/alive split |
|---|---:|---:|---:|---:|
| GB1 | 92.3% | +0.234 | +0.097 | +0.231 |
| ParD3 | 22.7% | +0.601 | +0.386 | +0.525 |
| TEV | 93.1% | +0.214 | +0.473 | +0.206 |
| TrpB4 | 89.3% | +0.205 | +0.575 | +0.244 |

GB1 is the landscape where this matters most: its headline +0.234 is almost exactly its
dead/alive separation, and among the 7.7% that are alive it ranks at +0.097. On TEV and
TrpB4 the opposite holds — the live-variant ranking is the stronger number.
