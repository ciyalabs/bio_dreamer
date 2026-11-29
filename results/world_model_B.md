# Phase 3 — World Model B

Two runs are recorded here. The **per-residue** run below is Step 3.1 as registered. The
**pooled** run further down was a pipeline validation on a state the plan reserves for the
reward head; it is kept because its numbers were published and because the contrast
between the two is itself a result.

---

# Part 1 — Steps 3.1/3.2 on the per-residue state

**Run:** 2026-11-28, rented A40, `planning` instance, frozen `SaProt_650M_AF2`.
Reproduce with `bash scripts/phase3_full_pod.sh`.

## The coverage gap is closed by construction

A transition's structure depends only on an assay's mutant strings, so
`transition_index(assay, present=None)` names every variant that participates without
consulting any cache. Encoding exactly that set gives 100% transition coverage rather than
inheriting the H1 split's gaps:

| assay | usable transitions, pooled cache | usable transitions, per-residue cache |
|---|---:|---:|
| `D7PM05_CLYGR` | 55 | **20,513** |
| `Q6WV12_9MAXI` | 92 | **34,111** |
| `Q8WTC7_9CNID` | 741 | **34,533** |
| `GFP_AEQVI` | 3,769 | **29,074** |
| `CAPSD_AAV2S` | 20,142 | **45,848** |
| `PHOT_CHLRE` | 1,231,742 (capped) | 1,231,742 |
| `GCN4_YEAST` | 144 | 144 — a real property of the assay, not a cache gap |

**Two different quantities are now reported separately**, because conflating them makes a
complete cache look starved. On `D7PM05` the per-residue cache holds **49% of the assay's
variants** and **100% of its formable transitions** — it stores only transition endpoints,
which is the point. The old single `coverage` field reported the first and was read as the
second.

## A scaling bug, found by the gate and kept on the record

The per-residue port summed the dynamics loss over `L x d_model`; the pooled model sums
over `d_model`. That made the dynamics term **235x heavier** than every other loss on
`D7PM05` (735x on `CAPSD`), and the cheapest way to minimise a dominating dynamics loss is
to flatten its target — so the model collapsed the latent deliberately.

| `rank_preserved_vs_input`, D7PM05 | |
|---|---:|
| summed over `L x d_model` (wrong) | **0.025** |
| summed over `d_model`, per row (matches the pooled convention) | **≈0.15** |

Diagnosed against the pooled model's convention, not against which version scored better.

## What the objective actually demands, and why remedy 1 cannot help

On the corrected baseline, every auxiliary task is solved almost immediately:

| signal | value | |
|---|---:|---|
| inverse-dynamics position top-1 | **1.000** | from epoch 1 |
| masked-token loss (remedy 1) | 0.19 → **0.0000** | by epoch 1 |
| reward MSE, standardised target | **0.98** | never moves |

The frozen encoder's rows already carry residue identity and position at 0.999 top-1
(Step 1.4), so **any readout of what is already linearly present is free** and supplies no
sustained gradient. The objective therefore demands roughly twenty directions of a latent
whose input carries 57–69.

> An earlier version of this argument claimed a token loss would force high rank because
> `L x 20` identities cannot come from a low-rank latent. **That was wrong and is
> withdrawn**: the token head is a single `Linear(d_model, 20)` *shared across rows*, so
> each row need only encode its own identity — about twenty directions in total. The
> measurement settled it before the arms finished.

**This generalises to the rest of the ladder**: no auxiliary *reconstruction* task can hold
this representation up. Only a rung that changes what the dynamics loss does to its target
can.

## The registered design does not bound the latent's scale, and is unstable because of it

**One baseline run blew up. A second run with identical settings did not.** Both are
reported, because the difference between them is the finding.

| `D7PM05`, baseline | epoch 8 | 10 | 11 | 13 | 19 |
|---|---:|---:|---:|---:|---:|
| run A — dynamics loss | 9.5 | 65.5 | **197.1** | 106.0 | *killed* |
| run A — one-step ÷ identity | 0.030 | 0.067 | **0.995** | 0.991 | *killed* |
| run B — dynamics loss | 0.83 | 0.88 | 1.03 | 1.65 | 8.86 |
| run B — one-step ÷ identity | — | — | — | — | **0.017** |

