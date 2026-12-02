# The crossover on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, with exactly 5,000 sampled as the candidate pool. The pool is held at the same size as the Potts sweep in `results/crossover_decomposition.md`, so the real and synthetic curves are directly comparable and any difference is attributable to real epistasis rather than to library size.

Ratio is the best model-guided method over random screening at the same count of distinct oracle reads. Mean of 2 seeds.

| assay | variable positions | variants | B=96 ratio | B=384 ratio | B=1536 ratio | B=96 random p@100 | B=384 random p@100 | B=1536 random p@100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `F7YBW8_MESOW_Aakre_2015` | 4 | 9,192 | **36.2x** | **13.1x** | **3.3x** | 0.020 | 0.085 | 0.285 |
| `SPG1_STRSG_Olson_2014` | 55 | 536,962 | **20.5x** | **5.6x** | **2.9x** | 0.010 | 0.100 | 0.320 |
| `GRB2_HUMAN_Faure_2021` | 56 | 63,366 | **15.0x** | **9.9x** | **3.3x** | 0.015 | 0.060 | 0.270 |
| `D7PM05_CLYGR_Somermeyer_2022` | 234 | 24,515 | **4.5x** | **2.9x** | **2.6x** | 0.020 | 0.060 | 0.275 |
| `Q8WTC7_9CNID_Somermeyer_2022` | 237 | 33,510 | **13.8x** | **7.2x** | **2.9x** | 0.020 | 0.065 | 0.290 |
| `R1AB_SARS2_Flynn_2022` | 303 | 5,725 | **1.6x** | **1.6x** | **1.3x** | 0.045 | 0.090 | 0.280 |
| `PAI1_HUMAN_Huttinger_2021` | 379 | 5,345 | **2.1x** | **1.8x** | **1.4x** | 0.030 | 0.080 | 0.300 |
| `KCNJ2_MOUSE_Coyote-Maestas_2022_surface` | 391 | 6,917 | **7.8x** | **2.4x** | **1.6x** | 0.015 | 0.070 | 0.265 |
| `PTEN_HUMAN_Mighell_2018` | 403 | 7,260 | **4.5x** | **1.4x** | **1.1x** | 0.010 | 0.090 | 0.315 |
| `ADRB2_HUMAN_Jones_2020` | 412 | 7,800 | **3.1x** | **2.7x** | **1.3x** | 0.025 | 0.065 | 0.340 |
| `CP2C9_HUMAN_Amorosi_2021_abundance` | 486 | 6,370 | **4.0x** | **1.6x** | **1.6x** | 0.020 | 0.075 | 0.245 |
| `PPARG_HUMAN_Majithia_2016` | 504 | 9,576 | **4.0x** | **2.5x** | **2.3x** | 0.025 | 0.080 | 0.295 |
| `A0A2Z5U3Z0_9INFA_Doud_2016` | 564 | 10,715 | **6.5x** | **3.5x** | **1.9x** | 0.010 | 0.080 | 0.310 |
| `ENV_HV1BR_Haddox_2016` | 677 | 12,863 | **5.0x** | 0.89x | **1.4x** | 0.010 | 0.120 | 0.255 |
| `RDRP_I33A0_Li_2023` | 754 | 12,003 | **4.5x** | **1.9x** | **1.7x** | 0.015 | 0.095 | 0.260 |
| `POLG_CXB3N_Mattenberger_2021` | 851 | 15,711 | **5.2x** | **5.3x** | **1.6x** | 0.025 | 0.035 | 0.370 |
| `CAS9_STRP1_Spencer_2017_positive` | 1368 | 8,117 | **2.0x** | **2.2x** | **1.3x** | 0.015 | 0.065 | 0.280 |

A ratio above 1 means modelling pays. Where random screening scores 0.000 the ratio is undefined and shown as a dash: neither approach finds anything, which is itself the finding at that scale.

