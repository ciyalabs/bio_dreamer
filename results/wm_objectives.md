# Do the proposal's world-model objectives earn their place?

The proposal trains the encoder with three auxiliary objectives on top of the supervised reward loss: latent-dynamics prediction, an inverse-dynamics anchor and SIGReg. Nothing in the project had tested whether they help, because every earlier experiment used a frozen encoder or none. These runs vary the objective and hold the architecture, parameter budget, data budget, optimiser and seed fixed.

The encoder is a transformer by necessity. With a per-residue lookup table the next latent is the current one with a single row swapped, so dynamics prediction is trivial and the anchor has nothing to learn; the test would pass vacuously.

Scored on precision@100 -- what a planner reads, and what Phase 9 showed ranks model classes correctly where global Spearman ranks them backwards.

## Which objective is responsible?

Δ is paired within each (shard, width, seed) cell, so every number compares two runs that differ only in the loss.

| arm | λ_dyn | λ_inv | λ_sig | λ_rec | mean Δ p@100 | cells > 0 | Wilcoxon p |
|---|---:|---:|---:|---:|---:|---:|---:|
| direct (baseline) | 0 | 0 | 0 | 0 | — | — | n=25 |
| dyn | 1 | 0 | 0 | 0 | -0.0100 | 1/6 | 0.438 |
| inv | 0 | 1 | 0 | 0 | -0.0567 | 0/6 | 0.031 |
| dyn+inv | 1 | 1 | 0 | 0 | -0.0417 | 1/6 | 0.062 |
| sig0.1 | 0 | 0 | 0.1 | 0 | **+0.0167** | 4/6 | 0.312 |
| sig1 | 0 | 0 | 1 | 0 | **+0.0100** | 3/6 | 0.438 |
| sig10 | 0 | 0 | 10 | 0 | -0.0083 | 2/6 | 0.656 |
| all-sig0.1 | 1 | 1 | 0.1 | 0 | -0.0367 | 1/6 | 0.094 |
| all-sig1 | 1 | 1 | 1 | 0 | -0.0483 | 1/6 | 0.062 |
| all-sig10 | 1 | 1 | 10 | 0 | -0.0533 | 0/6 | 0.031 |
| wm | 1 | 1 | 10 | 0 | -0.0238 | 3/13 | 0.035 |
| rec0.1 | 0 | 0 | 0 | 0.1 | **+0.0167** | 2/3 | nan (n/a) |
| rec | 0 | 0 | 0 | 1 | -0.0400 | 0/1 | nan (n/a) |
| rec10 | 0 | 0 | 0 | 10 | -0.0067 | 1/3 | nan (n/a) |
| dyn+rec | 1 | 0 | 0 | 1 | -0.0100 | 0/1 | nan (n/a) |

**How tightly paired each arm is.** `sigreg` draws its random projection directions from the same generator as the epoch's `randperm`, so a SIGReg arm's batch ordering diverges from `direct`'s after its first batch. The `dyn`, `inv` and reconstruction arms consume no randomness at all (dropout is 0), so they share `direct`'s batch ordering exactly and differ only in the loss. The harmful finding rests on `inv` and `dyn+inv`, which are the strictly paired ones; `all-sig*` carries the extra ordering difference, and is corroborated by `dyn+inv`, which does not.

## Does capacity change the verdict?

The proposal fixed d=128 from one measurement on a frozen encoder. If the auxiliary objectives are a regulariser that a small encoder needs and a large one does not, the penalty should shrink with width.

| arm | d=32 | d=64 | d=128 | d=256 |
|---|---:|---:|---:|---:|
| direct (absolute) | 0.062 | 0.114 | 0.119 | 0.073 |
| dyn (Δ) | — | -0.010 | -0.010 | — |
| inv (Δ) | — | -0.063 | -0.050 | — |
| dyn+inv (Δ) | — | -0.047 | -0.037 | — |
| sig0.1 (Δ) | — | -0.003 | +0.037 | — |
| sig1 (Δ) | — | +0.020 | +0.000 | — |
| sig10 (Δ) | — | -0.003 | -0.013 | — |
| all-sig0.1 (Δ) | — | -0.037 | -0.037 | — |
| all-sig1 (Δ) | — | -0.053 | -0.043 | — |
| all-sig10 (Δ) | — | -0.043 | -0.063 | — |
| wm (Δ) | -0.013 | -0.043 | -0.063 | +0.020 |
| rec0.1 (Δ) | — | — | +0.017 | — |
| rec (Δ) | — | — | -0.040 | — |
| rec10 (Δ) | — | — | -0.007 | — |
| dyn+rec (Δ) | — | — | -0.010 | — |

32 of the 127 runs were recovered from shard stdout rather than a results file, because `wm_thesis.py` writes its JSON only after its last cell and those shards were stopped early. The printed line carries the same numbers.


Cells per width: d=32: 8, d=64: 8, d=128: 13, d=256: 5. Total runs: 127.

