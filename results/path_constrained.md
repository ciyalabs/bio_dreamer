# Does planning help once the campaign must walk rather than teleport?

Budget 1000 distinct oracle reads for every arm, including the 500+singles spent fitting the shared pairwise surrogate. An intermediate counts as viable at >= 10% of wild-type fitness. Lookahead depth 3. Mean of 5 seeds.

`unconstrained` is what H4 tested: propose anything, no path, no viability. The other two must walk from the wild type through viable intermediates.

| landscape | optimum | wild type | unconstrained | greedy-path | lookahead-path |
|---|---:|---:|---:|---:|---:|
| GB1 | 8.762 | 1.000 | 7.599 | 5.772 | 5.367 |
| TrpB4 | 1.000 | 0.408 | 0.786 | 0.753 | 0.711 |

Mean steps actually taken (how far up the landscape each walk got):

| landscape | greedy-path | lookahead-path |
|---|---:|---:|
| GB1 | 3.0 | 24.0 |
| TrpB4 | 2.0 | 24.0 |

