# Do the world-model objectives build a better representation?

Potts, L=32, 4,000 training variants, held-out 20,000. Both arms share the encoder architecture, parameter budget, data and optimiser; only the objective differs. `direct` is the reward loss alone; `wm` adds latent dynamics, an inverse-dynamics anchor and SIGReg. The encoder is a transformer, because with a per-residue lookup the next latent is the current one with a row swapped and the dynamics head has nothing to learn. Mean of 3 seeds.

| latent d | params | direct p@100 | wm p@100 | direct ρ | wm ρ |
|---:|---:|---:|---:|---:|---:|
| 256 | 2,421,557 | 0.073 | **0.093** | +0.457 | +0.451 |

Scored on precision@100 because Phase 9 established that is what a planner reads and that Spearman ranks model classes backwards; both are shown.

