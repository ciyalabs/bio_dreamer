# Model-guided design against random screening on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, under the equal-read protocol: each method gets the same number of distinct oracle reads, nominates 100 variants, and is scored on precision@100 against the candidate pool's own true top 100. The model class is one-hot kernel ridge at order 1 and order 2 throughout, so nothing here turns on a feature choice.

Two things are varied, and they are different questions.

**Pool fixed at 20,000, across assays.** The scoring task is the same size in every row, so target rarity cannot separate them. This asks whether the number of variable positions -- the field's usual proxy for how hard a design problem is -- predicts anything.

**Pool swept on one assay at fixed budget.** Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget. This asks what happens when you insist on ranking an entire measured library rather than a library you could actually synthesise.

A dagger marks a cell where random screening scored below 0.01, so the ratio is a small-denominator artefact; read the absolute numbers instead.

## Pool fixed at 5,000, across 11 assays

Sorted by the number of variable positions. The scoring task is the same size in every row, so nothing here is target rarity.

| assay | positions | library | B=96 ratio | B=384 ratio | B=1536 ratio | B=96 ρ | B=384 ρ | B=1536 ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SPG1_STRSG_Wu_2016` | 4 | 149,360 | **36.5x** | **12.3x** | **2.7x** | +0.296 | +0.469 | +0.513 |
| `CAPSD_AAV2S_Sinai_2021` | 28 | 42,328 | **7.7x** | **5.9x** | **2.5x** | +0.464 | +0.704 | +0.853 |
| `SPG1_STRSG_Olson_2014` | 55 | 536,962 | **9.5x** | **9.0x** | **3.0x** | +0.676 | +0.826 | +0.922 |
| `GRB2_HUMAN_Faure_2021` | 56 | 63,366 | **16.8x** | **9.2x** | **3.4x** | +0.549 | +0.723 | +0.836 |
| `PABP_YEAST_Melamed_2013` | 75 | 37,708 | **10.0x** | **5.3x** | **2.2x** | +0.532 | +0.732 | +0.891 |
| `PHOT_CHLRE_Chen_2023` | 118 | 167,529 | **51.0x** | **17.4x** | **2.4x** | +0.907 | +0.943 | +0.970 |
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 496,137 | **3.8x** | **3.0x** | **1.6x** | +0.500 | +0.685 | +0.793 |
| `RASK_HUMAN_Weng_2022_abundance` | 187 | 26,012 | **13.5x** | **4.5x** | **2.7x** | +0.503 | +0.637 | +0.800 |
| `RASK_HUMAN_Weng_2022_binding-DARPin_K55` | 187 | 24,873 | **13.0x†** | **5.1x** | **2.9x** | +0.687 | +0.812 | +0.910 |
| `GFP_AEQVI_Sarkisyan_2016` | 233 | 51,714 | **5.7x** | **3.0x** | **1.8x** | +0.321 | +0.544 | +0.787 |
| `Q8WTC7_9CNID_Somermeyer_2022` | 237 | 33,510 | **15.8x** | **7.1x** | **3.0x** | +0.255 | +0.524 | +0.785 |

**Model-guided selection wins 33 of 33 cells** at this pool size, across 11 assays spanning 4 to 237 variable positions.

## Pool fixed at 20,000, across 13 assays

Sorted by the number of variable positions. The scoring task is the same size in every row, so nothing here is target rarity.

| assay | positions | library | B=96 ratio | B=384 ratio | B=1536 ratio | B=96 ρ | B=384 ρ | B=1536 ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SPG1_STRSG_Wu_2016` | 4 | 149,360 | — | **41.7x** | **8.0x** | — | +0.440 | +0.524 |
| `CAPSD_AAV2S_Sinai_2021` | 28 | 42,328 | — | **11.0x** | **7.9x** | — | +0.664 | +0.803 |
| `SPG1_STRSG_Olson_2014` | 55 | 536,962 | — | **13.0x** | **12.5x** | — | +0.823 | +0.909 |
| `GRB2_HUMAN_Faure_2021` | 56 | 63,366 | — | **4.7x** | **6.9x** | — | +0.710 | +0.802 |
| `PABP_YEAST_Melamed_2013` | 75 | 37,708 | — | **5.0x** | **4.5x** | — | +0.730 | +0.859 |
| `PHOT_CHLRE_Chen_2023` | 118 | 167,529 | — | **30.0x** | **7.1x** | — | +0.943 | +0.965 |
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 496,137 | — | **5.2x** | **1.6x** | — | +0.690 | +0.766 |
| `RASK_HUMAN_Weng_2022_abundance` | 187 | 26,012 | — | **9.2x** | **7.6x** | — | +0.638 | +0.756 |
| `RASK_HUMAN_Weng_2022_binding-DARPin_K55` | 187 | 24,873 | — | **18.0x†** | **4.3x** | — | +0.808 | +0.881 |
| `Q6WV12_9MAXI_Somermeyer_2022` | 221 | 31,401 | — | **14.1x** | **11.5x** | — | +0.630 | +0.801 |
| `GFP_AEQVI_Sarkisyan_2016` | 233 | 51,714 | — | **3.0x** | **11.0x** | — | +0.546 | +0.740 |
| `D7PM05_CLYGR_Somermeyer_2022` | 234 | 24,515 | — | **4.5x** | **9.3x** | — | +0.469 | +0.706 |
| `Q8WTC7_9CNID_Somermeyer_2022` | 237 | 33,510 | — | **21.1x** | **10.1x** | — | +0.506 | +0.710 |

