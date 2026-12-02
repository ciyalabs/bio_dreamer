# Active learning on HIS3: how much does choosing what to measure buy?

496,137 variants over 171 positions; landscape maximum 2.327. Every strategy gets the same budget, 1,000 of it random before any model exists, then rounds of 500. 2 seeds. Models warm-start across rounds.

**How many variants in the whole landscape beat the best one found** — lower is better, 0 means the campaign found the global optimum.

| budget | random | exploit | ucb-1 | ucb-2 |
|---:|---:|---:|---:|---:|
| 2,000 | 796 (736–855) | 236 (173–299) | 456 (324–589) | 442 (298–587) |
| 4,000 | 50 (26–75) | 33 (19–47) | 180 (174–186) | 40 (38–42) |
| 8,000 | 8 (4–11) | 5 (5–5) | 22 (11–33) | 7 (7–7) |
| 16,000 | 50 (49–52) | 5 (5–5) | 3 (2–4) | 6 (6–7) |

Median, with the interquartile range. 

## Paired against random, same seed

| budget | exploit | ucb-1 | ucb-2 | seeds improved |
|---:|---:|---:|---:|---:|
| 2,000 | +560 | +339 | +353 | exploit 2/2, ucb-1 2/2, ucb-2 2/2 |
| 4,000 | +18 | -130 | +10 | exploit 1/2, ucb-1 0/2, ucb-2 1/2 |
| 8,000 | +2 | -14 | +0 | exploit 1/2, ucb-1 1/2, ucb-2 1/2 |
| 16,000 | +46 | +48 | +44 | exploit 2/2, ucb-1 2/2, ucb-2 2/2 |

Positive means the strategy beat random on that seed: the number of variants it ranks above random's best.

| budget | strategy | reached the global optimum |
|---:|---|---:|
| 8,000 | ucb-1 | 1/2 |
| 16,000 | ucb-1 | 1/2 |

