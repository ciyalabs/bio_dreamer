# Do the world-model objectives build a better representation?

Potts, L=32, 4,000 training variants, held-out 20,000. Both arms share the encoder architecture, parameter budget, data and optimiser; only the objective differs. `direct` is the reward loss alone; `wm` adds latent dynamics, an inverse-dynamics anchor and SIGReg. The encoder is a transformer, because with a per-residue lookup the next latent is the current one with a row swapped and the dynamics head has nothing to learn. Mean of 3 seeds.

| arm | d=128 | mean Δ vs direct |
|---|---:|---:|
| direct | 0.120 | +0.000 |
| dyn | 0.110 | -0.010 |
| inv | 0.070 | -0.050 |
| sig0.1 | 0.157 | **+0.037** |
| sig1 | 0.120 | -0.000 |
| sig10 | 0.107 | -0.013 |
| dyn+inv | 0.083 | -0.037 |
| all-sig0.1 | 0.083 | -0.037 |
| all-sig1 | 0.077 | -0.043 |
| all-sig10 | 0.057 | -0.063 |

Scored on precision@100 because Phase 9 established that is what a planner reads and that Spearman ranks model classes backwards; both are shown.

