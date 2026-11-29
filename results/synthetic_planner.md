# Phase 5 — Planner validation on synthetic landscapes

**Run:** 2026-11-29/30, local CPU, no rental. Potts landscapes with exact ground truth.
Reproduce with `scripts/phase5_synthetic.py`, `scripts/phase5_tune.py`,
`scripts/phase5_surrogate.py`, `scripts/phase5_surrogate_real_shape.py`,
`scripts/price_baselines.py`.

> **Registered hard rule, unchanged: no biological claim comes out of this phase.** A Potts
> model with Gaussian couplings is not a protein. Everything below is about planners,
> budgets and measurement, and none of it is evidence about proteins.

---

## What this phase found, in order of how much it bears on H4

**1. At the registered decisive budget, H4 needs a better world model than this project
has.** On the real four-site, twenty-residue assay shape, clearing *both* registered H4
margins at B = 100 requires a surrogate with Spearman ≈ **0.70** against the truth. This
project's reward head measures **+0.409** (Step 2.2, our assay list) and **+0.574** (H1 as
measured), against an H1 gate of 0.55. All three are below the requirement — and the
requirement is derived under assumptions that are *generous* to the planner throughout.

**2. At B = 1000 the registered best-fitness margin is unachievable by anything.** Greedy
with 1000 calls already reaches 0.969 of the achievable gain, so the whole remaining
headroom is 0.031 — below the registered `> 0.05`. A perfect model searched perfectly
cannot clear it. B = 1000 is greedy's own operating point, and the requirement to report
there was added to `PREREGISTRATION.md` **before any planner result existed**, explicitly
as the hardest point on the curve.

**3. The planner is correct, and whether it beats greedy is a question about the budget and
the economy rather than about planning.** Where every tree node costs a true measurement,
tuned MCTS loses to greedy by 0.19 at B = 100 — but **overtakes it on optimum hit rate by
B = 400 (0.90 against 0.83) and reaches 1.00 against greedy's saturated 0.83 by B = 800**.
Greedy is cheap and saturates; the planner is expensive and does not. Under the economy H4
actually runs in — search a learned model for free, spend the budget on verification — even
a weak model wins comfortably at every budget tested. Phase 5's first version measured only
the oracle-cost economy at one budget and would have reported "MCTS loses to greedy" as
though it bore on H4. It does not, and stated without the budget it is not even true.

---

## The two economies, which are not the same question

This is the distinction the rest of the document turns on.

