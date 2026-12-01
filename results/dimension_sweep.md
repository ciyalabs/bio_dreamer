# At how many variable sites does planning beat measuring?

Potts landscapes, 20 residues per site, coupling strength 1.0, a fixed budget of 2000 oracle reads, and a synthetic surrogate held at a target Spearman so that the cost of SEARCH is separated from the cost of LEARNING. Mean of 5 seeds. Higher is better; these are Potts energies, not fitnesses, so compare within a row.

A greedy step costs `n_sites x 19` reads. The lookahead planner pays 1.

| sites | reads per greedy step | ρ | greedy | lookahead | sample-topB | winner |
|---:|---:|---:|---:|---:|---:|---|
| 4 | 76 | 0.50 | **+5.599** | +5.508 | +5.493 | greedy |
| 4 | 76 | 0.80 | +5.599 | **+5.661** | +5.539 | lookahead |
| 4 | 76 | 0.95 | +5.599 | **+5.813** | +5.539 | lookahead |
| 8 | 152 | 0.50 | **+7.302** | +6.489 | +5.481 | greedy |
| 8 | 152 | 0.80 | +7.302 | **+8.001** | +5.485 | lookahead |
| 8 | 152 | 0.95 | +7.302 | **+8.399** | +5.485 | lookahead |
| 16 | 304 | 0.50 | **+6.950** | +6.450 | +5.678 | greedy |
| 16 | 304 | 0.80 | +6.950 | **+8.510** | +5.716 | lookahead |
| 16 | 304 | 0.95 | +6.950 | **+11.442** | +5.716 | lookahead |
| 32 | 608 | 0.50 | +3.133 | **+5.511** | +5.278 | lookahead |
| 32 | 608 | 0.80 | +3.133 | **+8.643** | +5.396 | lookahead |
| 32 | 608 | 0.95 | +3.133 | **+13.038** | +5.396 | lookahead |
| 64 | 1216 | 0.50 | +0.867 | +4.753 | **+5.314** | sample-topB |
| 64 | 1216 | 0.80 | +0.867 | **+6.305** | +5.314 | lookahead |
| 64 | 1216 | 0.95 | +0.867 | **+13.466** | +5.314 | lookahead |

## What this says

**Greedy decays with dimension; the planner does not.** A greedy step costs `n_sites x 19` reads, so a 2000-read budget buys 26 steps at four sites and one at sixty-four. Its score falls +5.599 -> +7.302 -> +6.950 -> +3.133 -> +0.867 across the sweep. The planner pays one read per committed step whatever the dimension, and at ρ = 0.95 it IMPROVES with size -- +5.813 -> +8.399 -> +11.442 -> +13.038 -> +13.466 -- because more sites mean more room to optimise and its cost per step does not move.

**Where the crossover sits depends on how good the surrogate is.**

| surrogate ρ | planning wins from |
|---:|---|
| 0.50 | 32 sites (and loses to random sampling at 64) |
| 0.80 | 8 sites |
| 0.95 | 4 sites |

> **This is the regime the project was built for, and the regime its benchmarks do not contain.** GB1, TrpB4, TEV and ParD3 vary three or four sites, which is the top row: brute force is affordable there and planning has nothing to sell. Worse, the surrogate the planner actually had scores a within-order Spearman of about 0.4 on the planning assays -- BELOW the ρ = 0.50 row -- so it would lose at any size. Both conditions fail at once, and either alone is sufficient to produce H4's result.

**So Step 8.1's claim is correct and under-scoped.** 'The planning advantage is bounded by surrogate accuracy, not by search' holds. What this adds is that the bound has a second term: planning is also bounded by the SIZE of the variable region, and the benchmarks hold it at four. A negative result measured only there cannot distinguish 'planning does not help' from 'planning was not given anything to do'.

**What a positive demonstration would need**, stated so it can be checked rather than argued: a design target with at least 8-16 variable positions, and a surrogate at ρ >= 0.8 on held-out variants of that target. `results/reward_precision.md` shows the second is reachable -- a pairwise interaction model on ~2,000 measurements -- and nothing in this project has yet tried the first.

