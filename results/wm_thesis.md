# Do the world-model objectives build a better representation?

Potts, L=32, 1,500 training variants, held-out 20,000. Both arms share the encoder architecture, parameter budget, data and optimiser; only the objective differs. `direct` is the reward loss alone; `wm` adds latent dynamics, an inverse-dynamics anchor and SIGReg. The encoder is a transformer, because with a per-residue lookup the next latent is the current one with a row swapped and the dynamics head has nothing to learn. Mean of 1 seeds.

| latent d | params | direct p@100 | wm p@100 | direct ρ | wm ρ |
|---:|---:|---:|---:|---:|---:|
| 32 | 44,693 | 0.050 | **0.060** | +0.387 | +0.317 |

Scored on precision@100 because Phase 9 established that is what a planner reads and that Spearman ranks model classes backwards; both are shown.

