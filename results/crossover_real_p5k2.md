# The crossover on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, with exactly 5,000 sampled as the candidate pool. The pool is held at the same size as the Potts sweep in `results/crossover_decomposition.md`, so the real and synthetic curves are directly comparable and any difference is attributable to real epistasis rather than to library size.

Ratio is the best model-guided method over random screening at the same count of distinct oracle reads. Mean of 2 seeds.

| assay | variable positions | variants | B=96 ratio | B=384 ratio | B=1536 ratio | B=96 random p@100 | B=384 random p@100 | B=1536 random p@100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `F7YBW8_MESOW_Ding_2023` | 10 | 7,922 | **19.2x** | **14.1x** | **2.7x** | 0.015 | 0.065 | 0.310 |
| `A4_HUMAN_Seuma_2022` | 42 | 14,811 | — | **15.5x** | **2.6x** | 0.000 | 0.040 | 0.340 |
| `POLG_PESV_Tsuboyama_2023_2MXD` | 53 | 5,130 | — | **6.4x** | **3.5x** | 0.000 | 0.085 | 0.280 |
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 496,137 | **6.2x** | **3.2x** | **1.5x** | 0.015 | 0.055 | 0.300 |
| `Q6WV12_9MAXI_Somermeyer_2022` | 221 | 31,401 | **3.5x** | **9.2x** | **3.3x** | 0.010 | 0.060 | 0.285 |
| `GFP_AEQVI_Sarkisyan_2016` | 233 | 51,714 | **6.2x** | **4.2x** | **1.7x** | 0.030 | 0.055 | 0.390 |
| `AMIE_PSEAE_Wrenbeck_2017` | 341 | 6,227 | **11.5x** | **3.6x** | **1.8x** | 0.010 | 0.075 | 0.310 |
| `HEM3_HUMAN_Loggerenberg_2023` | 342 | 5,689 | **1.9x** | **2.3x** | **1.3x** | 0.030 | 0.065 | 0.295 |
| `MK01_HUMAN_Brenan_2016` | 359 | 6,809 | **4.8x** | **4.5x** | **1.6x** | 0.030 | 0.050 | 0.265 |
| `P53_HUMAN_Giacomelli_2018_WT_Nutlin` | 393 | 7,467 | **4.2x** | **1.8x** | **1.6x** | 0.015 | 0.085 | 0.375 |
| `PRKN_HUMAN_Clausen_2023` | 465 | 8,756 | **24.0x** | **7.0x** | **2.1x** | 0.005 | 0.075 | 0.325 |
| `A0A140D2T1_ZIKV_Sourisseau_2019` | 504 | 9,576 | **3.5x** | **4.0x** | **2.7x** | 0.010 | 0.055 | 0.245 |
| `S22A1_HUMAN_Yee_2023_activity` | 547 | 10,094 | **4.2x** | **1.8x** | **1.7x** | 0.020 | 0.065 | 0.305 |
| `CBS_HUMAN_Sun_2020` | 549 | 7,217 | **5.0x** | **2.3x** | **1.5x** | 0.005 | 0.060 | 0.315 |
| `SC6A4_HUMAN_Young_2021` | 612 | 11,576 | **3.1x** | **2.4x** | **1.4x** | 0.030 | 0.045 | 0.290 |
| `Q2N0S5_9HIV1_Haddox_2018` | 670 | 12,729 | **4.8x** | **2.6x** | **1.8x** | 0.025 | 0.065 | 0.300 |
| `POLG_DEN26_Suphatrakul_2023` | 900 | 16,897 | **11.0x** | **2.4x** | **1.6x** | 0.005 | 0.090 | 0.285 |

A ratio above 1 means modelling pays. Where random screening scores 0.000 the ratio is undefined and shown as a dash: neither approach finds anything, which is itself the finding at that scale.