In run A the trained model became **no better than predicting that nothing changed**,
having been 33x better three epochs earlier. In run B, same hyperparameters and same seed,
nothing of the sort happened. So the honest claim is **instability, not divergence**: the
failure is reachable, not inevitable, and a single run cannot tell you which you have.

*An earlier version of this section presented run A's table alone and said the baseline
"diverges". That overstated one run as the behaviour of the design; corrected above.*

The mechanism that makes the failure reachable is specific and is pinned by a unit test. The inverse head and the token head
are cross-entropies on logits read linearly off the latent, so **scaling the latent up
sharpens the softmax and lowers both losses** without learning anything. SIGReg cannot
oppose this: it divides by one shared `hc.std()` before its normality test, so it is
**scale-invariant by construction** — correct for a test of distributional shape, and
useless against norm growth. Nothing else in the registered design bounds the norm.

`--latent-norm` (a LayerNorm on the adapter output) removes that degenerate direction. It
is **not** part of the registered architecture and is reported as a deviation, not folded
in silently. It is also the single most effective change tried — see the ladder table
below — which is consistent with the mechanism but does not prove it: a LayerNorm also
conditions optimisation in ways unrelated to the scale argument.

*Also worth knowing when reading these logs:* `SIGReg.forward` redraws its random
projections on every call, so the logged `sigreg_stat` is a single noisy draw — repeated
draws on one fixed latent span 0.0025–0.0032, about ±25%.

## The remedy ladder, run in its registered order

All arms: `D7PM05_CLYGR`, 20 epochs, 20,513 transitions at 100% retention, seed 0,
everything else identical. The gate is `rank_preserved_vs_input` **mean ≥ 0.7, min ≥ 0.5**.

| arm | rung | final preserved | best epoch | one-step ÷ identity | final dyn | SIGReg |
|---|---|---:|---:|---:|---:|---:|
| baseline (as registered) | — | 0.117 | 0.158 | 0.017 | 8.86 | 0.198 |
| masked token, mutated site | **remedy 1** | **0.050** | 0.186 | 0.013 | 16.86 | 0.284 |
| masked token, all residues | remedy 1, strengthened | **0.047** | 0.170 | 0.043 | 26.22 | 0.239 |
| EMA target, decay 0.996 | **remedy 2** | 0.132 | 0.143 | 0.028 | **0.42** | 0.117 |
| action-contrastive | **remedy 3** | **0.022** | 0.138 | **0.992** | 37.48 | — |
| latent LayerNorm | *not a rung — deviation* | 0.237 | **0.505** | 0.053 | 0.27 | **0.076** |
| contrastive + LayerNorm | remedy 3 + deviation | **0.250** | 0.463 | **0.822** | **0.09** | — |

**Remedy 1 fails, and makes the representation worse.** Both arms land at ~0.05 against
the baseline's 0.117 — less than half. The reason is the one measured above: the token
loss is at 0.0000 by epoch 1, so it contributes no gradient while its head still consumes
capacity.

**Remedy 2 fails the gate but fixes the instability.** The EMA target barely moves rank
(0.132 against 0.117) and does not approach 0.7. What it does do is make the dynamics loss
monotone and small — 521 → 0.42 over twenty epochs, against a baseline that wanders between
0.8 and 39 and, in one run, to 197. That is worth having and is a genuine result about the
registered no-EMA choice, but it is not what the gate asks.

**The largest single effect is a change that is not on the ladder at all.** A LayerNorm on
the latent doubles rank preservation and gives both the lowest dynamics loss and the most
Gaussian latent. It is a deviation from the registered architecture and is reported as
one; it does not clear the gate either.

**Remedy 3 fails, and the two arms explain each other.** On its own the contrastive term
never leaves chance — its loss sits at **3.47**, and `log(32) = 3.466` is exactly the value
a model gets for being unable to tell any action from any other. Nothing is learned and
one-step accuracy ends at **0.992**, i.e. no better than predicting no change. Add the
LayerNorm and the same term is *solved* (0.038) and rank preservation reaches the highest
value seen anywhere, **0.250** — but one-step accuracy is **0.822**, so the model bought
action-discriminability by giving up prediction. That is a real trade-off, not a win:
Step 3.3 cares about the prediction.

