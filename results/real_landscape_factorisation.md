# Does the factorised model do better on real landscapes than on Potts?

Same three model classes as `results/surrogate_scaling_r32.md`, on the combinatorially complete landscapes with their real measured fitness. The factorised model ties one embedding per (site, residue) across all of that site's couplings; Potts draws every pair's coupling independently and so rewards that tying not at all, while a real protein's couplings share physics and might. Spearman on held-out variants, mean of 3 seeds.

| landscape | sites | N | additive | pairwise | factorised-r8 | factorised-r32 |
|---|---:|---:|---:|---:|---:|---:|
| GB1 | 4 | 500 | +0.428 | +0.405 | +0.232 | +0.252 |
| GB1 | 4 | 2000 | +0.478 | +0.304 | +0.245 | +0.140 |
| GB1 | 4 | 8000 | +0.504 | +0.335 | +0.343 | +0.323 |
| TrpB4 | 4 | 500 | +0.239 | +0.238 | +0.165 | +0.192 |
| TrpB4 | 4 | 2000 | +0.261 | +0.220 | +0.207 | +0.139 |
| TrpB4 | 4 | 8000 | +0.265 | +0.253 | +0.264 | +0.250 |
| DHFR | 9 | 500 | +0.202 | +0.200 | +0.205 | +0.194 |
| DHFR | 9 | 2000 | +0.209 | +0.237 | +0.240 | +0.237 |
| DHFR | 9 | 8000 | +0.216 | +0.258 | +0.258 | +0.258 |

The comparison that matters is the GAP between `pairwise` and the best `factorised` column, against the same gap on Potts. A real protein narrowing it supports the shared-physics reading; the gap holding supports the tying assumption simply being wrong.

