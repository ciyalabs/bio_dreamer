# Does the world-model verdict hold on a real protein?

`results/wm_objectives.md` ablated the proposal's objectives on a synthetic Potts landscape and found the inverse-dynamics anchor costs about 0.06 precision@100, the full stack losing at every SIGReg weight across three decades, and SIGReg alone inside the noise. Potts couplings are exactly pairwise and real epistasis is not, so that is too weak a place to retire a proposal's central idea.

HIS3 (`HIS7_YEAST_Pokusaeva_2019`): 496,137 measured variants over **171 positions**, orders 1-28, held-out 20,000. The dynamics and inverse objectives are self-supervised on single-substitution pairs and need no fitness label, so they transfer unchanged. Encoder width d=128, 3 seeds, equal optimiser steps at every budget.

| N measured | additive-ridge | factorised-r32 | direct | dyn | inv | sig0.1 | all-sig0.1 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8,000 | 0.010 | 0.010 | 0.010 | — | 0.003 | 0.023 | — |

Paired against `direct`, the reward loss alone, within each (seed, budget) cell:

| arm | mean Δ p@100 | cells > 0 | Wilcoxon p |
|---|---:|---:|---:|
| inv | -0.0067 | 0/3 | n/a |
| sig0.1 | +0.0133 | 3/3 | n/a |

11 of the 11 runs were recovered from shard stdout rather than a results file, because `wm_real.py` writes its JSON only after its whole budget loop and the shards were still fitting their last arm. The printed line carries the same numbers.


Mean global Spearman over the same runs, for contrast with precision@100: `additive-ridge` +0.797, `factorised-r32` +0.745, `direct` +0.789, `inv` +0.469, `sig0.1` +0.779. This is the disagreement Phase 9 was about -- a model can rank the whole landscape well and still put nothing from the true top 100 in its own top 100.