**The registered ladder is exhausted and the gate still fails.** Best of any registered
rung: **0.132** (remedy 2). Best of anything at all, deviations included: **0.250**,
against a threshold of **0.7**. No configuration gets within a factor of two.

| | best `rank_preserved_vs_input` |
|---|---:|
| registered architecture | 0.117 |
| best registered remedy (EMA) | 0.132 |
| best including non-registered deviations | 0.250 |
| **required** | **0.70** |

Two of the rungs made the representation *worse* than doing nothing, and one of the two
that helped is not a rung at all.

## The full seven-assay run: the gate FAILS, and the registered baseline collapses

**Run:** 2026-11-28/29, RunPod A40, `planning` instance, one uncapped encode per assay,
20 epochs, seed 0. Two configurations trained and evaluated on the *same* cache: the
chosen one (`--latent-norm`) and the **registered baseline** (no LayerNorm).
`GCN4_YEAST_Staller_2018` was skipped at 144 transitions, below `--min-transitions`;
six assays were evaluated. The gate is `rank_preserved_vs_input` **mean ≥ 0.7, min ≥ 0.5**.

| assay | transitions | L | input rank | latent rank | **preserved** | baseline latent rank | baseline preserved |
|---|---:|---:|---:|---:|---:|---:|---:|
| CAPSD | 45,848 | 735 | 66.4 | 29.5 | **0.444** | 1.0 | 0.015 |
| D7PM05 | 20,513 | 235 | 60.2 | 16.8 | **0.279** | 9.2 | 0.153 |
| GFP | 29,074 | 238 | 58.6 | 18.4 | **0.313** | 5.3 | 0.090 |
| PHOT | 60,000 | 118 | 90.2 | 36.8 | **0.408** | 10.6 | 0.118 |
| Q6WV12 | 34,111 | 222 | 53.8 | 20.2 | **0.375** | 3.3 | 0.061 |
| Q8WTC7 | 34,533 | 238 | 56.8 | 17.2 | **0.302** | 1.5 | 0.026 |
| **mean** | | | | | **0.354** | | 0.077 |
| **min** | | | | | **0.279** | | 0.015 |
| **required** | | | | | **mean ≥ 0.70, min ≥ 0.50** | | |

**Verdict: Step 3.2 FAILS.** 0.354 against 0.70 on the mean and 0.279 against 0.50 on the
minimum. Not one assay clears even the *minimum* threshold. The superseded criterion
(`latent_effective_rank_ratio ≥ 0.5`) fails too, at 0.090.

Three things the seven-assay run says that the single-assay ladder could not.

**1. D7PM05 is the worst assay, not a representative one.** The ladder was run entirely on
D7PM05 and read 0.237 there; across six assays the same configuration averages **0.354**,
and CAPSD reaches 0.444. This does not change the verdict — 0.354 is still half of 0.70 —
but every number in the ladder table above understates the configuration by roughly a
third, and that should be read with the ladder, not after it.

**2. The registered baseline does not merely score lower; on two assays it collapses to a
line.** CAPSD's baseline latent has an effective rank of **1.0** against an input rank of
66.4, and Q8WTC7's is **1.5**. Mean preserved is 0.077 — a factor of 4.6 below the chosen
configuration, and below the chosen configuration's *worst* assay by a factor of 3.6. The
registered architecture is not a working control on this data.

**3. The baseline's apparently better one-step accuracy is an artefact of that collapse.**

| assay | one-step ÷ identity | baseline | corr(pred, true) | baseline | inverse aa top-1 | baseline |
|---|---:|---:|---:|---:|---:|---:|
| CAPSD | 0.176 | 1.000 | 0.992 | 0.000 | 0.992 | 0.094 |
| D7PM05 | 0.083 | 0.009 | 0.980 | 0.994 | 1.000 | 1.000 |
| GFP | 0.096 | 0.016 | 0.986 | 0.000 | 0.996 | 1.000 |
| PHOT | 0.037 | 0.205 | 0.998 | 0.980 | 1.000 | 0.973 |
| Q6WV12 | 0.069 | 0.025 | 0.988 | 0.000 | 0.996 | 0.996 |
| Q8WTC7 | 0.076 | 0.060 | 0.978 | 0.000 | 1.000 | 0.949 |

