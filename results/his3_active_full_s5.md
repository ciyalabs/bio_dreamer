# Active learning on HIS3: how much does choosing what to measure buy?

496,137 variants over 171 positions; landscape maximum 2.327. Every strategy gets the same budget, 1,000 of it random before any model exists, then rounds of 500. 2 seeds. Models warm-start across rounds.

**How many variants in the whole landscape beat the best one found** — lower is better, 0 means the campaign found the global optimum.

| budget | random | exploit | ucb-1 | ucb-2 |
|---:|---:|---:|---:|---:|
| 2,000 | 112 (69–154) | 125 (64–186) | 45 (24–66) | 309 (168–450) |
| 4,000 | 133 (72–194) | 2 (1–2) | 20 (11–28) | 46 (36–55) |
| 8,000 | 16 (10–22) | 0 (0–1) | 20 (11–28) | 14 (7–20) |
| 16,000 | 21 (18–24) | 0 (0–1) | 8 (6–10) | 14 (7–20) |

Median, with the interquartile range. 

## Paired against random, same seed

| budget | exploit | ucb-1 | ucb-2 | seeds improved |
|---:|---:|---:|---:|---:|
| 2,000 | -14 | +66 | -198 | exploit 1/2, ucb-1 2/2, ucb-2 0/2 |
| 4,000 | +132 | +114 | +88 | exploit 2/2, ucb-1 2/2, ucb-2 1/2 |
| 8,000 | +16 | -4 | +2 | exploit 2/2, ucb-1 1/2, ucb-2 1/2 |
| 16,000 | +20 | +13 | +8 | exploit 2/2, ucb-1 2/2, ucb-2 1/2 |

Positive means the strategy beat random on that seed: the number of variants it ranks above random's best.

| budget | strategy | reached the global optimum |
|---:|---|---:|
| 4,000 | exploit | 1/2 |
| 8,000 | exploit | 1/2 |
| 8,000 | ucb-2 | 1/2 |
| 16,000 | exploit | 1/2 |
| 16,000 | ucb-2 | 1/2 |

