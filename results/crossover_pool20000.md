# Where does modelling stop beating screening?

Potts landscapes at increasing variable-region size, everything else fixed: same generative process, coupling strength 1.0, 20 residues, candidate pool of 20,000 random sequences, 3 seeds, equal distinct oracle reads. A method may only nominate from the pool, because a variant you cannot synthesise is not a candidate; precision@100 is scored against the pool's own true top 100, so the target is always reachable.

Pairwise is affordable at L=128 only because both model classes are kernel ridge: for one-hot sequences the Gram entries are m and m + m(m-1)/2 in the number of matching positions m. The pairwise design matrix at L=128 would have 3,251,200 columns.

## Budget 384 reads

| L | random-screen | mlde order1 | mlde order2 | active-16r order1 | active-16r order2 | best model / random |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 0.027 | 0.087 | 0.030 | 0.127 | 0.140 | **5.2x** |
| 128 | 0.023 | 0.030 | 0.027 | 0.043 | 0.043 | **1.9x** |

## Budget 1,536 reads

| L | random-screen | mlde order1 | mlde order2 | active-16r order1 | active-16r order2 | best model / random |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 0.057 | 0.173 | 0.087 | 0.410 | 0.593 | **10.5x** |
| 128 | 0.087 | 0.080 | 0.070 | 0.257 | 0.277 | **3.2x** |

## Is the model simply getting worse at prediction?

Global Spearman of the one-shot model on the whole pool. If precision@100 falls while Spearman holds, the pool is thinning rather than the model failing -- which is the coverage mechanism, not a modelling failure.

| L | B=384 rho | B=1536 rho |
|---:|---:|---:|
| 32 | +0.364 | +0.588 |
| 128 | +0.208 | +0.413 |