On four assays the baseline predicts the next latent *better* than the chosen
configuration — and on three of those four (GFP, Q6WV12, Q8WTC7) its jointly-trained
reward head has gone **constant**: `reward_mae_identity` is exactly 0.0, or 1e-10 on GFP,
and the correlation between predicted and true reward is 0.000. A constant head means the
reward MSE term was abandoned outright. A near-constant latent is trivially easy to step
forward, so on those assays the baseline wins the one-step metric by having nothing left
to predict. On CAPSD it does not even manage that: the latent diverges to a scale of 1e12,
one-step error equals the identity baseline exactly (1.000), and the inverse head recovers
the substituted amino acid at **0.094** — chance is 0.05.

**The one honest point against the LayerNorm is D7PM05**, where the baseline reaches 0.009
one-step with a working reward head (corr 0.994) against the chosen configuration's 0.083.
That is a real nine-fold advantage on the one assay where both configurations train
stably, and it is the same trade the ladder found: the LayerNorm buys rank at some cost in
one-step fit. Across six assays the trade is worth making — mean one-step 0.089 against
0.219, mean preserved 0.354 against 0.077 — but it is a trade, not a free lunch.

**Status of the deviation.** `--latent-norm` is *not* a rung on the registered remedy
ladder. It was selected on D7PM05 before the seven-assay run, and the seven-assay run is
the first evidence that it is load-bearing rather than merely better: without it the
registered architecture fails to train a usable reward head on four of six planning
assays. That is an argument for amending the architecture, and it is recorded here as a
deviation awaiting the owner's decision — not as a pass.

## Where the rank actually dies, and what that says about the gate

`scripts/where_rank_dies.py` pushes real per-residue rows from the positional cache
through the trained adapters one stage at a time. It retrains nothing — this is a
question about the map, answerable from the checkpoints a finished run already leaves
behind.

| stage | D7PM05 | GFP | Q6WV12 | CAPSD |
|---|---:|---:|---:|---:|
| input rows (1280-d) | 68.5 | 58.7 | 60.5 | 42.6 |
| **untrained** after `Linear 1280→512` | 0.853 | 0.865 | 0.868 | 0.883 |
| **untrained** after GELU | 0.857 | 0.867 | 0.875 | 0.888 |
| **untrained** after `Linear 512→256` | 0.704 | 0.721 | 0.738 | 0.778 |
| **untrained** after LayerNorm | **0.711** | **0.732** | **0.746** | **0.790** |
| trained `--latent-norm`, final | 0.228 | 0.243 | 0.288 | 0.414 |
| trained registered baseline, final | 0.120 | 0.101 | 0.076 | 0.024 |

Three things fall out, and the first two change how the failure should be read.

**1. The architecture clears the gate at initialisation and training destroys it.** A
randomly initialised adapter preserves **0.71–0.79**, which is at or above the 0.70 bar.
Nothing about the state format, the encoder, or the 256-dimensional bottleneck prevents a
pass. What fails is the optimisation.

**2. The 0.70 threshold is therefore well calibrated, and my earlier calibration argument
is withdrawn.** Part 1 above records a case that the bar was set too high for the
per-residue state, derived from pooled input ranks. It is wrong in the direction that
favoured me. A random projection of this exact data reaches 0.71–0.79, so 0.70 is close
to "do not lose more structure than a random projection would" — a reasonable thing to
ask of an adapter whose job is to carry the state forward. The FAIL stands unqualified.

**3. The damage is inside the two `Linear` layers; GELU is not the culprit.** On D7PM05
the first linear takes 68.5 → 29.0 and the second takes 46.2 → 13.1, while the GELU
between them *raises* rank 29.0 → 46.2. Gradient descent is driving those two matrices
towards low-rank maps, and the LayerNorm deviation recovers part of what the second one
throws away (13.1 → 15.6) without addressing the cause.

**A consequence worth stating plainly: the gate as registered is one-sided.** An untrained
adapter — a model that has learned nothing at all — scores 0.75 and would pass. A rank
number on its own can be manufactured; it certifies that structure survived, not that
anything was learned. The gate has therefore been **strengthened** (plan.yaml, 2026-11-29,
before the arms below were run) with two clauses requiring the model to beat "predict no
change" by a factor of four, calibrated on numbers already in hand so that the change can
only make the gate harder.

