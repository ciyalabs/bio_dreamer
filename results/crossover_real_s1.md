# The crossover on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, with exactly 20,000 sampled as the candidate pool. The pool is held at the same size as the Potts sweep in `results/crossover_decomposition.md`, so the real and synthetic curves are directly comparable and any difference is attributable to real epistasis rather than to library size.

Ratio is the best model-guided method over random screening at the same count of distinct oracle reads. Mean of 2 seeds.

| assay | variable positions | variants | B=384 ratio | B=1536 ratio | B=384 random p@100 | B=1536 random p@100 |
|---|---:|---:|---:|---:|---:|---:|
| `SPG1_STRSG_Wu_2016` | 4 | 149,360 | **41.7x** | **8.0x** | 0.020 | 0.105 |
| `SPG1_STRSG_Olson_2014` | 55 | 536,962 | **19.5x** | **15.7x** | 0.010 | 0.060 |
| `RASK_HUMAN_Weng_2022_binding-DARPin_K55` | 187 | 24,873 | **18.0x** | **4.3x** | 0.005 | 0.080 |
| `RASK_HUMAN_Weng_2022_abundance` | 187 | 26,012 | **9.2x** | **7.6x** | 0.035 | 0.080 |

A ratio above 1 means modelling pays. Where random screening scores 0.000 the ratio is undefined and shown as a dash: neither approach finds anything, which is itself the finding at that scale.

