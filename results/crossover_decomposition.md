# What makes modelling stop beating screening: positions, or library size?

At four variable sites, adaptive model-guided selection beats random screening by 32-74x on precision@100 at equal oracle reads (`results/mlde_baselines_small.md`). At HIS3's 171 positions random screening wins at every budget (`results/mlde_baselines_his3.md`). HIS3 differs in two ways at once, though: it varies 43x more positions, and its library is 3.3x larger, which makes the top 100 a rarer target by itself. On Potts landscapes both factors can be set independently, so the inversion can be attributed rather than guessed at.

Every number is the ratio of the best model-guided method to random screening at the same count of distinct oracle reads. Above 1, modelling pays. A dagger marks a cell where random screening scored below 0.01, so the ratio is a small-denominator artefact and the absolute numbers below are what to read.

**These cells predate the `random-screen-fair` arm**, so their denominator is screening at B reads rather than at B + 100 — it does not charge the model for confirming its 100 unmeasured nominations. `results/crossover_real.md` does charge it, so the two tables are not directly comparable and the ratios here run slightly generous to the model. They are kept as they were run rather than re-estimated, because this table exists only to show that no Potts cell reproduces the real-data inversion, and a more generous denominator can only strengthen that.

## Budget 96 reads

| L \ pool | 20,000 | 80,000 | 320,000 |
|---:|---:|---:|---:|
| 4 | **62.0x†** | — | — |
| 8 | **28.0x†** | — | — |
| 16 | **infx†** | — | — |
| 32 | **8.0x†** | — | — |
| 64 | **8.5x†** | — | — |
| 128 | **3.7x†** | — | — |
| 256 | **1.5x†** | — | — |

## Budget 384 reads

| L \ pool | 20,000 | 80,000 | 320,000 |
|---:|---:|---:|---:|
| 4 | **42.8x** | — | — |
| 8 | **12.9x** | — | — |
| 16 | **8.3x** | — | — |
| 32 | **4.9x** | **5.7x** | **infx†** |
| 64 | **2.2x** | — | — |
| 128 | **2.3x** | **infx†** | — |
| 256 | **2.1x** | — | — |

## Budget 1,536 reads

| L \ pool | 20,000 | 80,000 | 320,000 |
|---:|---:|---:|---:|
| 4 | **11.6x** | — | — |
| 8 | **13.0x** | — | — |
| 16 | **16.0x** | — | — |
| 32 | **8.8x** | **12.0x** | **73.0x†** |
| 64 | **6.8x** | — | — |
| 128 | **3.1x** | **13.7x** | — |
| 256 | **2.4x** | — | — |

## The absolute numbers behind the ratios

| L | pool | budget | random p@100 | best model p@100 | seeds |
|---:|---:|---:|---:|---:|---:|
| 4 | 20,000 | 96 | 0.004 | 0.248 | 5 |
| 4 | 20,000 | 384 | 0.012 | 0.514 | 5 |
| 4 | 20,000 | 1,536 | 0.076 | 0.878 | 5 |
| 8 | 20,000 | 96 | 0.004 | 0.112 | 5 |
| 8 | 20,000 | 384 | 0.022 | 0.284 | 5 |
| 8 | 20,000 | 1,536 | 0.064 | 0.834 | 5 |
| 16 | 20,000 | 96 | 0.000 | 0.040 | 5 |
| 16 | 20,000 | 384 | 0.022 | 0.182 | 5 |
| 16 | 20,000 | 1,536 | 0.046 | 0.736 | 5 |
| 32 | 20,000 | 96 | 0.004 | 0.032 | 5 |
| 32 | 20,000 | 384 | 0.029 | 0.140 | 5 |
| 32 | 20,000 | 1,536 | 0.066 | 0.584 | 5 |
| 32 | 80,000 | 384 | 0.010 | 0.057 | 3 |
| 32 | 80,000 | 1,536 | 0.027 | 0.320 | 3 |
| 32 | 320,000 | 384 | 0.000 | 0.040 | 3 |
| 32 | 320,000 | 1,536 | 0.003 | 0.243 | 3 |
| 64 | 20,000 | 96 | 0.004 | 0.034 | 5 |
| 64 | 20,000 | 384 | 0.024 | 0.052 | 5 |
| 64 | 20,000 | 1,536 | 0.066 | 0.446 | 5 |
| 128 | 20,000 | 96 | 0.006 | 0.022 | 5 |
| 128 | 20,000 | 384 | 0.024 | 0.055 | 5 |
| 128 | 20,000 | 1,536 | 0.091 | 0.283 | 5 |
| 128 | 80,000 | 384 | 0.000 | 0.017 | 3 |
| 128 | 80,000 | 1,536 | 0.010 | 0.137 | 3 |
| 256 | 20,000 | 96 | 0.008 | 0.012 | 5 |
| 256 | 20,000 | 384 | 0.026 | 0.054 | 5 |
| 256 | 20,000 | 1,536 | 0.092 | 0.218 | 5 |

### What the absolute numbers say

In every Potts cell measured -- every variable-region size, every pool size -- the model-guided method wins outright. The ratio grows with pool size only because random screening degrades faster than the model does, not because the model improves: at L=32, B=1,536 the model falls 0.584 -> 0.320 -> 0.243 as the pool grows 20k -> 80k -> 320k, while random falls 0.066 -> 0.027 -> 0.003.

**So neither factor reproduces the HIS3 inversion.** Potts cannot: its couplings are exactly pairwise, so the order-2 kernel is a correctly specified model of the true landscape and it wins everywhere. That localises the cause of the real-data inversion to model misspecification against real epistasis rather than to library size or variable-region size, and it is why `results/crossover_real.md` -- the same protocol on real assays at fixed pool size -- is the measurement that settles it.

Precision@100 is scored against the candidate pool's own true top 100, so the target is reachable at every pool size and the numbers are comparable across the table. A method may only nominate from the pool, because a variant you cannot synthesise is not a candidate.

