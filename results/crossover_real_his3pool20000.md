# The crossover on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, with exactly 20,000 sampled as the candidate pool. The pool is held at the same size as the Potts sweep in `results/crossover_decomposition.md`, so the real and synthetic curves are directly comparable and any difference is attributable to real epistasis rather than to library size.

Ratio is the best model-guided method over random screening at the same count of distinct oracle reads. Mean of 3 seeds.

| assay | variable positions | variants | B=384 ratio | B=1536 ratio | B=384 random p@100 | B=1536 random p@100 |
|---|---:|---:|---:|---:|---:|---:|
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 496,137 | **5.2x** | **1.6x** | 0.010 | 0.070 |

A ratio above 1 means modelling pays. Where random screening scores 0.000 the ratio is undefined and shown as a dash: neither approach finds anything, which is itself the finding at that scale.

