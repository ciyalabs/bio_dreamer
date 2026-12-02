# Does a learned representation pay at realistic protein scale?

HIS3 (`HIS7_YEAST_Pokusaeva_2019`): 496,137 measured variants over **171 positions**, mutation orders 1-28. Held-out test of 20,000. Mean of 3 seeds. **The bar is precision@100 ≈ 0.35** (`results/precision_translation.md`).

One-hot PAIRWISE is absent because it is not an option here: 5,817,420 parameters against at most 32,000 measurements. That is the whole point of the test.

| N | additive | factorised-r8 | factorised-r32 |
|---:|---:|---:|---:|
| 2,000 | 0.003 | 0.007 | 0.013 |
| 8,000 | 0.013 | 0.007 | 0.010 |
| 32,000 | 0.007 | 0.010 | 0.007 |

| model | parameters |
|---|---:|
| additive | 3,420 |
| pairwise | 5,817,420 |
| factorised-r8 | 30,780 |
| factorised-r32 | 112,860 |

