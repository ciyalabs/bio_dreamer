# Active learning on HIS3: how much does choosing what to measure buy?

496,137 variants over 171 positions; landscape maximum 2.327. Every strategy gets the same budget, 1,000 of it random before any model exists, then rounds of 500. 2 seeds. Models warm-start across rounds.

**How many variants in the whole landscape beat the best one found** — lower is better, 0 means the campaign found the global optimum.

| budget | random | exploit | ucb-1 | ucb-2 |
|---:|---:|---:|---:|---:|
| 2,000 | 184 (132–235) | 30 (27–34) | 198 (118–278) | 198 (118–278) |
| 4,000 | 117 (99–135) | 12 (6–17) | 62 (38–87) | 59 (38–80) |
| 8,000 | 70 (54–86) | 12 (6–17) | 32 (17–48) | 51 (34–68) |
| 16,000 | 29 (27–31) | 5 (2–8) | 32 (17–48) | 8 (7–8) |

Median, with the interquartile range. 

## Paired against random, same seed

| budget | exploit | ucb-1 | ucb-2 | seeds improved |
|---:|---:|---:|---:|---:|
| 2,000 | +153 | -14 | -14 | exploit 2/2, ucb-1 1/2, ucb-2 1/2 |
| 4,000 | +106 | +54 | +58 | exploit 2/2, ucb-1 2/2, ucb-2 2/2 |
| 8,000 | +58 | +38 | +19 | exploit 2/2, ucb-1 2/2, ucb-2 2/2 |
| 16,000 | +24 | -4 | +22 | exploit 2/2, ucb-1 1/2, ucb-2 2/2 |

Positive means the strategy beat random on that seed: the number of variants it ranks above random's best.

| budget | strategy | reached the global optimum |
|---:|---|---:|
| 4,000 | exploit | 1/2 |
| 8,000 | exploit | 1/2 |
| 16,000 | exploit | 1/2 |

