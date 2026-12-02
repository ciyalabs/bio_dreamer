# Can a high-order model find HIS3's top?

Same splits, seeds, budgets and metric as `results/his3_scale.md`; the only change is the model class. An MLP over the same 3420 one-hot inputs can represent interactions of any order, where additive represents none and the factorised model represents pairwise. Early stopping uses a slice of TRAIN, never the test set. Mean of 3 seeds. **The bar is precision@100 ≈ 0.35.**

| N | additive | factorised-r32 | **mlp** |
|---:|---:|---:|---:|
| 2,000 | — | — | 0.000 |
| 8,000 | — | — | 0.023 |
| 32,000 | — | — | 0.017 |

HIS3's top-100 carry 5-9 simultaneous mutations across 171 positions and sit between 1.447 and 2.327 where the 99.9th percentile is 1.308 — a real, thin tail rather than measurement noise. Whether an arbitrary-order model reaches it is the question this table answers.

