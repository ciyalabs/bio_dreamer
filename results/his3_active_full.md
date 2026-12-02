# Active learning on HIS3: how much does choosing what to measure buy?

496,137 variants over 171 positions. Every strategy gets the same budget, 1,000 of it random before any model exists, then rounds of 500. **10 seeds.** Models warm-start across rounds.

**How many variants in the whole landscape beat the best one found** — lower is better; 0 means the campaign found the global optimum.

| budget | random | exploit | ucb-1 | ucb-2 |
|---:|---:|---:|---:|---:|
| 2,000 | 165 (40–336) | 122 (27–163) | 66 (23–178) | 106 (41–314) |
| 4,000 | 90 (22–143) | 8 (4–52) | 27 (10–95) | 40 (20–56) |
| 8,000 | 33 (10–87) | 6 (2–9) | 13 (2–42) | 12 (6–27) |
| 16,000 | 30 (18–48) | 6 (2–9) | 4 (2–12) | 6 (4–8) |

Median with interquartile range.

## Paired against random on the same seed

| budget | exploit | ucb-1 | ucb-2 |
|---:|---:|---:|---:|
| 2,000 | +41 (6/10 seeds) | +112 (7/10 seeds) | +38 (5/10 seeds) |
| 4,000 | +60 (7/10 seeds) | +36 (7/10 seeds) | +58 (7/10 seeds) |
| 8,000 | +26 (8/10 seeds) | +30 (8/10 seeds) | +10 (8/10 seeds) |
| 16,000 | +30 (8/10 seeds) | +28 (7/10 seeds) | +22 (7/10 seeds) |

Positive means the strategy beat random on that seed. The seeds differ enormously in difficulty, so the paired difference is the honest comparison and an unpaired mean would hide it.

## Campaigns that found the global optimum

| budget | strategy | seeds |
|---:|---|---:|
| 4,000 | exploit | 2/10 |
| 8,000 | exploit | 2/10 |
| 8,000 | ucb-1 | 1/10 |
| 8,000 | ucb-2 | 1/10 |
| 16,000 | exploit | 2/10 |
| 16,000 | ucb-1 | 1/10 |
| 16,000 | ucb-2 | 2/10 |