## The fix arms: no arm passes, and the trade-off they expose

`scripts/phase3_fix_arms.sh` ran five configurations on two assays, 20 epochs each, on one
A40 in 2 h 51 m. The arms, the selection rule and per-arm predictions were registered in
`PREREGISTRATION.md` before the run. Reward loss is the training objective's reward term,
included because it is the one readout here that is about the model's *use* rather than
its geometry.

| arm | adapter | recon | rank mean | rank min | 1step mean | 1step max | reward loss |
|---|---|---:|---:|---:|---:|---:|---:|
| `lnorm` (control) | free | 0 | 0.248 | 0.236 | 0.070 | 0.093 | **0.695** |
| `recon` | free | 1.0 | 0.294 | 0.280 | 0.080 | 0.084 | 0.821 |
| `orth` | orthogonal | 0 | 0.539 | 0.511 | 0.227 | 0.243 | 0.920 |
| `orth_recon` | orthogonal | 1.0 | 0.611 | 0.580 | 0.252 | 0.285 | 0.929 |
| `frozen` (control) | held at init | 0 | **0.748** | 0.745 | 0.435 | 0.460 | 0.849 |

Gate: rank mean ≥ 0.70 **and** min ≥ 0.50, **and** one-step mean ≤ 0.25 **and** max ≤ 0.50.
**No arm passes.** By the registered selection rule, Step 3.2 stays a FAIL and nothing is
adopted.

**Two of the three predictions were wrong.** `recon` was predicted to pass at ≥ 0.70 and
reached 0.294. `orth` was predicted to fail below 0.5 and came second at 0.539, the only
arm satisfying both one-step clauses. Only the `frozen` prediction held (0.748 rank,
failing one-step at 0.435), and `frozen` is the control. The predictions came from a toy
whose target was rank-1 — a case where preserving the input's *subspace* and preserving
its *spectrum* are the same act. On real rows they are not, which is the whole finding
below.

**Sorted by rank, the one-step error rises monotonically with no exceptions** across five
configurations and two assays: 0.248 → 0.070, 0.294 → 0.080, 0.539 → 0.227, 0.611 →
0.252, 0.748 → 0.435. The reward loss moves the same way, and is *best at the lowest
rank*. The gate asks for rank ≥ 0.70 together with one-step ≤ 0.25; that point sits above
the measured frontier. Every configuration that bought rank paid for it in exactly the
capability the world model exists to provide.

This is a different objection from the calibration argument withdrawn above, and the
distinction is load-bearing. Withdrawn was the claim that **0.70 is unreachable** —
`frozen` reaches 0.748, so that claim was wrong and stays withdrawn. What the frontier
adds is that 0.70 **is** reachable and that reaching it costs six times the one-step
error. Reachable-but-anticorrelated is a separate finding resting on evidence that did
not exist when the earlier claim was made.

One arm also carries an independent readout. `recon` trains a decoder from the 256-d
latent back to the 1280-d input row, and it reaches **R² 0.97 on D7PM05 and 0.95 on
GFP** — while `rank_preserved_vs_input` reads 0.280 and 0.308 for the same checkpoints.
A latent that reconstructs its input to R² 0.97 has not thrown the input away. That is
the observation the next section tests properly.

## Trying to replace the metric — and the control that killed the replacement

The frontier above raises a question it cannot settle. `rank_preserved_vs_input` is built
on effective rank, `exp(entropy of the normalised eigenspectrum)`, which measures how
*flat* a spectrum is. A linear map can keep every direction and still sharpen the
spectrum, and that would read as collapse. So the metric might be reading the wrong
property, and the `recon` arm's R² 0.97 is exactly what that would look like.

`scripts/collapse_probe.py` tests it directly, with no retraining: the held-out R² of a
**linear** decoder from the trained latent back to the 1280-d input row, on real rows from
the positional cache, plus `pc_recovery`, the fraction of the input's leading principal
components recovered at R² ≥ 0.5.

Because this would have been the **second** time Step 3.2's metric changed after Step 3.2
failed — the first was 2026-11-28, denominator `d_model` → input rank — the probe was
registered with the condition that would discard it, before it was run: *admissible only
if it FAILS the runs already known to have collapsed.*

