# Where does modelling stop beating screening?

Potts landscapes at increasing variable-region size, everything else fixed: same generative process, coupling strength 1.0, 20 residues, candidate pool of 20,000 random sequences, 5 seeds, equal distinct oracle reads. A method may only nominate from the pool, because a variant you cannot synthesise is not a candidate; precision@100 is scored against the pool's own true top 100, so the target is always reachable.

Pairwise is affordable at L=128 only because both model classes are kernel ridge: for one-hot sequences the Gram entries are m and m + m(m-1)/2 in the number of matching positions m. The pairwise design matrix at L=128 would have 3,251,200 columns.

## Budget 96 reads

| L | random-screen | mlde order1 | mlde order2 | active-16r order1 | active-16r order2 | best model / random |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.004 | 0.128 | 0.104 | 0.162 | 0.248 | **62.0x** |
| 8 | 0.004 | 0.056 | 0.032 | 0.098 | 0.112 | **28.0x** |
| 16 | 0.000 | 0.036 | 0.040 | 0.036 | 0.032 | **infx** |
| 32 | 0.004 | 0.022 | 0.020 | 0.032 | 0.012 | **8.0x** |
| 64 | 0.004 | 0.008 | 0.004 | 0.034 | 0.008 | **8.5x** |
| 128 | 0.006 | 0.018 | 0.016 | 0.022 | 0.018 | **3.7x** |
| 256 | 0.008 | 0.012 | 0.008 | 0.010 | 0.010 | **1.5x** |

## Budget 384 reads

| L | random-screen | mlde order1 | mlde order2 | active-16r order1 | active-16r order2 | best model / random |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.012 | 0.148 | 0.188 | 0.368 | 0.514 | **42.8x** |
| 8 | 0.022 | 0.148 | 0.118 | 0.236 | 0.284 | **12.9x** |
| 16 | 0.022 | 0.078 | 0.040 | 0.182 | 0.176 | **8.3x** |
| 32 | 0.030 | 0.078 | 0.026 | 0.132 | 0.140 | **4.7x** |
| 64 | 0.024 | 0.042 | 0.014 | 0.050 | 0.052 | **2.2x** |
| 128 | 0.024 | 0.030 | 0.022 | 0.046 | 0.062 | **2.6x** |
| 256 | 0.026 | 0.024 | 0.014 | 0.032 | 0.054 | **2.1x** |

## Budget 1,536 reads

| L | random-screen | mlde order1 | mlde order2 | active-16r order1 | active-16r order2 | best model / random |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.076 | 0.236 | 0.536 | 0.346 | 0.878 | **11.6x** |
| 8 | 0.064 | 0.202 | 0.218 | 0.288 | 0.834 | **13.0x** |
| 16 | 0.046 | 0.222 | 0.088 | 0.342 | 0.736 | **16.0x** |
| 32 | 0.072 | 0.174 | 0.092 | 0.406 | 0.578 | **8.0x** |
| 64 | 0.066 | 0.066 | 0.060 | 0.344 | 0.446 | **6.8x** |
| 128 | 0.094 | 0.092 | 0.070 | 0.278 | 0.286 | **3.0x** |
| 256 | 0.092 | 0.076 | 0.068 | 0.218 | 0.194 | **2.4x** |

## Is the model simply getting worse at prediction?

Global Spearman of the one-shot model on the whole pool. If precision@100 falls while Spearman holds, the pool is thinning rather than the model failing -- which is the coverage mechanism, not a modelling failure.

| L | B=96 rho | B=384 rho | B=1536 rho |
|---:|---:|---:|---:|
| 4 | +0.510 | +0.700 | +0.895 |
| 8 | +0.360 | +0.587 | +0.746 |
| 16 | +0.264 | +0.488 | +0.684 |
| 32 | +0.209 | +0.372 | +0.594 |
| 64 | +0.141 | +0.282 | +0.499 |
| 128 | +0.106 | +0.208 | +0.414 |
| 256 | +0.072 | +0.165 | +0.344 |

