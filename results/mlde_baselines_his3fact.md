# Published MLDE methods, re-priced at equal oracle reads

Every method is handed the same hard budget of **distinct** oracle reads and nominates 100 variants. `reads` is what it spent; `+100` marks a method whose nominations are unmeasured, so delivering a protein costs 100 reads more. `pct` is the fraction of the library its best nomination beats. Mean of 5 seeds.

`directed-evolution` is charged for every neighbour it evaluates, which is the accounting the literature omits: one step on a four-site library over 20 residues is 76 reads.

## HIS3

| method | features | B=96 pct | B=384 pct | B=1536 pct | B=6144 pct | B=96 p@100 | B=384 p@100 | B=1536 p@100 | B=6144 p@100 | reads |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mlde | fact32 | 0.9678 | 0.8778 | 0.9898 | 0.9837 | 0.000 | 0.000 | 0.000 | 0.000 | 2,140 |
| active-4r | fact32 | 0.9746 | 0.9915 | 0.9972 | 0.9942 | 0.002 | 0.002 | 0.000 | 0.002 | 2,140 |
| active-16r | fact32 | 0.9876 | 0.9762 | 0.9961 | 0.9889 | 0.000 | 0.000 | 0.000 | 0.002 | 2,140 |