| registered baseline | latent eff. rank | preserved | decode R² | PC recovery | probe says |
|---|---:|---:|---:|---:|---|
| CAPSD — diverged to ~1e12 | 1.00 | 0.023 | 0.673 | 0.488 | collapsed ✓ |
| Q8WTC7 — constant reward head | **1.47** | 0.027 | **0.892** | **1.000** | healthy ✗ |
| Q6WV12 — constant reward head | 4.6 | 0.076 | 0.883 | 0.967 | healthy ✗ |
| GFP — constant reward head | 6.0 | 0.101 | 0.870 | 1.000 | healthy ✗ |
| D7PM05 — the one honest baseline | 8.2 | 0.120 | 0.826 | 0.623 | mixed |
| PHOT | 5.9 | 0.259 | 0.979 | 1.000 | healthy |

**Four of the six baselines pass the probe, and `decode_r2` spans 0.673–0.979 across all
22 checkpoints — it barely separates anything.** A latent whose effective rank is **1.47**
of an input's 55.1 reconstructs that 1280-d input at R² 0.892 and returns every leading
principal component. The probe is therefore **discarded** under its own registered
condition, and no replacement metric is proposed.

The reason is structural, and it argues *against* the change the probe was written to
justify. Least squares is **scale-blind**: a direction carrying 1e-6 of the variance is
decoded as well as one carrying half, because the decoder simply multiplies by a large
number. Effective rank weights directions *by variance* — which is what a downstream head
trained on finite data actually experiences. So the registered metric is the better
instrument, and the attempt to replace it has produced an argument for keeping it.

`tests/unit/test_collapse_probe.py` pins this as a measured negative result rather than
a note: a synthetic latent at effective-rank ratio **0.025** decodes at **R² 1.000** with
every PC recovered, and the blindness only breaks when the surviving directions are pushed
to 1e-5, where float32 storage finally loses them. A detector whose sensitivity is set by
the storage format is not a detector.

One bug was caught here by that test file rather than by a run looking wrong: a fully
collapsed latent centres to all-zeros, so a ridge defined purely relative to the latent's
own scale is itself zero and the solve raises `LinAlgError` — on precisely the CAPSD
checkpoint the probe exists to judge. An absolute floor of 1e-12 sends that case to
`w = 0`, R² = 0, which is the truth rather than a crash.

### Step 3.2, final

**FAIL**, under the metric as registered, with no replacement and no remedy. Three
attempts were made to change that — five architecture arms, a metric replacement, and the
LayerNorm deviation before them — and all three are recorded as failures. The per-residue
latent compresses the state far harder than the design intended (effective rank 12.8–17.6
against inputs of 22.7–68.5), the compression is real rather than an artefact of the
measure, and the frontier says it is *what makes the model accurate*. Steps 3.3 and 3.4
pass on their own direct evidence, which is a separate claim from this one.

---

# Part 2 — Steps 3.1–3.2 on the POOLED state (superseded pipeline validation)

**Run:** 2026-11-28, local GTX 1650, `planning` instance, 20 epochs.
Reproduce with `python -I scripts/train_wm_b.py --epochs 20`.

---

## The gate, as registered: FAIL

`latent_effective_rank_ratio` **+0.022** against the registered **≥ 0.50**.

**No threshold has been edited and the remedy ladder has not been applied.** The reason
for both is below, and it is not "the number is close".

### Every loss-based signal said the opposite

On `PHOT_CHLRE_Chen_2023`, over the same run that produced the 0.022:

| signal | value | reads as |
|---|---:|---|
| inverse-dynamics position top-1 | **1.000** | perfect |
| dynamics loss, epoch 0 → 19 | 0.99 → 0.073 | learning |
| one-step error ÷ identity baseline | **0.022** | 45× better than "nothing changed" |
| latent effective rank | **7.3 of 256** | collapsed |

Had Phase 3 been gated on training curves it would have passed without a second look.
This is exactly the case Step 3.2 was written for, and the reason the gate is on the
representation rather than the objective: **a collapsed model has a low prediction loss**,
because predicting a nearly-constant target is easy.

---

## Why the remedy ladder is the wrong response

