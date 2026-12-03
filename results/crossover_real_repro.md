# The crossover on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, with exactly 20,000 sampled as the candidate pool. The pool is held at the same size as the Potts sweep in `results/crossover_decomposition.md`, so the real and synthetic curves are directly comparable and any difference is attributable to real epistasis rather than to library size.

Ratio is the best model-guided method over random screening at the same count of distinct oracle reads. Mean of 2 seeds.

| assay | variable positions | variants | B=384 ratio | B=1536 ratio | B=384 random p@100 | B=1536 random p@100 |
|---|---:|---:|---:|---:|---:|---:|
| `SPG1_STRSG_Wu_2016` | 4 | 149,360 | **48.3x** | **8.1x** | 0.020 | 0.105 |
| `CAPSD_AAV2S_Sinai_2021` | 28 | 42,328 | **10.8x** | **8.9x** | 0.015 | 0.060 |
| `SPG1_STRSG_Olson_2014` | 55 | 536,962 | **29.0x** | **14.8x** | 0.010 | 0.060 |
| `GRB2_HUMAN_Faure_2021` | 56 | 63,366 | **6.7x** | **6.5x** | 0.015 | 0.080 |
| `PABP_YEAST_Melamed_2013` | 75 | 37,708 | **3.5x** | **3.1x** | 0.010 | 0.070 |
| `PHOT_CHLRE_Chen_2023` | 118 | 167,529 | **28.5x** | **7.0x** | 0.015 | 0.095 |
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 496,137 | **3.2x** | **2.3x** | 0.015 | 0.075 |
| `RASK_HUMAN_Weng_2022_binding-DARPin_K55` | 187 | 24,873 | **23.0x** | **4.4x** | 0.005 | 0.080 |
| `RASK_HUMAN_Weng_2022_abundance` | 187 | 26,012 | **7.2x** | **6.4x** | 0.035 | 0.080 |
| `Q6WV12_9MAXI_Somermeyer_2022` | 221 | 31,401 | **8.4x** | **11.4x** | 0.025 | 0.065 |
| `GFP_AEQVI_Sarkisyan_2016` | 233 | 51,714 | **3.5x** | **9.5x** | 0.010 | 0.035 |
| `D7PM05_CLYGR_Somermeyer_2022` | 234 | 24,515 | **7.0x** | **9.2x** | 0.010 | 0.050 |
| `Q8WTC7_9CNID_Somermeyer_2022` | 237 | 33,510 | **13.3x** | **9.6x** | 0.035 | 0.090 |

A ratio above 1 means modelling pays. Where random screening scores 0.000 the ratio is undefined and shown as a dash: neither approach finds anything, which is itself the finding at that scale.

