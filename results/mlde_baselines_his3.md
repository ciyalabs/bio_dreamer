# Published MLDE methods, re-priced at equal oracle reads

Every method is handed the same hard budget of **distinct** oracle reads and nominates 100 variants. `reads` is what it spent; `+100` marks a method whose nominations are unmeasured, so delivering a protein costs 100 reads more. `pct` is the fraction of the library its best nomination beats. Mean of 5 seeds.

`directed-evolution` is charged for every neighbour it evaluates, which is the accounting the literature omits: one step on a four-site library over 20 residues is 76 reads.

## HIS3

| method | features | B=96 pct | B=384 pct | B=1536 pct | B=6144 pct | B=96 p@100 | B=384 p@100 | B=1536 p@100 | B=6144 p@100 | reads |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| random-screen | — | 0.9917 | 0.9980 | 0.9996 | 0.9999 | 0.000 | 0.000 | 0.006 | 0.016 | 2,040 |
| directed-evolution | — | 0.9908 | 0.9972 | 0.9985 | 0.9995 | 0.000 | 0.000 | 0.002 | 0.002 | 1,135 |
| mlde | onehot | 0.9908 | 0.9857 | 0.9868 | 0.9971 | 0.000 | 0.000 | 0.000 | 0.000 | 2,140 |
| active-4r | onehot | 0.9924 | 0.9947 | 0.9958 | 0.9996 | 0.000 | 0.002 | 0.002 | 0.006 | 2,140 |
| active-16r | onehot | 0.9915 | 0.9955 | 0.9993 | 0.9996 | 0.000 | 0.000 | 0.002 | 0.006 | 2,140 |