The registered remedies — a masked-token loss, an EMA target, AC-MTM — all treat
*training* pathologies. Before reaching for them, the input was measured:

| | effective rank | of |
|---|---:|---:|
| frozen encoder states, `PHOT_CHLRE` | **6.6** | 1280 |
| frozen encoder states, `CAPSD_AAV2S` | 14.8 | 1280 |
| frozen encoder states, `GFP_AEQVI` | 21.8 | 1280 |
| world-model latent, `PHOT_CHLRE` | 7.3 | 256 |

**The input is already collapsed, and the adapter is not what collapsed it.** Every
variant of one protein is a near-identical sequence, so the frozen encoder places the
whole assay in a thin shell around the wild type — on PHOT the mean deviation is 13% of
the wild-type vector's own length, on CAPSD 4%. A latent cannot span more directions than
its input contains, so `≥ 0.5 × d_model` is unreachable on single-protein variant data by
**any** model, for reasons that have nothing to do with training. None of the three
remedies adds information that is not in the input.

### The diagnostic that does discriminate

Rank *relative to the input* separates a faithful adapter from a collapsing one, and on
these three assays it separates them cleanly:

| assay | transitions | latent rank | input rank | **preserved** | inverse top-1 | one-step ÷ identity |
|---|---:|---:|---:|---:|---:|---:|
| `PHOT_CHLRE_Chen_2023` | 60,000 | 7.3 | 6.6 | **1.10** | 1.000 | 0.022 |
| `CAPSD_AAV2S_Sinai_2021` | 20,142 | 5.0 | 14.8 | 0.34 | 0.726 | 0.111 |
| `GFP_AEQVI_Sarkisyan_2016` | 3,769 | 4.8 | 21.8 | 0.22 | 0.271 | 0.257 |

Rank preservation, inverse-dynamics accuracy and one-step skill all move together, and all
three track the number of transitions. PHOT, with 60,000, preserves its input rank
completely. GFP, with 3,769, keeps a fifth of it. That is the signature of data
starvation, not of an anti-collapse mechanism failing — and the starved assays are exactly
the ones the cache-coverage gap below created.

**Amendment DECIDED 2026-11-28, and made harder than the number in hand.**
`latent_effective_rank_ratio >= 0.5` (against `d_model`) is recorded as a FAIL at +0.022
and kept. The gate becomes `rank_preserved_vs_input` with **mean ≥ 0.7 and min ≥ 0.5**.

The originally proposed `>= 0.5` would have passed at the measured 0.55 — by 0.05, on a
mean that `PHOT` alone carries, with `GFP` at 0.22. A gate cleared that way is not a gate.
The bar is instead set from what a working adapter was *observed* to do: `PHOT_CHLRE`, the
one assay with ample transitions, preserves **1.10**. Full preservation is achievable here,
so 0.7 / 0.5 is the weakest bar consistent with that. **Both conditions FAIL on the numbers
in this document** (mean 0.55, min 0.22), and the gate is registered in that state.

Two conditions on how it is read, registered in `PREREGISTRATION.md` before the run: on the
**per-residue** state Step 3.1 registers, and **after** the coverage gap below is closed.
See `results/state_representation.md` — going per-residue raises the encoder's rank ceiling
only ~3× (to 26–70 of 1280, against the 640 the original floor needs), which is what rules
out rescuing the original reading rather than replacing it.

---

## Two data problems that shape what Phase 3 can be

### 1. The per-residue state does not exist

Step 3.1 asks for `Z ∈ R^(L×d)`. `data/processed/positional_cache/` stores each variant's
latents only at *its own* mutated positions, plus one full wild type. Reconstructing a
variant as "wild-type rows with the mutated rows substituted in" measures, on CAPSD:

| | |
|---|---:|
| cosine(reconstructed pooled, true pooled) | 0.9991 |
| ‖true − wt‖ | 0.141 |
| ‖reconstructed − wt‖ | 0.023 |
| **fraction of the displacement captured** | **0.052** |
| direction agreement of that displacement | 0.30 |

