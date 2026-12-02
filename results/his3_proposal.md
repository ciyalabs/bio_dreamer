# Where should a campaign's candidates come from?

HIS3, 496,137 variants over 171 positions, budget **8,000** for every arm, rounds of 500, warm-started MLP, 2 seeds. The SELECTION rule is identical throughout — always measure the model's top predictions — so the only thing varying is the pool those predictions are ranked over.

**How many of the 496,137 variants beat the best one found.** Lower is better.

| candidate source | median | IQR | best seed |
|---|---:|---|---:|
| random | 30 | 20–40 | 9 |
| local | 5 | 3–7 | 1 |
| mixed | 6 | 4–8 | 3 |

Paired against `random` on the same seed, `local` is better on **1/2** seeds, median difference **+25**.

> A uniform pool of 60,000 from 496,137 contains about 12 of the true top 100 by chance. Ranking it perfectly cannot do better than what it contains, which is the ceiling the `random` arm is pressed against and the reason candidate GENERATION, not candidate scoring, is the world model's job here.

