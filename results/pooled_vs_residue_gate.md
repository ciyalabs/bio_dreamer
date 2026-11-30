# Step 3.2's gate on both states

**Generated from `results/phase7_gate.json`. Do not edit by hand.**

Step 3.2 failed once, on the registered per-residue state, at one seed. This reads the same four registered clauses on both states, over the same six planning assays, at the same 20 epochs and 60,000 cap, at three seeds each.

**Why it could not be asked before.** The pooled cache was built for the H1 and literature splits and excluded the low-order *parents* of transitions, so a pooled arm saw 55 of D7PM05's 20,513 transitions. Step 7.2's H1 re-seed encode supplied every missing parent as a side effect, and the pooled caches now admit exactly what the per-residue ones do.

## pooled state

| clause | registered bar | measured (3 seeds) | verdict |
|---|---|---:|---|
| `rank_preserved_vs_input` mean | `>= 0.7` | 0.4788 ± 0.0075 | **FAIL** 0/3 |
| `rank_preserved_vs_input` min | `>= 0.5` | 0.2593 ± 0.0005 | **FAIL** 0/3 |
| `one_step_vs_identity` mean | `<= 0.25` | 0.0787 ± 0.0050 | **PASS** 3/3 |
| `one_step_vs_identity` max | `<= 0.5` | 0.1137 ± 0.0203 | **PASS** 3/3 |

### pooled, per assay (mean over seeds)

| assay | transitions | input eff. rank | latent eff. rank | `rank_preserved` | seed sd |
|---|---:|---:|---:|---:|---:|
| CAPSD_AAV2S_Sinai_2021 | 45,848 | 13.24 | **5.62** | 0.4240 | 0.0180 |
| D7PM05_CLYGR_Somermeyer_2022 | 20,513 | 35.08 | **9.10** | 0.2593 | 0.0005 |
| GFP_AEQVI_Sarkisyan_2016 | 29,074 | 22.94 | **7.44** | 0.3245 | 0.0115 |
| PHOT_CHLRE_Chen_2023 | 60,000 | 6.43 | **7.82** | 1.2166 | 0.0237 |
| Q6WV12_9MAXI_Somermeyer_2022 | 34,111 | 27.13 | **8.96** | 0.3301 | 0.0105 |
| Q8WTC7_9CNID_Somermeyer_2022 | 34,533 | 25.01 | **7.97** | 0.3186 | 0.0071 |

## residue state

| clause | registered bar | measured (3 seeds) | verdict |
|---|---|---:|---|
| `rank_preserved_vs_input` mean | `>= 0.7` | 0.0684 ± 0.0158 | **FAIL** 0/3 |
| `rank_preserved_vs_input` min | `>= 0.5` | 0.0152 ± 0.0001 | **FAIL** 0/3 |
| `one_step_vs_identity` mean | `<= 0.25` | 0.2173 ± 0.0305 | **PASS** 3/3 |
| `one_step_vs_identity` max | `<= 0.5` | 1.0000 ± 0.0000 | **FAIL** 0/3 |

### residue, per assay (mean over seeds)

| assay | transitions | input eff. rank | latent eff. rank | `rank_preserved` | seed sd |
|---|---:|---:|---:|---:|---:|
| CAPSD_AAV2S_Sinai_2021 | 45,848 | 66.00 | **1.00** | 0.0152 | 0.0001 |
| D7PM05_CLYGR_Somermeyer_2022 | 20,513 | 60.17 | **4.22** | 0.0701 | 0.0546 |
| GFP_AEQVI_Sarkisyan_2016 | 29,074 | 58.74 | **4.12** | 0.0701 | 0.0156 |
| PHOT_CHLRE_Chen_2023 | 60,000 | 90.24 | **13.96** | 0.1548 | 0.0345 |
| Q6WV12_9MAXI_Somermeyer_2022 | 34,111 | 53.90 | **3.97** | 0.0737 | 0.0189 |
| Q8WTC7_9CNID_Somermeyer_2022 | 34,533 | 56.82 | **1.50** | 0.0265 | 0.0058 |

## Phase 3 replicated at three seeds

Phase 3 read this gate once, at one seed. The `residue` arm above is the same configuration -- registered, no `--latent-norm` -- over the same six assays, and it lands on Phase 3's numbers within seed noise.

| clause | Phase 3, 1 seed | Phase 7, 3 seeds |
|---|---:|---:|
| `rank_preserved` mean | 0.077 | 0.0684 ± 0.0158 |
| `rank_preserved` min | 0.015 | 0.0152 ± 0.0001 |
| `one_step_vs_identity` mean | 0.219 | 0.2173 ± 0.0305 |

So Step 3.2's five headline numbers are no longer single-seed, and the verdict they produced is confirmed rather than revised.

## The pooling comparison, settled across six assays

`rank_preserved_vs_input` mean: pooled 0.4788 against per-residue 0.0684, **+0.4104** (+23.5 seed sd).

Step 7.1 read this on one assay and got +0.4317; I then corrected that to a denominator artifact on the strength of PHOT alone. Both readings were single-assay. With all six in, here is the decomposition.

