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
| DHFR (nucleotide) | 9 nt ≈ 3 codons | 0.257 (pairwise) | no |

> **The DHFR row is not a protein result and must not be read as one.** Its nine sites are NUCLEOTIDES (`DATA_REGISTER.md`: *"never quote its nucleotide figures as protein figures"*), 13.5% of its variants carry a stop codon, and the translated protein landscape is 8,000 variants, 78% additive, and a registered negative control. Measured here it plateaus -- 8,000 and 16,000 measurements both give rho ~ 0.26 -- and its Pearson of 0.850 against a Spearman of 0.254 says the model separates dead from alive and cannot rank within the living.

> **The surrogate is good enough, and the earlier 'scissors' was an artefact of measuring in ρ.** Read in ρ, real landscapes top out near 0.5 against a bar of 0.8 and the approach looks dead. Read in precision@100 — the quantity that actually decides a campaign — GB1 and TrpB4 EXCEED what planning needs, on 8,000 measurements, with a model that has no neural network in it.

**What remains missing is a benchmark, not a model, and the gap is larger than it first looked.** Every combinatorially complete landscape this project holds varies at most FOUR protein positions: GB1 4, TrpB4 4, TEV 4, ParD3 3, and DHFR 3 codons once translated. Planning needs about eight. GB1 and TrpB4 clear the accuracy bar comfortably and are still the wrong size by a factor of two, with a greedy step costing 76 reads where brute force wins anyway. No landscape here is simultaneously large enough for planning to pay and supported by a surrogate good enough to plan with — and size is a property of the data that no amount of modelling fixes.

