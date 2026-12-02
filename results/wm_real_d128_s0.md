# Does the world-model ablation's verdict hold on a real protein?

HIS3 (`HIS7_YEAST_Pokusaeva_2019`): 496,137 measured variants over **171 positions**, orders 1-28. Held-out 20,000. Encoder width d=128, 1 seeds, ~6,000 optimiser steps at every budget. The dynamics and inverse objectives are self-supervised on single-substitution pairs, so they need no fitness label and transfer from the synthetic test unchanged.

| N | additive-ridge | factorised-r32 | direct | inv | sig0.1 | all-sig0.1 |
|---:|---:|---:|---:|---:|---:|---:|
| 8,000 | 0.010 | 0.010 | 0.010 | 0.000 | 0.020 | 0.010 |

Paired per-cell deltas against `direct`, the reward loss alone:

| arm | mean Δ p@100 | cells positive |
|---|---:|---:|
| inv | -0.010 | 0/1 |
| sig0.1 | +0.010 | 1/1 |
| all-sig0.1 | +0.000 | 0/1 |

Scored on precision@100, the quantity a planner reads (`results/precision_translation.md` puts the bar for planning to beat measuring at ~0.35).

