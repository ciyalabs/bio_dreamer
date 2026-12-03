# Published MLDE methods, re-priced at equal oracle reads

Every method is handed the same hard budget of **distinct** oracle reads and nominates 100 variants. The `reads` columns give **total reads to deliver a protein at that budget**: the reads spent measuring, plus 100 for a method whose nominations are unmeasured and must still be confirmed. `random-screen` and `directed-evolution` nominate variants they have already measured, so they pay no confirmation cost and their reads equal their budget. `pct` is the fraction of the library its best nomination beats. Mean of 5 seeds.

`directed-evolution` is charged for every neighbour it evaluates, which is the accounting the literature omits: one step on a four-site library over 20 residues is 76 reads.

## GB1

| method | features | B=96 pct | B=384 pct | B=1536 pct | B=96 p@100 | B=384 p@100 | B=1536 p@100 | B=96 reads | B=384 reads | B=1536 reads |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| random-screen | — | 0.9939 | 0.9978 | 0.9995 | 0.002 | 0.002 | 0.010 | 96 | 384 | 1,536 |
| prior-only | — | 0.9983 | 0.9983 | 0.9983 | 0.000 | 0.000 | 0.000 | 100 | 100 | 100 |
| directed-evolution | — | 0.9717 | 0.9998 | 0.9999 | 0.006 | 0.122 | 0.174 | 96 | 384 | 1,536 |
| mlde | onehot | 0.9995 | 0.9999 | 0.9993 | 0.024 | 0.056 | 0.088 | 196 | 484 | 1,636 |
| mlde | emb | 0.9977 | 0.9976 | 0.9999 | 0.014 | 0.020 | 0.106 | 196 | 484 | 1,636 |
| ftmlde | onehot | 0.9997 | 1.0000 | 1.0000 | 0.042 | 0.150 | 0.172 | 196 | 484 | 1,636 |
| ftmlde | emb | 0.9965 | 0.9986 | 0.9998 | 0.018 | 0.028 | 0.056 | 196 | 484 | 1,636 |
| active-4r | onehot | 0.9764 | 0.9999 | 0.9999 | 0.052 | 0.110 | 0.152 | 196 | 484 | 1,636 |
| active-4r | emb | 0.9966 | 0.9983 | 0.9999 | 0.002 | 0.030 | 0.110 | 196 | 484 | 1,636 |
| active-16r | onehot | 0.9997 | 1.0000 | 1.0000 | 0.038 | 0.322 | 0.320 | 196 | 484 | 1,636 |
| active-16r | emb | 0.9981 | 0.9999 | 0.9999 | 0.008 | 0.054 | 0.124 | 196 | 484 | 1,636 |

## TrpB4

| method | features | B=96 pct | B=384 pct | B=1536 pct | B=96 p@100 | B=384 p@100 | B=1536 p@100 | B=96 reads | B=384 reads | B=1536 reads |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| random-screen | — | 0.9934 | 0.9951 | 0.9992 | 0.000 | 0.000 | 0.006 | 96 | 384 | 1,536 |
| prior-only | — | 0.9999 | 0.9999 | 0.9999 | 0.100 | 0.100 | 0.100 | 100 | 100 | 100 |
| directed-evolution | — | 0.9975 | 0.9932 | 0.9999 | 0.008 | 0.102 | 0.182 | 96 | 384 | 1,536 |
| mlde | onehot | 0.9996 | 0.9997 | 0.9999 | 0.010 | 0.034 | 0.068 | 196 | 484 | 1,636 |
| mlde | emb | 0.9995 | 0.9997 | 0.9999 | 0.024 | 0.022 | 0.046 | 196 | 484 | 1,636 |
| ftmlde | onehot | 0.9988 | 0.9993 | 1.0000 | 0.002 | 0.048 | 0.288 | 196 | 484 | 1,636 |
| ftmlde | emb | 0.9999 | 0.9999 | 0.9999 | 0.040 | 0.040 | 0.046 | 196 | 484 | 1,636 |
| active-4r | onehot | 0.9996 | 0.9998 | 1.0000 | 0.028 | 0.100 | 0.276 | 196 | 484 | 1,636 |
| active-4r | emb | 0.9996 | 0.9999 | 0.9999 | 0.026 | 0.040 | 0.090 | 196 | 484 | 1,636 |
| active-16r | onehot | 0.9908 | 1.0000 | 1.0000 | 0.072 | 0.404 | 0.444 | 196 | 484 | 1,636 |
| active-16r | emb | 0.9999 | 0.9999 | 0.9999 | 0.044 | 0.110 | 0.112 | 196 | 484 | 1,636 |

