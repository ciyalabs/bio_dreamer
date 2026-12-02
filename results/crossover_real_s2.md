# The crossover on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, with exactly 20,000 sampled as the candidate pool. The pool is held at the same size as the Potts sweep in `results/crossover_decomposition.md`, so the real and synthetic curves are directly comparable and any difference is attributable to real epistasis rather than to library size.

Ratio is the best model-guided method over random screening at the same count of distinct oracle reads. Mean of 2 seeds.

| assay | variable positions | variants | B=384 ratio | B=1536 ratio | B=384 random p@100 | B=1536 random p@100 |
|---|---:|---:|---:|---:|---:|---:|
| `CAPSD_AAV2S_Sinai_2021` | 28 | 42,328 | **11.0x** | **7.9x** | 0.015 | 0.060 |
| `GRB2_HUMAN_Faure_2021` | 56 | 63,366 | **4.7x** | **6.9x** | 0.015 | 0.080 |
| `PABP_YEAST_Melamed_2013` | 75 | 37,708 | **5.0x** | **4.5x** | 0.010 | 0.070 |
| `Q6WV12_9MAXI_Somermeyer_2022` | 221 | 31,401 | **14.1x** | **11.5x** | 0.025 | 0.065 |
| `Q8WTC7_9CNID_Somermeyer_2022` | 237 | 33,510 | **21.1x** | **10.1x** | 0.035 | 0.090 |

A ratio above 1 means modelling pays. Where random screening scores 0.000 the ratio is undefined and shown as a dash: neither approach finds anything, which is itself the finding at that scale.

