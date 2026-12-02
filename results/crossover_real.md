# Model-guided design against random screening on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, under the equal-read protocol: each method gets the same number of distinct oracle reads, nominates 100 variants, and is scored on precision@100 against the candidate pool's own true top 100. The model class is one-hot kernel ridge at order 1 and order 2 throughout, so nothing here turns on a feature choice.

Two things are varied, and they are different questions.

**Pool fixed at 20,000, across assays.** The scoring task is the same size in every row, so target rarity cannot separate them. This asks whether the number of variable positions -- the field's usual proxy for how hard a design problem is -- predicts anything.

**Pool swept on one assay at fixed budget.** Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget. This asks what happens when you insist on ranking an entire measured library rather than a library you could actually synthesise.

A dagger marks a cell where random screening scored below 0.01, so the ratio is a small-denominator artefact; read the absolute numbers instead.

## Pool fixed at 20,000, across assays

Sorted by the number of variable positions. The ratios are not ordered by it, and every one of them is above 1.

| assay | positions | library | B=384 ratio | B=1536 ratio | B=384 ρ | B=1536 ρ |
|---|---:|---:|---:|---:|---:|---:|
| `SPG1_STRSG_Wu_2016` | 4 | 149,360 | **41.7x** | **8.0x** | +0.440 | +0.524 |
| `CAPSD_AAV2S_Sinai_2021` | 28 | 42,328 | **11.0x** | **7.9x** | +0.664 | +0.803 |
| `SPG1_STRSG_Olson_2014` | 55 | 536,962 | **13.0x** | **12.5x** | +0.823 | +0.909 |
| `GRB2_HUMAN_Faure_2021` | 56 | 63,366 | **4.7x** | **6.9x** | +0.710 | +0.802 |
| `PABP_YEAST_Melamed_2013` | 75 | 37,708 | **5.0x** | **4.5x** | +0.730 | +0.859 |
| `PHOT_CHLRE_Chen_2023` | 118 | 167,529 | **30.0x** | **7.1x** | +0.943 | +0.965 |
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 496,137 | **5.2x** | **1.6x** | +0.690 | +0.766 |
| `RASK_HUMAN_Weng_2022_abundance` | 187 | 26,012 | **9.2x** | **7.6x** | +0.638 | +0.756 |
| `RASK_HUMAN_Weng_2022_binding-DARPin_K55` | 187 | 24,873 | **18.0x†** | **4.3x** | +0.808 | +0.881 |
| `Q6WV12_9MAXI_Somermeyer_2022` | 221 | 31,401 | **14.1x** | **11.5x** | +0.630 | +0.801 |
| `GFP_AEQVI_Sarkisyan_2016` | 233 | 51,714 | **3.0x** | **11.0x** | +0.546 | +0.740 |
| `D7PM05_CLYGR_Somermeyer_2022` | 234 | 24,515 | **4.5x** | **9.3x** | +0.469 | +0.706 |
| `Q8WTC7_9CNID_Somermeyer_2022` | 237 | 33,510 | **21.1x** | **10.1x** | +0.506 | +0.710 |

## Pool swept: `HIS7_YEAST_Pokusaeva_2019`

171 variable positions, 496,137 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=384 model | B=1536 model | B=384 random | B=1536 random | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 20,000 | 52 / 13 | 0.053 | 0.110 | 0.010 | 0.070 | +0.690 | +0.766 |
| 80,000 | 208 / 52 | 0.017 | 0.017 | 0.003 | 0.020 | +0.693 | +0.762 |

## Pool swept: `SPG1_STRSG_Olson_2014`

55 variable positions, 536,962 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=384 model | B=1536 model | B=384 random | B=1536 random | B=384 ρ | B=1536 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 13 / 3 | 0.640 | 0.943 | 0.083 | 0.313 | +0.826 | +0.922 |
| 20,000 | 52 / 13 | 0.403 | 0.833 | 0.013 | 0.087 | +0.823 | +0.909 |
| 80,000 | 208 / 52 | 0.203 | 0.673 | 0.010 | 0.010 | +0.819 | +0.899 |

## Which variable predicts the advantage?

Spearman over the 32 cells where the ratio is defined:

| predictor | ρ with the model/random ratio |
|---|---:|
| variable positions | -0.087 |
| pool / budget | +0.171 |
| the model's own global ρ | +0.012 |

The ratio is undefined wherever random screening scores zero, which drops the hardest cells. Over all 32 cells, correlating absolute precision@100 instead:

| | vs variable positions | vs pool/budget |
|---|---:|---:|
| the model's p@100 | -0.205 | -0.619 |
| random screening's p@100 | -0.097 | -0.888 |

The number of variable positions is the field's usual proxy for difficulty, and it carries essentially no signal.

