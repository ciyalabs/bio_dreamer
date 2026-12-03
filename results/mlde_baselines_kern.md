# Published MLDE methods, re-priced at equal oracle reads

Every method is handed the same hard budget of **distinct** oracle reads and nominates 100 variants. The `reads` columns give **total reads to deliver a protein at that budget**: the reads spent measuring, plus 100 for a method whose nominations are unmeasured and must still be confirmed. `random-screen` and `directed-evolution` nominate variants they have already measured, so they pay no confirmation cost and their reads equal their budget. `pct` is the fraction of the library its best nomination beats. Mean of 5 seeds.

`directed-evolution` is charged for every neighbour it evaluates, which is the accounting the literature omits: one step on a four-site library over 20 residues is 76 reads.

## GB1

| method | features | B=96 pct | B=384 pct | B=1536 pct | B=96 p@100 | B=384 p@100 | B=1536 p@100 | B=96 reads | B=384 reads | B=1536 reads |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| random-screen | — | 0.9939 | 0.9978 | 0.9995 | 0.002 | 0.002 | 0.010 | 96 | 384 | 1,536 |
| prior-only | — | 0.9983 | 0.9983 | 0.9983 | 0.000 | 0.000 | 0.000 | 100 | 100 | 100 |
| directed-evolution | — | 0.9717 | 0.9998 | 0.9999 | 0.006 | 0.122 | 0.174 | 96 | 384 | 1,536 |
| mlde | kernel2 | 0.9995 | 0.9998 | 0.9999 | 0.036 | 0.044 | 0.146 | 196 | 484 | 1,636 |
| mlde | kernel1 | 0.9994 | 0.9993 | 0.9998 | 0.032 | 0.060 | 0.080 | 196 | 484 | 1,636 |
| ftmlde | kernel2 | 0.9999 | 1.0000 | 1.0000 | 0.122 | 0.176 | 0.228 | 196 | 484 | 1,636 |
| ftmlde | kernel1 | 0.9999 | 1.0000 | 1.0000 | 0.048 | 0.132 | 0.182 | 196 | 484 | 1,636 |
| active-4r | kernel2 | 0.9995 | 1.0000 | 1.0000 | 0.054 | 0.274 | 0.558 | 196 | 484 | 1,636 |
| active-4r | kernel1 | 0.9997 | 0.9999 | 1.0000 | 0.062 | 0.134 | 0.202 | 196 | 484 | 1,636 |
| active-16r | kernel2 | 0.9999 | 1.0000 | 1.0000 | 0.184 | 0.554 | 0.710 | 196 | 484 | 1,636 |
| active-16r | kernel1 | 0.9999 | 0.9999 | 0.9999 | 0.108 | 0.254 | 0.270 | 196 | 484 | 1,636 |

## TrpB4

| method | features | B=96 pct | B=384 pct | B=1536 pct | B=96 p@100 | B=384 p@100 | B=1536 p@100 | B=96 reads | B=384 reads | B=1536 reads |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| random-screen | — | 0.9934 | 0.9951 | 0.9992 | 0.000 | 0.000 | 0.006 | 96 | 384 | 1,536 |
| prior-only | — | 0.9999 | 0.9999 | 0.9999 | 0.100 | 0.100 | 0.100 | 100 | 100 | 100 |
| directed-evolution | — | 0.9975 | 0.9932 | 0.9999 | 0.008 | 0.102 | 0.182 | 96 | 384 | 1,536 |
| mlde | kernel2 | 0.9992 | 0.9997 | 1.0000 | 0.014 | 0.038 | 0.170 | 196 | 484 | 1,636 |
| mlde | kernel1 | 0.9993 | 0.9991 | 0.9999 | 0.012 | 0.022 | 0.078 | 196 | 484 | 1,636 |
| ftmlde | kernel2 | 0.9999 | 1.0000 | 1.0000 | 0.174 | 0.382 | 0.462 | 196 | 484 | 1,636 |
| ftmlde | kernel1 | 0.9960 | 0.9996 | 1.0000 | 0.000 | 0.060 | 0.286 | 196 | 484 | 1,636 |
| active-4r | kernel2 | 0.9998 | 0.9999 | 1.0000 | 0.090 | 0.392 | 0.638 | 196 | 484 | 1,636 |
| active-4r | kernel1 | 0.9992 | 0.9998 | 1.0000 | 0.026 | 0.080 | 0.222 | 196 | 484 | 1,636 |
| active-16r | kernel2 | 0.9940 | 0.9989 | 1.0000 | 0.076 | 0.476 | 0.784 | 196 | 484 | 1,636 |
| active-16r | kernel1 | 0.9890 | 1.0000 | 1.0000 | 0.088 | 0.340 | 0.410 | 196 | 484 | 1,636 |