**Model-guided selection wins 26 of 26 cells** at this pool size, across 13 assays spanning 4 to 237 variable positions.

## Pool swept: `CAPSD_AAV2S_Sinai_2021`

28 variable positions, 42,328 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.120 | 0.320 | 0.790 | 0.020 | 0.060 | 0.325 | +0.464 | +0.704 | +0.853 |
| 20,000 | 208 / 52 / 13 | — | 0.140 | 0.475 | — | 0.015 | 0.060 | — | +0.664 | +0.803 |

## Pool swept: `GFP_AEQVI_Sarkisyan_2016`

233 variable positions, 51,714 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.085 | 0.130 | 0.720 | 0.030 | 0.055 | 0.390 | +0.321 | +0.544 | +0.787 |
| 20,000 | 208 / 52 / 13 | — | 0.045 | 0.310 | — | 0.010 | 0.035 | — | +0.546 | +0.740 |

## Pool swept: `GRB2_HUMAN_Faure_2021`

56 variable positions, 63,366 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.215 | 0.490 | 0.895 | 0.015 | 0.060 | 0.270 | +0.549 | +0.723 | +0.836 |
| 20,000 | 208 / 52 / 13 | — | 0.125 | 0.550 | — | 0.015 | 0.080 | — | +0.710 | +0.802 |

## Pool swept: `HIS7_YEAST_Pokusaeva_2019`

171 variable positions, 496,137 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.050 | 0.160 | 0.460 | 0.015 | 0.055 | 0.300 | +0.500 | +0.685 | +0.793 |
| 20,000 | 208 / 52 / 13 | — | 0.053 | 0.110 | — | 0.010 | 0.070 | — | +0.690 | +0.766 |
| 80,000 | 833 / 208 / 52 | — | 0.017 | 0.017 | — | 0.003 | 0.020 | — | +0.693 | +0.762 |
| 320,000 | 3333 / 833 / 208 | — | 0.000 | 0.013 | — | 0.000 | 0.003 | — | +0.667 | +0.766 |
| 496,137 | 5168 / 1292 / 323 | — | 0.005 | 0.015 | — | 0.000 | 0.000 | — | +0.661 | +0.768 |

## Pool swept: `PABP_YEAST_Melamed_2013`

75 variable positions, 37,708 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.100 | 0.275 | 0.725 | 0.010 | 0.070 | 0.325 | +0.532 | +0.732 | +0.891 |
| 20,000 | 208 / 52 / 13 | — | 0.110 | 0.310 | — | 0.010 | 0.070 | — | +0.730 | +0.859 |

## Pool swept: `PHOT_CHLRE_Chen_2023`

118 variable positions, 167,529 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.510 | 0.760 | 0.705 | 0.010 | 0.055 | 0.295 | +0.907 | +0.943 | +0.970 |
| 20,000 | 208 / 52 / 13 | — | 0.400 | 0.625 | — | 0.015 | 0.095 | — | +0.943 | +0.965 |

