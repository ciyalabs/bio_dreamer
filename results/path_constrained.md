# How should a fixed oracle budget be split between fitting and searching?

Total 2000 distinct oracle reads per arm. `n_fit` of them buy higher-order variants to fit the shared pairwise surrogate (on top of every single mutant); whatever is left is spent searching. An intermediate counts as viable at >= 10% of wild-type fitness. Lookahead depth 3, refit every 50 steps. Mean of 5 seeds.

`unconstrained` may propose any variant, which is what H4 tested. The two walks start at the wild type and move one viable substitution at a time.

### GB1 — optimum 8.762, wild type 1.000

| n_fit | unconstrained | greedy-path | lookahead-path | winner |
|---:|---:|---:|---:|---|
| 0 | 7.229 | **8.762** | 8.045 | greedy-path |
| 100 | 6.872 | **8.762** | 8.027 | greedy-path |
| 300 | 7.752 | **8.762** | 7.584 | greedy-path |
| 1000 | **8.137** | 5.796 | 7.222 | unconstrained |

### TrpB4 — optimum 1.000, wild type 0.408

| n_fit | unconstrained | greedy-path | lookahead-path | winner |
|---:|---:|---:|---:|---|
| 0 | 0.800 | **0.932** | 0.923 | greedy-path |
| 100 | 0.896 | **0.932** | 0.923 | greedy-path |
| 300 | **0.955** | 0.932 | 0.923 | unconstrained |
| 1000 | 0.880 | **0.932** | 0.912 | greedy-path |

### TEV — optimum 0.537, wild type 0.414

| n_fit | unconstrained | greedy-path | lookahead-path | winner |
|---:|---:|---:|---:|---|
| 0 | **0.537** | 0.537 | 0.537 | unconstrained |
| 100 | **0.537** | 0.537 | 0.537 | unconstrained |
| 300 | **0.537** | 0.537 | 0.537 | unconstrained |
| 1000 | **0.537** | 0.537 | 0.537 | unconstrained |

### ParD3 — optimum 1.018, wild type 1.000

| n_fit | unconstrained | greedy-path | lookahead-path | winner |
|---:|---:|---:|---:|---|
| 0 | **1.018** | 1.018 | 1.018 | unconstrained |
| 100 | **1.018** | 1.018 | 1.018 | unconstrained |
| 300 | **1.018** | 1.018 | 1.018 | unconstrained |
| 1000 | **1.018** | 1.018 | 1.018 | unconstrained |

## What this says

**Two of the four landscapes cannot discriminate between methods at all.** TEV's optimum is the single mutant MDHS and ParD3's is DWE, so the complete single-mutant scan that every arm buys before it does anything finds them. Every method ties at the optimum in all eight cells. This reproduces Step 6.3's 'H4 not decidable as registered' independently, from a different direction, and extends it to ParD3.

**On GB1, spending budget on the surrogate makes things worse.** Greedy reaches the optimum 8.762 on every seed while n_fit <= 300, and collapses to 5.796 at n_fit = 1000 -- not because the surrogate misleads it, since greedy never consults the surrogate, but because the 1,076 reads spent fitting are 1,076 reads not spent searching.

**The reason is scale, and it is the limitation of this whole benchmark family.** A greedy step costs one oracle read per single-substitution neighbour: 76 here, because these landscapes vary 3-4 sites. A 2,000-read budget therefore buys ~25 greedy steps, which is enough to cross a four-site landscape by brute force. On a real design target of 100 variable positions a single greedy step costs ~1,900 reads, so the same budget buys ONE step and exhaustive local search stops being an option. **These landscapes are small enough that the baseline a surrogate is supposed to beat can simply win by measuring, which is why they cannot demonstrate the value of a surrogate or a planner.** That is a property of the benchmarks, not of the methods.

**What still favours planning.** On TrpB4, whose optimum is also order-4, the walks beat unconstrained selection at three of four splits. And the lookahead planner needs one oracle read per committed step against greedy's 76, so it takes ~160-200 steps where greedy takes 9-10 -- the advantage that would decide the comparison at a realistic number of sites, and that these four-site landscapes hide.

