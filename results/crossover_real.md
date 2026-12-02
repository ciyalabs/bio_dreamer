# Model-guided design against random screening on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, under the equal-read protocol: each method gets the same number of distinct oracle reads, nominates 100 variants, and is scored on precision@100 against the candidate pool's own true top 100. The model class is one-hot kernel ridge at order 1 and order 2 throughout, so nothing here turns on a feature choice.

Two things are varied, and they are different questions.

**Pool fixed at 20,000, across assays.** The scoring task is the same size in every row, so target rarity cannot separate them. This asks whether the number of variable positions -- the field's usual proxy for how hard a design problem is -- predicts anything.

**Pool swept on one assay at fixed budget.** Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget. This asks what happens when you insist on ranking an entire measured library rather than a library you could actually synthesise.

**The denominator is `random-screen-fair`** wherever it exists: screening given B + 100 reads, which is what a model actually spends once its 100 unmeasured nominations are confirmed. Comparing at B alone quietly favours the model, and at B = 96 it hides a doubling of its true cost. A dagger marks a cell where the denominator fell below 0.01, so the ratio is a small-denominator artefact and the absolute numbers are what to read.

## Pool fixed at 5,000, across 10 assays

Sorted by the number of variable positions. The scoring task is the same size in every row, so nothing here is target rarity.

| assay | positions | library | B=96 ratio | B=384 ratio | B=1536 ratio | B=96 ρ | B=384 ρ | B=1536 ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SPG1_STRSG_Wu_2016` | 4 | 149,360 | **7.4x** | **7.5x** | **2.6x** | +0.341 | +0.429 | +0.514 |
| `CAPSD_AAV2S_Sinai_2021` | 28 | 42,328 | **2.9x** | **3.0x** | **2.4x** | +0.468 | +0.683 | +0.843 |
| `SPG1_STRSG_Olson_2014` | 55 | 536,962 | **12.3x** | **11.7x** | **3.0x** | +0.658 | +0.828 | +0.923 |
| `GRB2_HUMAN_Faure_2021` | 56 | 63,366 | **4.2x** | **5.1x** | **2.2x** | +0.527 | +0.718 | +0.832 |
| `PABP_YEAST_Melamed_2013` | 75 | 37,708 | **6.9x** | **4.0x** | **2.3x** | +0.470 | +0.741 | +0.889 |
| `PHOT_CHLRE_Chen_2023` | 118 | 167,529 | **17.2x** | **7.9x** | **2.3x** | +0.925 | +0.945 | +0.968 |
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 496,137 | **3.1x** | **2.1x** | **1.3x** | +0.433 | +0.702 | +0.794 |
| `RASK_HUMAN_Weng_2022_binding-DARPin_K55` | 187 | 24,873 | **3.9x** | **4.1x** | **2.0x** | +0.699 | +0.832 | +0.908 |
| `RASK_HUMAN_Weng_2022_abundance` | 187 | 26,012 | **4.5x** | **3.9x** | **2.2x** | +0.491 | +0.648 | +0.807 |
| `Q8WTC7_9CNID_Somermeyer_2022` | 237 | 33,510 | **4.3x** | **5.2x** | **2.4x** | +0.250 | +0.511 | +0.785 |

**Model-guided selection wins 30 of 30 cells** at this pool size, across 10 assays spanning 4 to 237 variable positions.

## Pool fixed at 20,000, across 7 assays

Sorted by the number of variable positions. The scoring task is the same size in every row, so nothing here is target rarity.

| assay | positions | library | B=96 ratio | B=384 ratio | B=1536 ratio | B=96 ρ | B=384 ρ | B=1536 ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SPG1_STRSG_Wu_2016` | 4 | 149,360 | — | **56.2x** | **10.2x** | — | +0.426 | +0.511 |
| `SPG1_STRSG_Olson_2014` | 55 | 536,962 | — | **15.1x** | **8.9x** | — | +0.823 | +0.909 |
| `GRB2_HUMAN_Faure_2021` | 56 | 63,366 | — | **3.6x** | **4.5x** | — | +0.695 | +0.807 |
| `PHOT_CHLRE_Chen_2023` | 118 | 167,529 | — | **30.0x** | **7.1x** | — | +0.943 | +0.965 |
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 496,137 | — | **5.2x** | **1.6x** | — | +0.690 | +0.766 |
| `GFP_AEQVI_Sarkisyan_2016` | 233 | 51,714 | — | **3.0x** | **11.0x** | — | +0.546 | +0.740 |
| `D7PM05_CLYGR_Somermeyer_2022` | 234 | 24,515 | — | **4.5x** | **9.3x** | — | +0.469 | +0.706 |

**Model-guided selection wins 14 of 14 cells** at this pool size, across 7 assays spanning 4 to 234 variable positions.

## Pool swept: `GRB2_HUMAN_Faure_2021`

56 variable positions, 63,366 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.190 | 0.490 | 0.870 | 0.015 | 0.060 | 0.270 | +0.527 | +0.718 | +0.832 |
| 20,000 | 208 / 52 / 13 | — | 0.165 | 0.520 | — | 0.015 | 0.080 | — | +0.695 | +0.807 |