| | what the budget limits | what limits the planner |
|---|---|---|
| **oracle-cost** | every search step | the budget |
| **surrogate** (H4's) | only the final proposals | the model's error |

`scripts/phase5_synthetic.py` runs the first. It asks *is tree search better than
hill-climbing per laboratory measurement?* That is a real question and the answer is a clear
no. But H4's planner searches a learned world model, which is free to query, and spends its
B true evaluations only on the candidates it finally proposes. Conflating the two would have
made Phase 5 answer a question nobody asked, confidently.

---

## Experiment A — the ruggedness sweep

d = 12 binary sites, B = 100 (2.4% of a 4096-point space), 10 landscapes × 10 seeds per
point. The x-axis is each landscape's **measured** order-≥2 variance fraction, calibrated
exactly by `PottsLandscape.calibrated_to`, not the coupling knob — see "Why not the knob"
below. Fraction of the achievable gain above the wild type:

| measured epistasis | MCTS (tuned) | greedy ×5 | stack-top-k | additive null | random | margin |
|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 0.776 | 0.998 | 0.327 | **1.000** | 0.804 | −0.224 |
| 0.10 | 0.804 | **1.000** | 0.344 | 0.987 | 0.788 | −0.196 |
| 0.20 | 0.799 | **0.973** | 0.320 | 0.942 | 0.786 | −0.174 |
| 0.30 | 0.776 | **0.967** | 0.308 | 0.858 | 0.787 | −0.191 |
| 0.40 | 0.757 | **0.954** | 0.315 | 0.785 | 0.787 | −0.197 |
| 0.50 | 0.742 | **0.945** | 0.321 | 0.736 | 0.785 | −0.202 |
| 0.60 | 0.729 | **0.934** | 0.327 | 0.694 | 0.783 | −0.206 |
| 0.70 | 0.727 | **0.938** | 0.333 | 0.668 | 0.786 | −0.211 |

Margin sd across landscapes is 0.11–0.14, so a margin of −0.2 is real and not draw noise.

**The instrument checks out.** At measured epistasis 0.00 the additive null scores exactly
1.000 — it must, on an exactly additive landscape — and greedy 0.998. The registered
falsification condition for this sweep was *"a planning margin above +0.02 at epistasis 0.0
means the harness favours the planner and the whole sweep is void."* The margin there is
−0.224. The harness is not tilted toward the planner.

**The margin does not rise with ruggedness.** It is flat at about −0.2 from 0.0 to 0.7.
This was prediction 2 and it is wrong.

**The most interesting row is the additive null's.** It falls 1.000 → 0.668 as epistasis
rises, exactly as a null should, while greedy only falls 0.998 → 0.938. **Hill-climbing stays
near-optimal even when 70% of the fitness variance is epistatic.** That extends Step 1.1's
finding that 26% of dimension-3 hypercubes admit no monotone shortest path while greedy
still solves 99% of them, and it is bad news for any claim of the form "the landscape is
epistatic, therefore greedy fails".

**Hit rates say something the gain column hides.** Over the same sweep (epistasis
0.00 → 0.70): additive null 1.00 → 0.00,
greedy 0.80 → 0.36,
MCTS 0.10 → 0.02,
random 0.06 → 0.03. Epistasis costs greedy
the *exact optimum* far faster than it costs it most of the achievable gain. H4 registers
both metrics; this says the hit rate is the discriminating one.

---

## Experiment B — the horizon sweep

Epistasis fixed at 0.30, B = 100, caps at d.

| d | space | MCTS (tuned) | greedy ×5 | additive | random | margin |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 16 | 1.000 | 1.000 | 1.000 | 1.000 | +0.000 |
| 6 | 64 | 1.000 | 0.999 | 1.000 | 1.000 | +0.000 |
| 8 | 256 | 0.996 | 0.998 | 0.981 | 0.932 | -0.002 |
| 10 | 1024 | 0.871 | 0.988 | 0.958 | 0.886 | -0.117 |
| 12 | 4096 | 0.776 | 0.967 | 0.858 | 0.787 | -0.191 |
| 14 | 16384 | 0.608 | 0.941 | 0.879 | 0.731 | -0.333 |
| 16 | 65536 | 0.557 | 0.873 | 0.768 | 0.659 | -0.317 |

At d = 4 and d = 6 the budget of 100 exceeds or nearly exceeds the entire space (16 and 64
sequences), so every method finds the optimum and the margin is zero by construction. Those
two rows measure nothing. That was prediction 4, and recording it in advance is the only
reason they are not being reported as a two-point tie.

---

## Experiment C — planner correctness

The registered Step 5.1 check: *does it find known optima where they are known?*

**It crosses the valley.** On reciprocal sign epistasis (AA = 1.0 wild type, AB = BA = 0.2,
BB = 2.0) greedy terminates at AA and MCTS returns BB. This is the trap H4 is about, and a
planner that cannot cross it on four sequences with exact ground truth would have nothing to
say about epistasis.

**Its hit rate rises monotonically with budget** (d = 10, epistasis 0.3), which is the shape
of check that exposed the DDPM sampler in Phase 4:

| budget | 25 | 50 | 100 | 200 | 400 | 800 |
|---|---:|---:|---:|---:|---:|---:|
| MCTS hit | 0.00 | 0.02 | 0.18 | 0.43 | 0.90 | 1.00 |
| greedy hit | 0.00 | 0.11 | 0.62 | 0.83 | 0.83 | 0.83 |
| MCTS gain | 0.632 | 0.763 | 0.871 | 0.961 | 0.997 | 1.000 |
| greedy gain | 0.723 | 0.923 | 0.988 | 0.998 | 0.998 | 0.998 |

So the planner works. It is simply expensive per unit of information under this economy, and
greedy is extremely cheap.

**It overtakes greedy, just not at B = 100.** On optimum hit rate the tuned planner passes
greedy at B = 400 (0.90 against 0.83) and stays ahead, because greedy's
hit rate saturates at 0.83 while the planner's keeps climbing. The statement "MCTS loses to
greedy" is therefore true only in the small-budget regime that H4 registers, and the first
draft of this document's headline overstated it by leaving the budget out.

---

## Planner tuning, done here and frozen

Tuning on the landscapes a planner is judged on is how a negative result gets argued away.
Phase 5 is the one place where the choice is legitimate: these landscapes are synthetic,
never reported as a result, and TEV/GB1/TrpB4 are untouched. Grid 6 × 4 × 3, 100 runs per
cell, d = 12, epistasis 0.3, B = 100.

**Chosen and frozen: `c_puct = 0.25`, `rollout_depth = 0`.** Grid spread 0.263, so this is
not a detail.

Both choices follow from the budget, not from search theory. A rollout of depth *k* costs
*k* extra true reads per iteration — this implementation evaluated every step of the walk
rather than only its endpoint — so depth 2 tripled the price of an iteration to buy a random
triple mutant. Moving that budget to tree nodes took the result from 0.640 to **0.776**.
`c_puct = 0.25`, far below the conventional 1.4, is the same arithmetic: 100 reads over 4096
sequences does not pay for breadth.

`max_mutations` is a ceiling, not a knob: at a cap of 2 **every one** of the 24
(c_puct, rollout) cells returns exactly 0.5123, because the reachable set is smaller than the
budget and the search exhausts it. Caps of 4 and 12 are indistinguishable (0.7748, 0.7757).

The tuned planner still loses to greedy under the oracle-cost economy — 0.776 against 0.967
— and that is now a *tuned* planner losing, which is the only version of the statement worth
making.

---

## The surrogate economy — what H4 actually turns on

Here the planner searches a surrogate of known accuracy for free and spends its B true
evaluations only on the top-B it proposes. **Search error is removed deliberately**: the
planner takes the exact top-B by enumeration, which is perfect planning inside an imperfect
model. Every number below is therefore an **upper bound** on what any search algorithm could
achieve with a model that good, this project's MCTS included. If the bound is under greedy,
no amount of planner engineering rescues H4 at that accuracy.

The surrogate's error is a **fixed random field**, not fresh noise per call: a model is
wrong the same way each time it is asked, and resampling per query would let averaging wash
the error out and quietly flatter the planner.

### At the real assay shape — 4 sites × 20 residues, 160,000 sequences

This is TEV's, GB1's and TrpB4's shape. It matters that it is not the binary one: a greedy
step on 12 binary sites costs 12 calls, but **a greedy step here costs 76**, so B = 100 buys
greedy exactly one step. These draws have additive R² = 0.523, so 47.7% of the variance is
epistatic. Baselines, hard-stopped at B:

| B | greedy ×5 | stack-top-k | additive null | best baseline |
|---:|---:|---:|---:|---:|
| 30 | 0.354 | 0.354 | 0.354 | 0.354 |
| 100 | **0.580** | 0.456 | 0.456 | 0.580 |
| 300 | **0.829** | 0.456 | — | 0.829 |
| 1000 | **0.969** (hit 0.33) | 0.456 | — | 0.969 |

At B = 100, against the best baseline (uniform error model):

| surrogate Spearman | gain | hit | fitness margin | hit margin | over-optimism |
|---:|---:|---:|---:|---:|---:|
| 1.000 | 1.000 | 1.00 | +0.420 | +1.000 | 0.00 σ |
| 0.967 | 1.000 | 1.00 | +0.420 | +1.000 | 0.22 σ |
| 0.886 | 0.992 | 0.83 | +0.412 | +0.833 | 0.79 σ |
| **0.691** | 0.956 | 0.33 | +0.376 | **+0.333** | 2.52 σ |
| 0.431 | 0.818 | 0.00 | +0.238 | **+0.000** | 6.26 σ |
| 0.233 | 0.737 | 0.00 | +0.157 | **+0.000** | 13.68 σ |

### The number H4 turns on

Weakest surrogate (lowest Spearman) clearing each registered H4 margin —
`best_fitness_margin > 0.05` and `optimum_hit_rate_margin > 0.10`. **H4 requires both.**

| B | error model | fitness margin | hit margin | **both** |
|---:|---|---:|---:|---:|
| 30 | uniform | 0.233 | 0.886 | **0.886** |
| 30 | distance | 0.245 | 0.708 | **0.708** |
| 100 | uniform | 0.233 | 0.691 | **0.691** |
| 100 | distance | 0.245 | 0.708 | **0.708** |
| 300 | uniform | 0.691 | 0.691 | **0.691** |
| 300 | distance | 0.450 | 0.708 | **0.708** |
| 1000 | uniform | **NEVER** | 0.691 | **NEVER** |
| 1000 | distance | **NEVER** | 0.708 | **NEVER** |

Three things to take from this table.

**The hit-rate margin is the binding constraint, not the fitness margin.** At B = 100 the
fitness margin clears at Spearman 0.233; the hit-rate margin needs 0.691. A write-up
reporting only the fitness margin would make H4 look three times easier than it is.

**The two registered margins disagree about which budget is favourable.** The fitness margin
shrinks as the budget grows and greedy saturates; the hit-rate margin does not, because
greedy's hit rate saturates much lower than its best-fitness fraction. At B = 1000, H4 would
*pass* on hit rate and *fail* on best fitness. Requiring both, as registered, is what makes
that visible.

**At B = 1000 nothing clears the fitness margin.** Greedy reaches 0.969, so the entire
remaining headroom is 0.031 against a bar of 0.05. This is a property of the threshold and
the budget interacting, not of any planner, and it is the direct consequence of the
reporting requirement added at B = 1000 before any of this was measured.

### Against this project's own reward head

| source | Spearman | clears both margins at B = 100? |
|---|---:|---|
| Step 2.2, reward head on our assay list | +0.409 | **no** (0.691 needed) |
| H1 registered gate | 0.550 | **no** |
| H1 as measured | +0.574 | **no** |

**This is a registered prediction that H4 will fail**, made before the held-out landscapes
are touched, under assumptions that are generous to the planner at every step: perfect
search, a model that is equally accurate everywhere, and a shape where greedy is already
crippled to one step. The honest reading is that H4's hit-rate condition is out of reach for
a reward model of the accuracy this project has demonstrated.

The comparison is indicative rather than exact: the Spearman here is computed over all
160,000 sequences of a synthetic landscape, while the project's figures are over an assay's
measured variants. Those are different populations.

---

## Robustness: the requirement at the ruggedness the real landscapes actually have

The number above — Spearman ≈ 0.70 at B = 100 — was measured on Potts draws whose
non-additive variance fraction happened to be 0.477. Step 1.1 has already measured the real
ones, and **every one of them is more epistatic than that**:

| landscape | non-additive variance | real best baseline at B = 100 | synthetic at the same ε | greedy ×5 (real) |
|---|---:|---:|---:|---|
| TrpB4 | 0.743 | 0.583 | 0.627 | 0.40 at 1096 calls |
| GB1 | 0.806 | 0.802 | 0.628 | 0.70 at 1266 calls |
| TEV | 0.952 | 0.124 | 0.617 | 0.00 at 895 calls |

More epistasis weakens greedy, which *lowers* the bar the planner has to clear — so a
requirement derived at 0.477 overstates how hard H4 is. Repeating the measurement with the
draws calibrated to each measured fraction (24 seeds, B = 100):

| calibrated to | ε | 6 seeds | 24 seeds |
|---|---:|---:|---:|
| synthetic_default | 0.477 | 0.690 | **0.690** |
| TrpB4 | 0.743 | 0.690 | **0.690** |
| GB1 | 0.806 | 0.431 | **0.430** |
| TEV | 0.952 | 0.690 | **0.690** |

**A precision caveat first.** The noise grid is coarse, so "0.690" means *0.690 clears the
threshold and 0.430 does not*. The true requirement is an interval, not a point: it lies in
(0.43, 0.69] where the table says 0.690, and in (0.23, 0.43] where it says 0.430.

**The requirement barely moves with ruggedness.** Three of the four levels give 0.690 and
GB1 gives 0.430 -- but that gap is *one seed wide*. At Spearman 0.430 the optimum hit rate
is 0.125 at GB1's ruggedness and 0.083 at TEV's, against a threshold of 0.10, and one seed
in 24 is 0.042. The honest reading is a requirement of about 0.69 with a borderline region
near 0.43, not a trend; I had expected more epistasis to lower the bar noticeably and it
does not.

Why it is so flat is worth stating. The binding constraint is rank fidelity at the very top
of the distribution -- getting one specific sequence, the global optimum, into a top-100 list
drawn from 160,000 -- and raising the epistatic variance fraction from 0.48 to 0.95 does not
change that much. Ruggedness governs how hard the landscape is to *climb*, which is what
hurts greedy; it does not govern how hard the optimum is to *rank*, which is what the
surrogate has to do.

At TEV's measured ruggedness, 24 seeds:

| surrogate Spearman | gain | optimum hit rate | fitness margin | hit margin |
|---:|---:|---:|---:|---:|
| 1.000 | 1.000 | 1.00 | +0.383 | +1.000 |
| 0.967 | 1.000 | 1.00 | +0.383 | +1.000 |
| 0.885 | 0.995 | 0.88 | +0.378 | +0.875 |
| 0.690 | 0.972 | 0.42 | +0.355 | +0.417 |
| 0.430 | 0.860 | 0.08 | +0.243 | +0.083 |
| 0.232 | 0.712 | 0.04 | +0.095 | +0.042 |
| 0.118 | 0.652 | 0.00 | +0.035 | +0.000 |

### The 6-seed version could not resolve its own threshold — and my guess about it was wrong

The first run used 6 seeds. An optimum hit rate over 6 landscapes moves in steps of
1/6 = 0.167, against a registered threshold of **0.10**, so the measurement could not resolve
its own bar. That is the same defect class as Phase 4's `candidate_diversity_ratio`, and it
was caught here before it decided anything.

**But the specific suspicion was wrong.** I expected GB1's outlying 0.431 to be a one-seed
artefact that would disappear at 24 seeds. It did not: the 24-seed run returns 0.430 for GB1
as well. The power problem was real and the inference I drew from it was not — GB1's lower
requirement is a genuine, if borderline, feature of that ruggedness. Recorded because
"underpowered" is an argument about what a measurement *cannot* show, and I used it to
predict what this one *would* show.

### A limitation that matters most for the primary landscape

Matching the variance decomposition does **not** match the landscape. The table above shows
a synthetic draw reproducing TrpB4's real baseline closely (0.627 against 0.583), GB1's
poorly (0.628 against 0.802), and **TEV's not at all (0.617 against 0.124)**. TEV is the
registered primary. Its real baselines are far weaker than any synthetic draw here produces,
because a third of its variance is read noise, only 0.42% of its variants beat the wild type,
and its optimum sits at 1.40 against a wild type of 0.414 — a fitness distribution a Gaussian
Potts draw does not reproduce.

Which way this cuts depends on the margin. The **fitness** margin is much *easier* on real
TEV than the synthetic estimate suggests, because the baseline to beat is 0.124 rather than
0.644. The **hit-rate** margin is unaffected: every real baseline has a hit rate of 0.00 at
B = 100, so the condition reduces to the planner hitting the optimum in more than one run in
ten, exactly as on the synthetic draws. Since the hit-rate margin is the binding one, the
headline requirement survives — but it should be read as indicative for TEV specifically,
not as a calibrated number.

### Three ways this bound is generous to the planner

Each one means the real requirement is *higher* than 0.70, not lower.

1. **Perfect search.** The planner takes the exact top-B of the surrogate by enumeration. A
   real planner adds search error on top of model error.
2. **Uniform error.** The surrogate is equally accurate everywhere, including far from any
   training data. The distance-weighted variant barely differs here only because a four-site
   landscape has no "far" to speak of — 81% of it sits at the maximum Hamming distance.
3. **Unstructured error.** Gaussian noise added to the truth is the most benign error a model
   can have. A real model is wrong *systematically*: it misses whole directions, so its top
   100 can be wrong in a correlated way that noise of the same Spearman would not produce.

---

## Over-optimism, and what it says about the trust region

Step 6.1's premise is that the optimiser finds precisely the points where the surrogate is
over-confident. Measured directly — what the model promised on its own top-B picks, minus
what they delivered, in units of the landscape's fitness sd, at B = 100:

| Spearman | 1.000 | 0.886 | 0.691 | 0.431 | 0.233 |
|---|---:|---:|---:|---:|---:|
| over-optimism | 0.00 σ | 0.79 σ | 2.52 σ | 6.26 σ | 13.68 σ |

It grows faster than the accuracy falls. At the accuracy this project's reward head has, a
top-B selection would over-promise by something like 6 σ. That is the quantitative case for
Step 6.1, and it was not previously in hand.

**But the trust region will help less here than the argument suggests, and that is worth
saying now.** The distance-dependent error model — sd growing with Hamming distance from the
wild type — is barely distinguishable from the uniform one in every table above. The reason
is structural: on a four-site landscape, 81% of all sequences sit at Hamming 4, the maximum.
**There is no "far from the training data" on a four-site landscape.** A mutational trust
region is a strong instrument on full-length design and a weak one here, and Step 6.1 should
be written up with that in mind rather than inheriting an argument from a setting that does
not apply.

---

## Why the x-axis is not the coupling knob

`coupling_strength` does not control ruggedness tightly enough to plot against: at a fixed
knob the realised order-≥2 variance fraction has sd 0.11–0.14 across seeds, **at every
dimension from 4 to 10**. My first explanation was that d = 4 has only six coupling blocks;
the measurement said otherwise, since the spread is just as wide at d = 10, so it is the
normalisation and not the pair count. `PottsLandscape.calibrated_to` rescales each draw to
hit a target fraction exactly, and that measured fraction is the x-axis everywhere above.
`test_ONE_DRAW_is_a_bad_measure_of_ruggedness_AT_EVERY_DIMENSION` pins it, because the
tempting shortcut — one landscape per knob setting, knob on the x-axis — produces a scatter
that looks like a finding and is mostly draw noise.

---

## The recorded predictions, scored

| # | prediction | outcome |
|---|---|---|
| 1 | margin ≤ +0.02 at epistasis 0.0, else the sweep is void | **right.** −0.224. The instrument is not tilted toward the planner |
| 2 | the margin rises with measured epistasis | **WRONG.** Flat at ≈ −0.2 across 0.0–0.7 |
| 3 | margin at epistasis 0.5 is positive but small (0.02–0.10) | **WRONG.** −0.202 |
| 4 | margin ≈ 0 at d = 4 and d = 6, because the budget exceeds the space | **right.** +0.000 at both |
| 5 | margin peaks at intermediate d and falls by d = 16 | **WRONG.** It never peaks: 0.000, 0.000, −0.002, −0.117, −0.191, −0.333, −0.317. Falling throughout, and never positive. The slight recovery at d = 16 is not a peak |
| 6 | MCTS crosses the valley; its hit rate is monotone in budget | **right.** Returns BB; 0.00 → 0.53 |

**Three of six, and all three wrong predictions were in the planner's favour.** That is the
same pattern as Phase 4, where the score was two of six with every wrong prediction
favouring the component I had built. Recording it twice makes it a tendency rather than an
accident.

---

## Defects found in this project's own code during Phase 5

All three were found before any result rested on them.

1. **MCTS never terminated without a budget.** Because repeat oracle reads are free by
   design, `BudgetExhausted` is not a termination guarantee: on a landscape small enough to
   exhaust, the search measured everything and then spun forever re-reading the cache.
2. **MCTS spun at tight mutational caps.** A node at the depth cap was handed an `untried`
   list that expansion then refused to touch, because the guard tested the *parent's* depth.
   Measured on d = 8: 3.3–7.4 s instead of 0.01 s, and for caps 4–7 the search silently never
   reached the last 1–14 sequences *inside its own cap*. The regression test is a **timing**
   assertion, deliberately — every correctness assertion in the file passed while it hung.
   Verified to fail on the reintroduced bug.
3. **The SLIP loader had every convention wrong.** It guessed keys `h`/`J` (the file has
   `bias`, `weight`, `query_seq`), guessed axis order `(i,j,a,b)` (it is `(i,a,j,b)`), and
   missed that Mogwai stores logits so both arrays are negated. All three are stated plainly
   in `potts_model.load_from_mogwai_npz`, which is in this repository and which I had not
   read. Any one would have produced a landscape that is finite, plausible, and not the model
   in the file. It is now checked against SLIP's own energy function on all 125 sequences of
   their fixture.

Defects 1 and 2 share a root cause with the Phase 4 DDPM sampler: a test that the output is
finite and bounded cannot detect a component that is wrong in a bounded way.

---

## Two registered deviations

**Gaussian couplings, not SLIP's alignment-fit couplings.** Step 5.1 registers SLIP
(Apache-2.0, cloned to `data/raw/slip`), whose Potts couplings are fit to real Pfam
alignments. Those five parameter files are **not in this repository** and fetching them is a
download that has not been made. `PottsLandscape.from_slip_npz` reads that exact format and
is tested against SLIP's own fixture, so the substitution is one argument. The deviation
costs the *realism* of the coupling structure and costs nothing in exactness, control of
ruggedness, or knowledge of the optimum — the three properties Phase 5 depends on.

**A binary alphabet for the sweeps.** This buys an exact ruggedness measurement:
`walsh_variance_by_order` diagonalises a complete 2^d landscape with no fitting and no
regularisation. It costs the twenty-letter regime, which is why the H4-relevant
measurements are run at 4 × 20 instead.

---

## What this phase does and does not license

**Establishes.** The oracle-budget accounting for Phase 6 (`results/oracle_budget.json`).
That MCTS as implemented is correct and, once tuned, loses to greedy by 0.19 when every
search step costs a true measurement. That under H4's actual economy the binding constraint
is the world model's rank correlation, not the planner. A quantitative accuracy requirement
for H4 at each budget, and the finding that its best-fitness margin is unachievable at
B = 1000.

**Does not establish.** Anything about proteins. Anything about flow matching or about
World Model A, which failed in Phase 4 for unrelated reasons. That MCTS is the best planner
available — only that it is the one this project registered, tuned honestly, and measured.
That the Spearman thresholds transfer numerically to TEV, GB1 or TrpB4: they are measured on
synthetic Potts draws at 47.7% epistatic variance and over a different population of
sequences than the project's reported correlations.

**Recommended consequence for Phase 6.** The registered H4 thresholds stand. But the
measurement above says the decisive quantity is reward-model accuracy, not planner design,
so Step 6.1's effort is better spent on the surrogate's calibration than on its trust
region — whose premise, on a four-site landscape, is weak for the structural reason given
above.
