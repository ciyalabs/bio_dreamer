# The crossover on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, with exactly 20,000 sampled as the candidate pool. The pool is held at the same size as the Potts sweep in `results/crossover_decomposition.md`, so the real and synthetic curves are directly comparable and any difference is attributable to real epistasis rather than to library size.

Ratio is the best model-guided method over random screening at the same count of distinct oracle reads. Mean of 2 seeds.

| assay | variable positions | variants | B=6144 ratio | B=6144 random p@100 |
|---|---:|---:|---:|---:|
| `SPG1_STRSG_Wu_2016` | 4 | 149,360 | **2.4x** | 0.325 |
| `CAPSD_AAV2S_Sinai_2021` | 28 | 42,328 | **1.7x** | 0.365 |
| `PHOT_CHLRE_Chen_2023` | 118 | 167,529 | **1.8x** | 0.360 |
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 496,137 | **1.1x** | 0.280 |
| `GFP_AEQVI_Sarkisyan_2016` | 233 | 51,714 | **2.8x** | 0.275 |
| `Q8WTC7_9CNID_Somermeyer_2022` | 237 | 33,510 | **3.4x** | 0.285 |

A ratio above 1 means modelling pays. Where random screening scores 0.000 the ratio is undefined and shown as a dash: neither approach finds anything, which is itself the finding at that scale.

