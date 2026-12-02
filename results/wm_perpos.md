# Phase 12.1 — do per-position auxiliary heads rescue the inverse anchor?

Registered in `PREREGISTRATION.md` Amendment 2026-12-02 (b) **before the run**; the predictions are in commit `dacf0d6`, which contains no results. Potts L=32, 20 residues, 5 seeds × d ∈ {64, 128} = 10 independent cells per arm. The reward head's mean pooling, the encoder, the parameter budget, the data, the optimiser and the epochs are held fixed; only where the auxiliary heads read changes.

## Harness check, pre-committed

Four arms build no per-position module, so `manual_seed(seed)` then `System(d)` consumes the same RNG stream as `wm_thesis.System(d)` and they must reproduce the committed ablation to the digit. **24 of 24 cells reproduce exactly.**

## Precision@100, and whether the anchor's own task is learnable

| arm | d=64 | d=128 | mean Δ vs `direct` | inverse acc (pos) | inverse acc (res) | position probe |
|---|---:|---:|---:|---:|---:|---:|
| `direct` | 0.108 | 0.120 | — | 0.0310 | 0.0511 | 0.0319 |
| `inv` | 0.050 | 0.080 | -0.049 | 0.0315 | 0.0574 | 0.0293 |
| `inv-pp` | 0.078 | 0.076 | -0.037 | 0.9257 | 0.9012 | 0.0313 |
| `inv-pp0.1` | 0.096 | 0.118 | -0.007 | 0.9431 | 0.9436 | 0.0321 |
| `inv-pp10` | 0.016 | 0.010 | -0.101 | 0.7629 | 0.3977 | 0.0320 |
| `inv-pp-grad` | 0.092 | 0.100 | -0.018 | 0.9467 | 0.9484 | 0.0309 |
| `dyn` | 0.106 | 0.114 | -0.004 | 0.0320 | 0.0516 | 0.0305 |
| `dyn-pp` | 0.096 | 0.148 | **+0.008** | 0.0315 | 0.0513 | 0.0300 |
| `both` | 0.060 | 0.068 | -0.050 | 0.0324 | 0.0591 | 0.0313 |
| `both-pp` | 0.080 | 0.074 | -0.037 | 0.8871 | 0.7616 | 0.0338 |
| `direct-attn` | 0.110 | 0.084 | -0.017 | 0.0304 | 0.0521 | 0.0326 |
| `inv-pp-attn` | 0.090 | 0.076 | -0.031 | 0.9154 | 0.8717 | 0.0302 |
| chance | — | — | — | 0.0312 | 0.0500 | 0.0312 |

`inv_acc` is **held-out** accuracy of whichever inverse head the arm trained, on single-substitution transitions built from test sequences, exactly as `wm_inv_probe.py` builds them. For arms with no anchor it reads the untrained pooled head and so is the chance-level control. `position_probe` is multinomial logistic regression from the **pooled** latent — what the reward head sees — to the mutated position.

## The three registered predictions

| # | registered claim | threshold | measured | verdict |
|---|---|---|---|---|
| **P1** | the per-position inverse head learns its own task | held-out position accuracy > 0.10 (chance 0.031) in a majority of 10 cells | **0.926** mean, 10/10 cells above | **PASS** |
| **P2** | the harm is reduced | mean Δprecision@100 > -0.057 | **-0.037** (`inv` − `direct` here: -0.049) | **PASS** |
| **P3** | the anchor becomes useful | `inv-pp` > `direct` in a majority of 10 cells | **1/10** cells, p = 0.021 | **FAIL** |

**P1 holds, P3 fails — the registered reading is that this is the strongest available form of the negative.** The anchor's own task goes from chance to 0.926 held-out accuracy, so the head can now express exactly what the proposal asked of it, and precision@100 still does not improve (-0.037 over 10 cells). The fix this project's own diagnostic named has been applied and measured. Phase 10's conclusion stands; its mechanism is corrected from 'the anchor makes the encoder record the substitution' to 'the anchor does not help even when its head can read the substitution'.

### P2 passes on the letter of the threshold only

