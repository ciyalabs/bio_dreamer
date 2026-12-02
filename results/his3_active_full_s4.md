# Active learning on HIS3: how much does choosing what to measure buy?

496,137 variants over 171 positions; landscape maximum 2.327. Every strategy gets the same budget, 1,000 of it random before any model exists, then rounds of 500. 2 seeds. Models warm-start across rounds.

**How many variants in the whole landscape beat the best one found** — lower is better, 0 means the campaign found the global optimum.

| budget | random | exploit | ucb-1 | ucb-2 |
|---:|---:|---:|---:|---:|
| 2,000 | 180 (95–266) | 90 (50–130) | 26 (18–35) | 96 (52–139) |
| 4,000 | 86 (48–125) | 38 (24–52) | 26 (18–35) | 8 (6–10) |
| 8,000 | 102 (56–148) | 9 (9–9) | 26 (17–35) | 4 (4–4) |
| 16,000 | 24 (13–36) | 8 (8–9) | 4 (3–6) | 4 (4–4) |

Median, with the interquartile range. 

## Paired against random, same seed

| budget | exploit | ucb-1 | ucb-2 | seeds improved |
|---:|---:|---:|---:|---:|
| 2,000 | +90 | +154 | +85 | exploit 1/2, ucb-1 1/2, ucb-2 1/2 |
| 4,000 | +48 | +60 | +78 | exploit 1/2, ucb-1 1/2, ucb-2 2/2 |
| 8,000 | +93 | +76 | +98 | exploit 1/2, ucb-1 2/2, ucb-2 2/2 |
| 16,000 | +16 | +20 | +20 | exploit 1/2, ucb-1 1/2, ucb-2 1/2 |

Positive means the strategy beat random on that seed: the number of variants it ranks above random's best.

| budget | strategy | reached the global optimum |
|---:|---|---:|

