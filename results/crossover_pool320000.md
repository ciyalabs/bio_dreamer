# Where does modelling stop beating screening?

Potts landscapes at increasing variable-region size, everything else fixed: same generative process, coupling strength 1.0, 20 residues, candidate pool of 320,000 random sequences, 3 seeds, equal distinct oracle reads. A method may only nominate from the pool, because a variant you cannot synthesise is not a candidate; precision@100 is scored against the pool's own true top 100, so the target is always reachable.

Pairwise is affordable at L=128 only because both model classes are kernel ridge: for one-hot sequences the Gram entries are m and m + m(m-1)/2 in the number of matching positions m. The pairwise design matrix at L=128 would have 3,251,200 columns.

## Budget 384 reads

| L | random-screen | mlde order1 | mlde order2 | active-16r order1 | active-16r order2 | best model / random |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 0.000 | 0.013 | 0.003 | 0.040 | 0.040 | **infx** |
| 128 | 0.000 | 0.007 | 0.003 | 0.013 | 0.000 | **infx** |

## Budget 1,536 reads

| L | random-screen | mlde order1 | mlde order2 | active-16r order1 | active-16r order2 | best model / random |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 0.003 | 0.043 | 0.013 | 0.207 | 0.243 | **73.0x** |
| 128 | 0.000 | 0.017 | 0.003 | 0.060 | 0.080 | **infx** |

## Is the model simply getting worse at prediction?

Global Spearman of the one-shot model on the whole pool. If precision@100 falls while Spearman holds, the pool is thinning rather than the model failing -- which is the coverage mechanism, not a modelling failure.

| L | B=384 rho | B=1536 rho |
|---:|---:|---:|
| 32 | +0.369 | +0.560 |
| 128 | +0.205 | +0.359 |

