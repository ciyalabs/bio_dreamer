# The crossover on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, with exactly 5,000 sampled as the candidate pool. The pool is held at the same size as the Potts sweep in `results/crossover_decomposition.md`, so the real and synthetic curves are directly comparable and any difference is attributable to real epistasis rather than to library size.

Ratio is the best model-guided method over random screening at the same count of distinct oracle reads. Mean of 2 seeds.

| assay | variable positions | variants | B=96 ratio | B=384 ratio | B=1536 ratio | B=96 random p@100 | B=384 random p@100 | B=1536 random p@100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SPG1_STRSG_Wu_2016` | 4 | 149,360 | **35.0x** | **11.1x** | **2.7x** | 0.010 | 0.060 | 0.335 |
| `PABP_YEAST_Melamed_2013` | 75 | 37,708 | **14.0x** | **5.9x** | **2.4x** | 0.010 | 0.070 | 0.325 |
| `RASK_HUMAN_Weng_2022_binding-DARPin_K55` | 187 | 24,873 | **18.0x** | **5.1x** | **2.9x** | 0.005 | 0.080 | 0.290 |
| `A4GRB6_PSEAI_Chen_2020` | 266 | 5,004 | **9.2x** | **5.6x** | **1.6x** | 0.015 | 0.070 | 0.375 |
| `MET_HUMAN_Estevam_2023` | 287 | 5,393 | **2.2x** | **1.3x** | **1.4x** | 0.020 | 0.095 | 0.325 |
| `CCR5_HUMAN_Gill_2023` | 323 | 6,137 | **2.2x** | **1.2x** | **1.4x** | 0.025 | 0.090 | 0.325 |
| `OXDA_RHOTO_Vanella_2023_activity` | 364 | 6,396 | **2.8x** | **2.3x** | **1.4x** | 0.025 | 0.065 | 0.315 |
| `KCNJ2_MOUSE_Coyote-Maestas_2022_function` | 391 | 6,963 | **1.8x** | **1.7x** | **1.2x** | 0.030 | 0.065 | 0.310 |
| `P53_HUMAN_Giacomelli_2018_Null_Etoposide` | 393 | 7,467 | **3.5x** | **3.0x** | **2.0x** | 0.030 | 0.060 | 0.275 |
| `PPM1D_HUMAN_Miller_2022` | 420 | 7,889 | **3.3x** | **4.2x** | **2.0x** | 0.020 | 0.030 | 0.250 |
| `HXK4_HUMAN_Gersing_2023_abundance` | 463 | 8,396 | **3.5x** | **2.2x** | **1.2x** | 0.010 | 0.060 | 0.335 |
| `I6TAH8_I68A0_Doud_2015` | 498 | 9,462 | **15.5x** | **2.9x** | **2.0x** | 0.015 | 0.095 | 0.315 |
| `S22A1_HUMAN_Yee_2023_abundance` | 547 | 9,803 | **4.8x** | **1.7x** | **1.5x** | 0.030 | 0.090 | 0.340 |
| `C6KNH7_9INFA_Lee_2018` | 566 | 10,754 | **5.5x** | **1.8x** | **1.8x** | 0.010 | 0.085 | 0.305 |
| `MTHR_HUMAN_Weile_2021` | 656 | 12,464 | **4.5x** | **1.5x** | **1.2x** | 0.010 | 0.085 | 0.350 |
| `HSP82_YEAST_Flynn_2019` | 707 | 13,294 | **6.0x** | **3.5x** | **1.2x** | 0.015 | 0.055 | 0.355 |
| `MSH2_HUMAN_Jia_2020` | 934 | 16,749 | **3.3x** | **2.3x** | **1.3x** | 0.020 | 0.065 | 0.330 |

A ratio above 1 means modelling pays. Where random screening scores 0.000 the ratio is undefined and shown as a dash: neither approach finds anything, which is itself the finding at that scale.