| term | pooled | per-residue | how much it inflates the ratio |
|---|---:|---:|---:|
| latent eff. rank (numerator) | 7.82 | 4.80 | 1.63× — pooled latent rank is genuinely higher |
| input eff. rank (denominator) | 21.64 | 64.31 | 2.97× — pooling collapses what it is measured against |
| **`rank_preserved`** (the ratio) | **0.4788** | **0.0684** | **7.00×** |

**Both terms push the same way, and the denominator pushes about twice as hard.** Mean-pooling discards 3.0x of the input's effective rank before the model sees it, which inflates the ratio by that factor for free; the numerator contributes a further 1.63x. On a log scale the denominator is 69% of the 4.84x those two terms jointly predict.

The measured ratio is 7.00x rather than 4.84x because the gate averages per-assay ratios instead of dividing the averaged ranks, and the per-assay ratios are heterogeneous — PHOT alone contributes 1.2166 to the pooled mean. That residual is a property of the aggregation, not of either state.

So the effect is real and the metric overstates it. The absolute latent rank, which has no denominator to collapse, is 1.63x higher pooled — not 7x.

**On absolute latent rank, pooling wins 5 of 6 assays.**

| assay | latent rank, pooled | latent rank, per-residue | difference |
|---|---:|---:|---:|
| CAPSD_AAV2S_Sinai_2021 | 5.62 | 1.00 | +4.61 |
| D7PM05_CLYGR_Somermeyer_2022 | 9.10 | 4.22 | +4.88 |
| GFP_AEQVI_Sarkisyan_2016 | 7.44 | 4.12 | +3.32 |
| PHOT_CHLRE_Chen_2023 | 7.82 | 13.96 | -6.14 |
| Q6WV12_9MAXI_Somermeyer_2022 | 8.96 | 3.97 | +4.98 |
| Q8WTC7_9CNID_Somermeyer_2022 | 7.97 | 1.50 | +6.47 |

The one exception is **PHOT_CHLRE_Chen_2023** -- the assay my earlier correction was based on. Reading it alone reversed the conclusion, which is the same error in the other direction. The count above is what the paired design was for.

**The denominator confound is visible directly**: pooled `rank_preserved` on PHOT_CHLRE_Chen_2023 is **1.2166** -- above 1.0, meaning the latent is credited with more effective rank than its own input has (6.43). A quantity that can exceed 1 by shrinking its reference is not measuring preservation.

## A clause that fails, which the one-seed read did not surface

`one_step_vs_identity` **max** is 1.0000 ± 0.0000 on the registered state, against a registered bar of `<= 0.50` -- **FAIL at 0/3 seeds**. Phase 3's table reported only the mean, so this clause's failure was not visible there.

It is one assay. **CAPSD_AAV2S_Sinai_2021** diverges: latent effective rank 1.00 against an input rank of 66.00, with the latent's standard deviation growing from 3.35 at epoch 3 to 6.7e5 at epoch 20 and the one-step MSE reaching 1.8e13. The ratio pins at exactly 1.0000 because both it and the identity baseline are dominated by the same exploded norm -- the model has learned to predict nothing, expensively.

This is not new. `RESEARCH_PLAN.md` already records that *"the registered baseline collapses outright on four of six assays"* and that CAPSD's latent reaches rank 1.0 and diverges to ~1e12. What three seeds add is that the divergence is **deterministic across seeds** (rank sd 0.00), so it is a property of the architecture at this scale, not bad luck.

It also distorts the clause that passes. `one_step_vs_identity` mean is 0.2173, under the 0.25 bar -- but 77% of that value is CAPSD_AAV2S_Sinai_2021's single diverged 1.0000, and the other five assays average 0.0607. The clause passes on a mean that one divergence is three-quarters of.

## What this settles, and what it does not

**Settled.** Step 3.2's gate is not rescued by changing the state. Both states fail both rank clauses at three seeds by margins tens of seed-sd wide, and the registered state fails a third clause. The verdict stands as recorded, now on three seeds rather than one.

**Settled.** Pooling genuinely raises latent effective rank -- 5 of 6 assays, 1.63x on average -- but most of its 7x apparent advantage in `rank_preserved_vs_input` is the collapsed denominator and the aggregation, not the state. Both of my earlier single-assay readings were wrong: the first took the ratio at face value, the second dismissed it entirely.

**Not settled, and not asked here.** Whether pooling is the better state for the project. This measures one gate's four clauses; pooling discards positional structure that Step 3.3's rollouts and the reward head may need, and nothing above tests that. The pooled arm does not pass the gate either, so there is no configuration here to promote.

**A confound to name.** The two arms differ in batch size (512 pooled, 24-128 per-residue) because a per-residue row is ~L times larger and the same batch does not fit. Everything else -- epochs, cap, SIGReg weight, adapter, d_model, no latent-norm -- is identical. The batch difference is forced by memory, not chosen, but it is not nothing, and a rank comparison across it carries that caveat.

