# Active learning on HIS3: how much does choosing what to measure buy?

496,137 variants over 171 positions; landscape maximum 2.327. Every strategy gets the same budget, 1,000 of it random before any model exists, then rounds of 500. 2 seeds. Models warm-start across rounds.

**How many variants in the whole landscape beat the best one found** — lower is better, 0 means the campaign found the global optimum.

| budget | random | exploit | ucb-1 | ucb-2 |
|---:|---:|---:|---:|---:|
| 2,000 | 68 (36–101) | 136 (135–138) | 78 (48–109) | 54 (52–56) |
| 4,000 | 82 (66–98) | 52 (29–76) | 10 (6–14) | 54 (52–56) |
| 8,000 | 85 (66–104) | 52 (29–76) | 10 (6–14) | 30 (29–32) |
| 16,000 | 30 (20–39) | 9 (8–10) | 8 (5–10) | 6 (3–9) |

Median, with the interquartile range. 

## Paired against random, same seed

| budget | exploit | ucb-1 | ucb-2 | seeds improved |
|---:|---:|---:|---:|---:|
| 2,000 | -68 | -10 | +14 | exploit 0/2, ucb-1 1/2, ucb-2 1/2 |
| 4,000 | +30 | +72 | +28 | exploit 1/2, ucb-1 2/2, ucb-2 1/2 |
| 8,000 | +32 | +75 | +54 | exploit 2/2, ucb-1 2/2, ucb-2 2/2 |
| 16,000 | +20 | +22 | +24 | exploit 1/2, ucb-1 1/2, ucb-2 1/2 |

Positive means the strategy beat random on that seed: the number of variants it ranks above random's best.

| budget | strategy | reached the global optimum |
|---:|---|---:|
| 16,000 | ucb-2 | 1/2 |

