# The crossover on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, with exactly 5,000 sampled as the candidate pool. The pool is held at the same size as the Potts sweep in `results/crossover_decomposition.md`, so the real and synthetic curves are directly comparable and any difference is attributable to real epistasis rather than to library size.

Ratio is the best model-guided method over random screening at the same count of distinct oracle reads. Mean of 2 seeds.

| assay | variable positions | variants | B=96 ratio | B=384 ratio | B=1536 ratio | B=96 random p@100 | B=384 random p@100 | B=1536 random p@100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `CAPSD_AAV2S_Sinai_2021` | 28 | 42,328 | **4.7x** | **3.8x** | **2.5x** | 0.020 | 0.060 | 0.325 |
| `YAP1_HUMAN_Araya_2012` | 34 | 10,075 | **13.2x** | **6.8x** | **2.3x** | 0.025 | 0.080 | 0.370 |
| `HECD1_HUMAN_Tsuboyama_2023_3DKM` | 72 | 5,586 | — | **5.3x** | **3.1x** | 0.000 | 0.095 | 0.310 |
| `DLG4_HUMAN_Faure_2021` | 84 | 6,976 | **6.8x** | **1.8x** | **2.1x** | 0.020 | 0.115 | 0.320 |
| `PHOT_CHLRE_Chen_2023` | 118 | 167,529 | **50.0x** | **17.5x** | **2.4x** | 0.010 | 0.055 | 0.295 |
| `RASK_HUMAN_Weng_2022_abundance` | 187 | 26,012 | **17.0x** | **4.9x** | **2.6x** | 0.010 | 0.080 | 0.310 |
| `OXDA_RHOTO_Vanella_2023_expression` | 364 | 6,769 | **8.5x** | **2.4x** | **2.0x** | 0.010 | 0.070 | 0.285 |
| `PTEN_HUMAN_Matreyek_2021` | 383 | 5,083 | **1.2x** | **2.4x** | **1.4x** | 0.035 | 0.055 | 0.310 |
| `P53_HUMAN_Giacomelli_2018_Null_Nutlin` | 393 | 7,467 | **4.6x** | **2.9x** | **2.2x** | 0.025 | 0.075 | 0.305 |
| `LGK_LIPST_Klesmith_2015` | 439 | 7,890 | **9.5x** | **2.7x** | **1.5x** | 0.020 | 0.075 | 0.305 |
| `HXK4_HUMAN_Gersing_2022_activity` | 464 | 8,570 | **5.7x** | **3.9x** | **1.4x** | 0.015 | 0.065 | 0.355 |
| `CP2C9_HUMAN_Amorosi_2021_activity` | 477 | 6,142 | **11.0x** | **2.0x** | **1.9x** | 0.015 | 0.070 | 0.300 |
| `NCAP_I34A1_Doud_2015` | 498 | 9,462 | **8.0x** | **1.7x** | **2.1x** | 0.010 | 0.105 | 0.265 |
| `SHOC2_HUMAN_Kwon_2022` | 578 | 10,972 | **4.0x** | **1.5x** | **1.3x** | 0.025 | 0.100 | 0.330 |
| `A0A192B1T2_9HIV1_Haddox_2018` | 662 | 12,577 | **7.0x** | **3.7x** | **2.3x** | 0.015 | 0.070 | 0.255 |
| `A4D664_9INFA_Soh_2019` | 759 | 14,421 | **3.8x** | **3.3x** | **1.7x** | 0.030 | 0.085 | 0.360 |
| `HMDH_HUMAN_Jiang_2019` | 887 | 16,853 | **4.7x** | **2.0x** | **1.1x** | 0.020 | 0.075 | 0.315 |

A ratio above 1 means modelling pays. Where random screening scores 0.000 the ratio is undefined and shown as a dash: neither approach finds anything, which is itself the finding at that scale.

