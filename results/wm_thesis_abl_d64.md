# Do the world-model objectives build a better representation?

Potts, L=32, 4,000 training variants, held-out 20,000. Both arms share the encoder architecture, parameter budget, data and optimiser; only the objective differs. `direct` is the reward loss alone; `wm` adds latent dynamics, an inverse-dynamics anchor and SIGReg. The encoder is a transformer, because with a per-residue lookup the next latent is the current one with a row swapped and the dynamics head has nothing to learn. Mean of 3 seeds.

| arm | d=64 | mean Δ vs direct |
|---|---:|---:|
| direct | 0.113 | +0.000 |
| dyn | 0.103 | -0.010 |
| inv | 0.050 | -0.063 |
| sig0.1 | 0.110 | -0.003 |
| sig1 | 0.133 | **+0.020** |
| sig10 | 0.110 | -0.003 |
| dyn+inv | 0.067 | -0.047 |
| all-sig0.1 | 0.077 | -0.037 |
| all-sig1 | 0.060 | -0.053 |
| all-sig10 | 0.070 | -0.043 |

Scored on precision@100 because Phase 9 established that is what a planner reads and that Spearman ranks model classes backwards; both are shown.

