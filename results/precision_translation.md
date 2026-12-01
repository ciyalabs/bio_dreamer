# What planning's accuracy bar means in precision@100

The same synthetic surrogates `results/dimension_sweep.md` used, on the same Potts landscapes, scored on the metric a planner reads. Mean of 3 seeds.

| sites | ρ = 0.50 | ρ = 0.80 | ρ = 0.95 |
|---:|---:|---:|---:|
| 4 | 0.107 | 0.390 | 0.670 |
| 8 | 0.117 | 0.380 | 0.667 |
| 16 | 0.110 | 0.343 | 0.643 |
| 32 | 0.110 | 0.350 | 0.703 |

The mapping barely moves with size: ρ = 0.50 buys precision@100 **0.11**, ρ = 0.80 buys **0.37**, ρ = 0.95 buys **0.67**.

## What that does to the conclusion

**Planning's requirement is precision@100 ≈ 0.37**, not ρ ≥ 0.80.

Measured on real landscapes with 8,000 measurements (`results/real_landscape_factorisation.md`):

| landscape | sites | best precision@100 | clears ≈0.35? |
|---|---:|---:|---|
| GB1 | 4 | 0.503 (pairwise) | **yes** |
| TrpB4 | 4 | 0.537 (factorised-r8) | **yes** |
| DHFR | 9 | 0.257 (pairwise) | no |

> **The surrogate is good enough, and the earlier 'scissors' was an artefact of measuring in ρ.** Read in ρ, real landscapes top out near 0.5 against a bar of 0.8 and the approach looks dead. Read in precision@100 — the quantity that actually decides a campaign — GB1 and TrpB4 EXCEED what planning needs, on 8,000 measurements, with a model that has no neural network in it.

**What remains missing is a benchmark, not a model.** GB1 and TrpB4 clear the accuracy bar but vary only four sites, where a greedy step costs 76 reads and brute force wins regardless. DHFR varies nine sites but only four residues each, so a greedy step costs 27 and brute force wins there too. No landscape in this project is simultaneously large enough for planning to pay and supported by a surrogate good enough to plan with — and the first of those is a property of the data, which no amount of modelling fixes.

