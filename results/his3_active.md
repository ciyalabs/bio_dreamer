# Does adaptive sampling escape the coverage limit?

HIS3, 496,137 variants over 171 positions, budget **8,000** measurements for every strategy, 1,000 of them random before any model exists. Rounds of 500. Mean of 3 seeds.

`results/his3_mlp.md` showed random sampling reaching the top 100 at about three times chance regardless of model class, because the order-7 interaction space is 7.5e11 wide against tens of thousands of draws. The question here is whether choosing what to measure changes that.

Landscape maximum **2.327**; a variant must exceed **1.447** to be in the true top 100.

| strategy | best found | variants that beat it | reached top 100 |
|---|---:|---:|---|
| random | 1.465 | 83 | 2/3 |
| exploit | 1.715 | 10 | 3/3 |
| ucb | 1.801 | 24 | 3/3 |

**What a campaign gets** is the first column: adaptive sampling earning its budget means finding a better protein, not a better correlation.