P2 was registered against the ablation's measured −0.057, and -0.037 clears it. But the comparison P2 is a proxy for — `inv-pp` against `inv`, the same anchor with and without the fix — is **+0.0120, 6 of 10 cells, sign test p = 0.754, Wilcoxon p = 0.262**. Making the anchor's task learnable produced **no detectable change in the harm**. P2 should be read as passing, and as carrying no evidence that the fix worked.

### The harm scales with the weight even though the task is now solved

| λ_inv | held-out inverse acc (pos / res) | Δprecision@100 | cells won | p |
|---:|---:|---:|---:|---:|
| 0.1 | 0.943 / 0.944 | -0.007 | 4/10 | 0.754 |
| 1.0 | 0.926 / 0.901 | -0.037 | 1/10 | 0.021 |
| 10.0 | 0.763 / 0.398 | -0.101 | 0/10 | 0.002 |

At λ = 0.1 the anchor is solved to 0.94 and is **approximately free** (−0.007, 4/10, not significant). At λ = 1 it is still solved to 0.93 and now costs 0.037. At λ = 10 it costs 0.101 and its own accuracy degrades, because the reward loss and the anchor are competing. **There is no weight at which the anchor helps**; the best available case is harmless.

## Both proposed mechanisms are now ruled out

**Mechanism A — 'the anchor forces the encoder to retain which-residue-where, competing with fitness structure'** (asserted in `RESEARCH_PLAN.md` Step 10.1, withdrawn after the probe). The position probe reads the mutated position off the **pooled** latent, which is what the reward head sees. It sits at chance (0.0312) in every arm: `direct` 0.0319, `inv` 0.0293, `inv-pp` 0.0313, `inv-pp0.1` 0.0321. The per-position head solves the inverse task *without the pooled latent ever encoding the position* — it reads the uncollapsed latents directly and bypasses the mean. So the encoder never spends pooled capacity on recording substitutions, in any arm, at any weight. Mechanism A is refuted a second time and more strongly.

**Mechanism B — 'the task is unlearnable, so the anchor is gradient noise'** (the probe's replacement, written into §11.1). It predicts that making the task learnable removes the harm. The task went from chance to 0.926 held-out accuracy and the harm did not move (+0.0120, p = 0.754). Mechanism B does not account for the residual.

**What the data now constrains.** The harm is dose-dependent in λ and present at weights where the auxiliary task is essentially solved, which is the signature of a *competing objective* rather than of noise. That is a description of the measurements, not a third mechanism, and this report does not assert one — the two that were asserted are the reason this step exists. A test that would separate it: hold the anchor's gradient off the encoder entirely (train the head on detached latents at both ends) and see whether precision recovers. That isolates 'the encoder is reshaped' from 'the optimiser is distracted', and it is one arm.

## Registered secondary comparisons

| comparison | asks | cells won | mean Δ | p |
|---|---|---:|---:|---:|
| `inv-pp` vs `inv` | does moving the inverse head off the pooled latent help? | 6/10 | +0.012 | 0.754 |
| `dyn-pp` vs `dyn` | the dynamics head has the same defect — its delta is broadcast to every position | 7/10 | +0.012 | 0.344 |
| `inv-pp-grad` vs `inv-pp` | is the detached target latent a second culprit? | 6/10 | +0.019 | 0.754 |
| `both-pp` vs `both` | both fixes together | 7/10 | +0.013 | 0.344 |
| `direct-attn` vs `direct` | does attention pooling in the REWARD head help? | 3/10 | -0.017 | 0.344 |
| `inv-pp-attn` vs `direct-attn` | can a per-position anchor pay once the reward head can read positions? | 4/10 | -0.014 | 0.754 |

## Cross-hardware replication

The committed ablation ran on an L40S, and the four reproducing arms match it to the digit **only on matching hardware**: the same code on a GTX 1650 returns `direct` d=128 seed=0 as 0.130 against the recorded 0.140, which is floating-point divergence across GPU architectures compounded over 6,400 optimiser steps. One complete cell was run locally as a check and reproduces the pattern rather than the digits — `direct` 0.130, `inv` 0.090, `inv-pp` 0.070, with the per-position head at 0.940 held-out accuracy. Both anchor arms lose to `direct` on both machines and the head learns its task on both. The conclusion does not depend on the hardware; the digit-level harness check does.


120 fits, 12 arms, 9.3 GPU-hours.