The cosine is 0.9991 because both vectors are dominated by the wild type. Against the
displacement that actually distinguishes variants, the reconstruction keeps 5% and points
elsewhere. This is Step 1.4's finding — 10.6% of the encoder's movement lands on the
substituted residue — appearing at the pooled level. The option is refused in code rather
than offered behind a flag, because every cosine-based diagnostic would have called it fine.

**So the run above uses pooled states**, which `scripts/encode_corpus.py` explicitly
reserves for the reward head: *"the world model needs the per-residue tensor and must not
read these files."* It is a pipeline validation and a collapse measurement. **It is not
Step 3.1 proper**, and nothing here should be read as one-step accuracy for Step 3.3.

### 2. Transitions need both endpoints, and the cache has only one

The pooled cache was built for the H1 and literature splits, so it holds ≤ 300 order ≤ 2
variants plus all order ≥ 3 — and the excluded low-order variants are precisely the
**parents** of transitions. Of 1,395,965 transitions available in the `planning` instance,
84,000 are usable, and four of seven assays fall below 1,000:

| assay | coverage | usable transitions |
|---|---:|---:|
| `PHOT_CHLRE_Chen_2023` | 99% | 1,231,742 (capped to 60,000) |
| `CAPSD_AAV2S_Sinai_2021` | 83% | 20,142 |
| `GFP_AEQVI_Sarkisyan_2016` | 81% | 3,769 |
| `Q8WTC7_9CNID_Somermeyer_2022` | 64% | 741 — skipped |
| `GCN4_YEAST_Staller_2018` | 100% | 144 — skipped |
| `Q6WV12_9MAXI_Somermeyer_2022` | 46% | 92 — skipped |
| `D7PM05_CLYGR_Somermeyer_2022` | 55% | 55 — skipped |

A `transitions` workload in `scripts/encode_corpus.py` closes this; encoding resumes per
sequence, so it pays only for the ~59k that are missing.

---

## Cost of the per-residue option

GPU time is not the constraint; **storage and transfer are**.

| assay | L | transitions | per-residue cache | GPU | rental |
|---|---:|---:|---:|---:|---:|
| `PHOT_CHLRE_Chen_2023` | 118 | 1,231,742 | 50.6 GB | 13 min | $0.12 |
| `CAPSD_AAV2S_Sinai_2021` | 735 | 45,848 | 79.6 GB | 20 min | $0.20 |
| all seven | — | 1,395,965 | 216.7 GB | 54 min | $0.53 |

Downloading PHOT's 50.6 GB at the measured ~10 MB/s takes ~85 minutes, against 13 minutes
to produce it. **The sensible shape is to train on the rented box where the cache lives
and bring home metrics and a checkpoint**, not the cache — roughly $0.35 for encode plus
training, against an hour and a half of transfer for the same result.

**Two follow-ups measured since, both in `results/state_representation.md`:**

- A **windowed** cache — wild type plus only the rows near each mutation — would have cut
  the seven-assay total from 216.7 GB to 81.9 GB. It is **refuted**: on `CAPSD` a radius-16
  window recovers 37.6% of the pooled displacement (cosine 0.697), because a substitution's
  effect on the pooled vector is a diffuse chain-wide shift rather than a local one. It
  works on short `PHOT` (93.6% at radius 16) and fails exactly where the saving would be.
  Store the full tensor.
- The local card does **270 res/s** per-residue against the rented A40's ~26,000: 45 hours
  against 28 minutes for the 43.6M residues this needs. Storage is not the constraint —
  `/home` has 464 GB free — throughput is, by 96×.

---

## Two bugs, both caught by tests rather than by a run looking wrong

**SIGReg was blind to the failure it exists to detect.** It standardised each random
projection to unit variance before the normality test. A latent with all its variance in
one direction projects to a *scaled Gaussian* on every direction, and once each projection
is rescaled, it is indistinguishable from isotropic — the statistic read ≈ 0 for total
collapse. Since SIGReg is the only anti-collapse term in a model with no EMA target, this
would have invalidated the entire Phase 3 gate while reporting healthy numbers. Now
centred globally against one shared scale: 0.0006 isotropic → 0.405 collapsed to a single
direction, monotone in between.

**SIGReg built its projection matrix on CPU while the latents were on GPU.** Drawn on CPU
from the seeded generator and moved, so the directions do not depend on the device and a
CPU run and a GPU run report the same statistic for the same latent.
