# Does adaptive sampling escape the coverage limit?

> ⚠️ **SUPERSEDED, 2026-12-02 — do not cite the table below.** This is the **3-seed** run.
> `results/his3_active_full.md` repeats it at **10 seeds and four budgets** (160 campaigns), and the
> ordering here does not survive: **`ucb` beating `exploit` was variance.** At 10 seeds pure
> exploitation beats information-seeking at every budget but the largest (exploit 8 / 6 / 6 against
> ucb 27 / 13 / 4 at B = 4k / 8k / 16k), and the 10-seed run also shows that adaptive sampling needs
> a **minimum budget** — at 2,000 it wins on 5–6 of 10 seeds, a coin flip. `RESEARCH_PLAN.md`
> Step 9.5 records the verdict and explicitly retires the reading below.
>
> Kept because it is the output of `scripts/his3_active.py` and because the correction is part of the
> record. Regenerate with that script; read the full version instead.

HIS3, 496,137 variants over 171 positions, budget **8,000** measurements for every strategy, 1,000 of them random before any model exists. Rounds of 500. Mean of 3 seeds.

`results/his3_mlp.md` showed random sampling reaching the top 100 at about three times chance regardless of model class, because the order-7 interaction space is 7.5e11 wide against tens of thousands of draws. The question here is whether choosing what to measure changes that.

Landscape maximum **2.327**; a variant must exceed **1.447** to be in the true top 100.

| strategy | best found | variants that beat it | reached top 100 |
|---|---:|---:|---|
| random | 1.465 | 83 | 2/3 |
| exploit | 1.715 | 10 | 3/3 |
| ucb | 1.801 | 24 | 3/3 |

**What a campaign gets** is the first column: adaptive sampling earning its budget means finding a better protein, not a better correlation.

