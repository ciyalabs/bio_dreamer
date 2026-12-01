# Step 3.2 — does raising SIGReg's weight buy back rank?

**Generated from `results/sigreg_sweep/`. Do not edit by hand.**

90 cells: 6 planning assays x 5 arms x 3 seeds, all on the `--latent-norm` arm at 20 epochs and a 60,000 cap, batch size pinned per assay to `scripts/phase7_residue_gate.sh`.

Step 7.1 tested SIGReg only on/off at the registered weight of 1.0 and measured +0.0068 (+0.2 seed sd). The declared diagnostics then found the term's own statistic *rising* as rank collapsed (spearman -0.943). This is the intervention those two readings ask for.

## The dose-response curve

| lambda | `rank` mean | `rank` min | `one_step` mean | `one_step` max | latent eff. rank | SIGReg stat |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0.3375 ± 0.0036 | 0.2419 | 0.0929 | 0.2423 | 22.28 | 0.0569 |
| 3 | 0.4383 ± 0.0038 | 0.3504 | 0.1228 | 0.2505 | 28.38 | 0.0400 |
| 10 | 0.6852 ± 0.0050 | 0.5860 | 0.1624 | 0.2736 | 43.54 | 0.0239 |
| 30 | 1.2121 ± 0.0411 | 0.7931 | 0.1801 | 0.2551 | 78.15 | 0.0135 |
| 1 + EMA | 0.4653 ± 0.0057 | 0.3283 | 0.1242 | 0.1937 | 29.96 | 0.0346 |

Registered bars: `rank` mean >= 0.7, min >= 0.5; `one_step` mean <= 0.25, max <= 0.5.

## Is SIGReg outvoted, or inert?

Over lambda = 1, 3, 10, 30:

| relationship | spearman |
|---|---:|
| lambda vs `rank_preserved` mean | **+1.000** |
| lambda vs `one_step_vs_identity` mean | +1.000 |
| lambda vs SIGReg's own statistic | -1.000 |

Rank moves **0.8746** across the whole sweep, which is **244.1 seed sd** at lambda = 1 (sd 0.0036).

**The term is outvoted, and weight buys rank back.** That is the mechanism the -0.943 correlation suggested, now with an intervention behind it.

### The frontier, which is what a trade-off looks like

| lambda | `rank` mean | `one_step` mean | both clauses? |
|---|---:|---:|---|
| 1 | 0.3375 | 0.0929 | no |
| 3 | 0.4383 | 0.1228 | no |
| 10 | 0.6852 | 0.1624 | no |
| 30 | 1.2121 | 0.1801 | **yes** |

`where_rank_dies.py` measured the limiting case before this ran: an **untrained** adapter scores 0.711-0.790, above the 0.70 bar, so lambda -> infinity preserves rank by learning nothing. The gate needs both clauses at once, and the prediction recorded in the driver was that the frontier does not pass through that corner.

## The EMA arm

Step 7.1 measured `--ema-decay 0.996` at **+0.0893 (+3.3 seed sd)** on the registered state, the only ablation besides the state itself that moved rank outside noise. It had never been run on this one.

| | `rank` mean | `one_step` mean |
|---|---:|---:|
| lambda = 1 | 0.3375 | 0.0929 |
| lambda = 1 + EMA | 0.4653 | 0.1242 |
| **delta** | **+0.1278** (+35.7 seed sd) | +0.0313 |

## The gate

Best arm by `rank_preserved` mean: **lambda = 30**.

| clause | bar | measured | verdict |
|---|---|---:|---|
| `rank_preserved_vs_input` mean | `>= 0.7` | 1.2121 ± 0.0411 | **PASS** 3/3 |
| `rank_preserved_vs_input` min | `>= 0.5` | 0.7931 ± 0.0041 | **PASS** 3/3 |
| `one_step_vs_identity` mean | `<= 0.25` | 0.1801 ± 0.0007 | **PASS** 3/3 |
| `one_step_vs_identity` max | `<= 0.5` | 0.2551 ± 0.0102 | **PASS** 3/3 |

**Step 3.2's gate is cleared by this configuration.**

> **⚠ This pass is readable only up to 1.0, and two assays are above it.** `rank_preserved_vs_input` is latent effective rank divided by input effective rank, so 1.0 means the latent carries exactly what its input had. At lambda = 30 the mean is **1.2121**, and 2 of 6 assays exceed 1.0: **CAPSD 2.5668**, **Q6WV12 1.1006**. A latent cannot preserve more than it was given.

> **The pass is not an artefact of that, and this is checked rather than assumed.** Clip every per-assay ratio at 1.0 and the mean reads **0.9342** against the `>= 0.7` bar — still a pass — while the `min` clause passes untouched at **0.7931**. So the frontier really does pass through the gate's corner.

> **What the overshoot breaks is readability, which is what the gate was for.** A statistic unbounded above cannot distinguish a latent that preserves its input from one that inflates it 2.57x, so a pass cannot certify *absence of collapse* — only that the quantity moved. And the aggregate hides the per-assay story: CAPSD at 2.5668, Q6WV12 at 1.1006. `RESEARCH_PLAN.md` records the same pathology from the other direction, where pooling inflated the ratio by collapsing its *denominator*: a quantity that can exceed 1 by moving either term is not measuring preservation, whichever way it errs.

## Against the readings this replaces

| configuration | `rank` mean | `rank` min | `one_step` mean | `one_step` max |
|---|---:|---:|---:|---:|
| registered (no latent-norm), 3 seeds | 0.0684 | 0.0152 | 0.2173 | 1.0000 |
| --latent-norm, 1 seed (2026-11-29) | 0.3540 | 0.2790 | 0.0890 | not reported |
| **this sweep, lambda = 1, 3 seeds** | 0.3375 | 0.2419 | 0.0929 | 0.2423 |

The `lambda = 1` row re-reads the 2026-11-29 single-seed configuration at three seeds. It is the control for this sweep, not a new condition: if it does not land near 0.354 / 0.279 / 0.089 then something other than lambda changed and the curve above is not about SIGReg.

## Per assay

Reading this metric on one assay has produced a wrong answer three times, so the full grid is here rather than a summary of it.

| assay | λ=1 | λ=3 | λ=10 | λ=30 | λ=1+EMA |
|---|---|---|---|---|---|
| CAPSD_AAV2S_Sinai_2021 | 0.4470 | 0.5324 | 0.7515 | 2.5668 | 0.3283 |
| D7PM05_CLYGR_Somermeyer_2022 | 0.2584 | 0.3706 | 0.6349 | 0.7931 | 0.4238 |
| GFP_AEQVI_Sarkisyan_2016 | 0.2942 | 0.4464 | 0.6476 | 0.9184 | 0.3996 |
| PHOT_CHLRE_Chen_2023 | 0.4199 | 0.4527 | 0.5860 | 0.9106 | 0.5231 |
| Q6WV12_9MAXI_Somermeyer_2022 | 0.3579 | 0.4693 | 0.8024 | 1.1006 | 0.5611 |
| Q8WTC7_9CNID_Somermeyer_2022 | 0.2477 | 0.3585 | 0.6886 | 0.9830 | 0.5560 |