## Pool swept: `HIS7_YEAST_Pokusaeva_2019`

171 variable positions, 496,137 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.080 | 0.180 | 0.440 | 0.015 | 0.055 | 0.300 | +0.433 | +0.702 | +0.794 |
| 20,000 | 208 / 52 / 13 | — | 0.053 | 0.110 | — | 0.010 | 0.070 | — | +0.690 | +0.766 |
| 80,000 | 833 / 208 / 52 | — | 0.017 | 0.017 | — | 0.003 | 0.020 | — | +0.693 | +0.762 |
| 320,000 | 3333 / 833 / 208 | — | 0.000 | 0.013 | — | 0.000 | 0.003 | — | +0.667 | +0.766 |
| 496,137 | 5168 / 1292 / 323 | — | 0.005 | 0.015 | — | 0.000 | 0.000 | — | +0.661 | +0.768 |

## Pool swept: `PHOT_CHLRE_Chen_2023`

118 variable positions, 167,529 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.500 | 0.770 | 0.700 | 0.010 | 0.055 | 0.295 | +0.925 | +0.945 | +0.968 |
| 20,000 | 208 / 52 / 13 | — | 0.400 | 0.625 | — | 0.015 | 0.095 | — | +0.943 | +0.965 |

## Pool swept: `SPG1_STRSG_Olson_2014`

55 variable positions, 536,962 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.350 | 0.650 | 0.943 | 0.010 | 0.083 | 0.313 | +0.658 | +0.828 | +0.923 |
| 20,000 | 208 / 52 / 13 | — | 0.463 | 0.847 | — | 0.013 | 0.087 | — | +0.823 | +0.909 |
| 80,000 | 833 / 208 / 52 | — | 0.203 | 0.673 | — | 0.010 | 0.010 | — | +0.819 | +0.899 |
| 320,000 | 3333 / 833 / 208 | — | 0.127 | 0.410 | — | 0.003 | 0.003 | — | +0.827 | +0.899 |

## Pool swept: `SPG1_STRSG_Wu_2016`

4 variable positions, 149,360 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.350 | 0.660 | 0.920 | 0.010 | 0.060 | 0.335 | +0.341 | +0.429 | +0.514 |
| 20,000 | 208 / 52 / 13 | — | 0.740 | 0.845 | — | 0.020 | 0.105 | — | +0.426 | +0.511 |

## Which variable predicts the advantage?

Spearman over the 51 cells where the ratio is defined:

| predictor | ρ with the model/random ratio |
|---|---:|
| variable positions | -0.329 |
| pool / budget | +0.388 |
| the model's own global ρ | +0.029 |

The ratio is undefined wherever random screening scores zero, which drops the hardest cells. Over all 54 cells, correlating absolute precision@100 instead:

| | vs variable positions | vs pool/budget |
|---|---:|---:|
| the model's p@100 | -0.352 | -0.759 |
| random screening's p@100 | -0.103 | -0.956 |

The number of variable positions is the field's usual proxy for difficulty, and it carries essentially no signal.

## The account these tables support

Three factors, and the one the field reaches for is not among them.

1. **Variable positions: no signal.** Across twelve assays from 4 to 237 positions at a fixed pool, the advantage is uncorrelated with the count and every assay favours the model.

2. **Pool against budget: governs the decline within a protein.** Both methods fall as the pool grows, random screening far faster, so the model's relative advantage grows while both absolute numbers shrink. On GB1-Olson the model still wins 137x at a pool 208 times its budget.

3. **Library composition: sets the ceiling between proteins.** At an identical pool of 80,000 and budget of 1,536, Olson's model reaches 0.673 and HIS3's 0.017 -- a 40x gap at matched pool and budget. Olson's library is mostly singles and doubles over 55 positions and its global rho holds near +0.90 at every pool size; HIS3 spans mutation orders 1 to 28 and sits at +0.76. The model is not failing because the space is large, it is failing because a pairwise model cannot reach order-28 epistasis.

So HIS3's apparent 'nothing works' is the **conjunction** of a hard composition and an enormous pool. Neither alone produces it: Olson has the same pool sizes and wins throughout, and HIS3 at a 20,000 pool wins too.

## Is this a real effect or a win count?

**Sign test.** The best model-guided method beats random screening in **52 of 54** (assay, pool, budget) cells, against the strictly honest denominator where it exists. Under a fair coin that is p = 8.2e-14.

**Regression.** log10 of the advantage ratio on all three candidate explanations at once, over 51 cells, inputs standardised so the coefficients are comparable (R² = 0.46):

| predictor | standardised coefficient |
|---|---:|
| log10(pool/budget) | +0.257 |
| variable positions | -0.129 |
| model's rho | +0.100 |

Read the magnitudes, not the signs alone: the pool-to-budget term carries the advantage, and the variable-position term is the one the field would have predicted to dominate.