## Pool swept: `Q8WTC7_9CNID_Somermeyer_2022`

237 variable positions, 33,510 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.315 | 0.445 | 0.835 | 0.020 | 0.065 | 0.290 | +0.255 | +0.524 | +0.785 |
| 20,000 | 208 / 52 / 13 | — | 0.645 | 0.900 | — | 0.035 | 0.090 | — | +0.506 | +0.710 |

## Pool swept: `RASK_HUMAN_Weng_2022_abundance`

187 variable positions, 26,012 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.135 | 0.325 | 0.820 | 0.010 | 0.080 | 0.310 | +0.503 | +0.637 | +0.800 |
| 20,000 | 208 / 52 / 13 | — | 0.260 | 0.605 | — | 0.035 | 0.080 | — | +0.638 | +0.756 |

## Pool swept: `RASK_HUMAN_Weng_2022_binding-DARPin_K55`

187 variable positions, 24,873 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.155 | 0.405 | 0.820 | 0.005 | 0.080 | 0.290 | +0.687 | +0.812 | +0.910 |
| 20,000 | 208 / 52 / 13 | — | 0.165 | 0.350 | — | 0.005 | 0.080 | — | +0.808 | +0.881 |

## Pool swept: `SPG1_STRSG_Olson_2014`

55 variable positions, 536,962 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.275 | 0.640 | 0.943 | 0.010 | 0.083 | 0.313 | +0.676 | +0.826 | +0.922 |
| 20,000 | 208 / 52 / 13 | — | 0.403 | 0.833 | — | 0.013 | 0.087 | — | +0.823 | +0.909 |
| 80,000 | 833 / 208 / 52 | — | 0.203 | 0.673 | — | 0.010 | 0.010 | — | +0.819 | +0.899 |
| 320,000 | 3333 / 833 / 208 | — | 0.127 | 0.410 | — | 0.003 | 0.003 | — | +0.827 | +0.899 |

## Pool swept: `SPG1_STRSG_Wu_2016`

4 variable positions, 149,360 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=96 random | B=384 random | B=1536 random | B=96 ρ | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 | 0.365 | 0.720 | 0.920 | 0.010 | 0.060 | 0.335 | +0.296 | +0.469 | +0.513 |
| 20,000 | 208 / 52 / 13 | — | 0.510 | 0.835 | — | 0.020 | 0.105 | — | +0.440 | +0.524 |

## Which variable predicts the advantage?

Spearman over the 66 cells where the ratio is defined:

| predictor | ρ with the model/random ratio |
|---|---:|
| variable positions | -0.167 |
| pool / budget | +0.481 |
| the model's own global ρ | -0.105 |

The ratio is undefined wherever random screening scores zero, which drops the hardest cells. Over all 69 cells, correlating absolute precision@100 instead:

| | vs variable positions | vs pool/budget |
|---|---:|---:|
| the model's p@100 | -0.167 | -0.742 |
| random screening's p@100 | +0.010 | -0.946 |

The number of variable positions is the field's usual proxy for difficulty, and it carries essentially no signal.

## The account these tables support

Three factors, and the one the field reaches for is not among them.

1. **Variable positions: no signal.** Across twelve assays from 4 to 237 positions at a fixed pool, the advantage is uncorrelated with the count and every assay favours the model.

2. **Pool against budget: governs the decline within a protein.** Both methods fall as the pool grows, random screening far faster, so the model's relative advantage grows while both absolute numbers shrink. On GB1-Olson the model still wins 137x at a pool 208 times its budget.

3. **Library composition: sets the ceiling between proteins.** At an identical pool of 80,000 and budget of 1,536, Olson's model reaches 0.673 and HIS3's 0.017 -- a 40x gap at matched pool and budget. Olson's library is mostly singles and doubles over 55 positions and its global rho holds near +0.90 at every pool size; HIS3 spans mutation orders 1 to 28 and sits at +0.76. The model is not failing because the space is large, it is failing because a pairwise model cannot reach order-28 epistasis.

So HIS3's apparent 'nothing works' is the **conjunction** of a hard composition and an enormous pool. Neither alone produces it: Olson has the same pool sizes and wins throughout, and HIS3 at a 20,000 pool wins too.

