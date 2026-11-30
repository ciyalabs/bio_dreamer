# What Step 3.2's rank clause measures

**Generated from `results/rank_vs_data/`. Do not edit by hand.**

Step 3.2's gate is `rank_preserved_vs_input` **mean >= 0.70, min >= 0.50** plus two one-step clauses. `rank_preserved_vs_input` is a ratio: the latent's effective rank over the *input's* effective rank. Phase 7 found it confounded in three ways, and the gate's verdict is sensitive to all three.

## 1. It moves by 2.6x on data volume alone

One assay (PHOT), one state (pooled), one seed, 20 epochs. **Only the number of transitions changes.**

| transitions | input eff. rank | latent eff. rank | `rank_preserved` | `one_step/identity` |
|---:|---:|---:|---:|---:|
| 5,000 | 8.60 | 4.06 | **0.4721** | 0.0610 |
| 10,000 | 8.32 | 4.29 | **0.5164** | 0.0372 |
| 20,000 | 7.59 | 5.02 | **0.6613** | 0.0259 |
| 40,000 | 6.58 | 6.45 | **0.9812** | 0.0284 |
| 60,000 | 6.32 | 7.72 | **1.2213** | 0.0220 |

The ratio spans **0.472 to 1.221**, a factor of 2.6, and crosses the 0.70 threshold inside a single assay. It moves for two compounding reasons: the latent's rank genuinely grows with data (4.06 -> 7.72, which is learning), **and the input's effective rank falls** (8.60 -> 6.32) as more states concentrate the covariance spectrum. Only the first is a property of the model.

`one_step_vs_identity` over the same sweep is monotone in the right direction, 0.0610 -> 0.0220. The two clause families do not share this problem.

## 2. The denominator depends on the state, so it cannot compare states

Mean-pooling destroys rank before the world model is given the input. Measured on PHOT at 20,000 transitions, 3 seeds:

| state | input eff. rank | latent eff. rank | `rank_preserved` |
|---|---:|---:|---:|
| pooled | 7.5 | **5.0** | 0.6671 |
| per-residue (registered) | 90.4 | **21.3** | 0.2354 |

The pooled arm preserves a larger fraction of a twelve-times-smaller quantity. In absolute terms the per-residue latent carries **4.3x more effective dimensions**, so the ratio ranks the two states in the opposite order to the thing the gate is trying to measure. Phase 7's `abl_pooling` was first reported on the ratio alone and that reading is withdrawn.

## 3. The gate averages across assays that differ threefold in data

The mean clause is a mean over six planning assays whose transition counts run from 20,513 (D7PM05) to the 60,000 cap (PHOT). Given (1), that mean is part architecture and part data volume. In the pooled reading PHOT scores 1.2128 and the other five fall between 0.2589 and 0.4384, so one assay carries the mean.

## What this does and does not change

It does **not** rescue Step 3.2. Both states fail both rank clauses at three seeds, and the one-step clauses -- which are not confounded this way -- are the ones that cleanly separate configurations. It does mean that `rank_preserved_vs_input` should not be read as a measure of representation quality without its denominator and its transition count beside it, and that comparisons across states or across assays on this metric alone are not valid.

The honest summary of the metric: a model that has learned nothing can score 1.447 on it (Step 7.1's `abl_inverse_head`), and a fixed model can score anywhere from 0.47 to 1.22 depending on how much data it was shown.

## A note on the clause this one replaced

Step 3.2 superseded `latent_effective_rank_ratio >= 0.5` on 2026-11-28 in favour of `rank_preserved_vs_input`. The superseded clause divides by `d_model`, which is a design choice, and that is a real objection. But it does **not** divide by the input, so it is immune to confounds (2) and (3) above, and it ranks the two states in the direction the absolute numbers do: per-residue 21.3/256 = 0.083 against pooled 5.0/256 = 0.020.

This is an observation, not a proposal to change a registered threshold after seeing the data. Both clauses fail on both states by a wide margin, so nothing turns on which is used here. It is recorded because the replacement was made on the grounds that a ratio to `d_model` is arbitrary, and the ratio that replaced it turns out to be arbitrary in a way that was not noticed -- it varies with the state, the assay and the amount of data, none of which is the model.

