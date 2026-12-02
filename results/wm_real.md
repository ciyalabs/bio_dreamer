# Does the world-model verdict hold on a real protein?

`results/wm_objectives.md` ablated the proposal's objectives on a synthetic Potts landscape and found the inverse-dynamics anchor costs about 0.06 precision@100, the full stack losing at every SIGReg weight across three decades, and SIGReg alone inside the noise. Potts couplings are exactly pairwise and real epistasis is not, so that is too weak a place to retire a proposal's central idea.

HIS3 (`HIS7_YEAST_Pokusaeva_2019`): 496,137 measured variants over **171 positions**, orders 1-28, held-out 20,000. The dynamics and inverse objectives are self-supervised on single-substitution pairs and need no fitness label, so they transfer unchanged. Encoder width d=128, 3 seeds, equal optimiser steps at every budget.

| N measured | additive-ridge | factorised-r32 | direct | dyn | inv | sig0.1 | all-sig0.1 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8,000 | 0.010 | 0.010 | 0.010 | — | 0.003 | 0.023 | 0.010 |

Paired against `direct`, the reward loss alone, within each (seed, budget) cell:

| arm | mean Δ p@100 | cells > 0 | Wilcoxon p |
|---|---:|---:|---:|
| inv | -0.0067 | 0/3 | n/a |
| sig0.1 | +0.0133 | 3/3 | n/a |
| all-sig0.1 | +0.0000 | 0/3 | n/a |

**precision@100 is quantised at 0.01 on this landscape** — one variant in a hundred — so with three seeds a paired delta can only be a multiple of 0.01 and small effects are invisible. Global Spearman has no such floor, and here it is where the damage shows:

| arm | mean ρ | mean Δ ρ vs `direct` | cells > 0 |
|---|---:|---:|---:|
| `direct` (baseline) | +0.789 | — | — |
| `inv` | +0.469 | -0.319 | 0/3 |
| `sig0.1` | +0.779 | -0.010 | 1/3 |
| `all-sig0.1` | +0.703 | -0.086 | 0/3 |

So on a real protein the inverse anchor costs **0.32 of global Spearman** and the full stack about 0.09, while the isotropy penalty alone costs nothing and gains precision. On the synthetic landscape the anchor left Spearman roughly intact and cost only the top of the list; here it degrades the ranking everywhere. That is the clearest evidence in Phase 10, and it is only visible on data whose epistasis the model class cannot represent.


6 of the 14 runs were recovered from shard stdout rather than a results file, because `wm_real.py` writes its JSON only after its whole budget loop and the shards were still fitting their last arm. The printed line carries the same numbers.


Reference rows for contrast: `additive-ridge` +0.797, `factorised-r32` +0.745. A model can rank the whole landscape well and still put nothing from the true top 100 in its own top 100, which is the disagreement Phase 9 was about.

