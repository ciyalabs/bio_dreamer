# E2 — does the reward model recognise reciprocal sign epistasis?

Registered before the run. Every arm trains on **singles only**. The metric is recall of true RSE doubles at N = the true count, inside a set where every member has both singles deleterious **by construction**. Chance is the prevalence.

| arm | p@100 (uniform doubles) | RSE recall@N | chance | lift | ρ on the RSE set |
|---|---:|---:|---:|---:|---:|
| `additive` | 0.738 | 0.238 | 0.0094 | 28.96 | +0.918 |
| `additive+count` | 0.738 | 0.238 | 0.0094 | 28.96 | +0.918 |
| `direct` | 0.382 | 0.078 | 0.0094 | 7.92 | +0.779 |
| `dyn` | 0.433 | 0.102 | 0.0094 | 10.56 | +0.824 |
| `dyn-pp` | 0.446 | 0.105 | 0.0094 | 11.24 | +0.844 |
| `inv-pp` | 0.259 | 0.041 | 0.0094 | 4.42 | +0.575 |
| `sig0.1` | 0.506 | 0.127 | 0.0094 | 14.00 | +0.851 |
| `all-pp` | 0.238 | 0.050 | 0.0094 | 5.74 | +0.590 |

Realised epistatic fraction 0.853; 360 true RSE doubles per cell.

## Registered predictions

- **E2.1** — ✅ PASS: lift additive=28.96, additive+count=28.96, direct=7.92, dyn=10.56, dyn-pp=11.24, inv-pp=4.42, sig0.1=14.00, all-pp=5.74
- **E2.2** — ✅ PASS: a world-model arm exceeds additive recall by > 0.05 in 0 of 5 seeds (additive 0.238)
- **E2.3** — ✅ PASS: `inv-pp` 0.041 vs `direct` 0.078


## Addendum — the 4,000-read arms (E2.4, E2.5)

Training on singles only is what makes every test double unseen, but it leaves the neural arms with **608 reads** — a regime where Phase 9 already established that one-hot ridge wins on everything, so a loss there reads as data-starved as much as representational. `BD_RSE_EXTRA=3392` appends labelled random sequences for 4,000 reads total, the budget every other Phase 13 experiment uses. No double is added at any budget; the guard filters draws at Hamming distance <= 2 and a unit test enforces it. Registered before these arms ran.

| arm | RSE recall@N (4,000 reads) | (608 reads) | lift (4,000) | p@100 (4,000) |
|---|---:|---:|---:|---:|
| `additive` | 0.030 | 0.238 | 3.23 | 0.046 |
| `additive+count` | 0.030 | 0.238 | 3.23 | 0.046 |
| `direct` | 0.071 | 0.078 | 7.06 | 0.422 |
| `dyn` | 0.058 | 0.102 | 6.12 | 0.415 |
| `dyn-pp` | 0.094 | 0.105 | 10.54 | 0.477 |
| `inv-pp` | 0.031 | 0.041 | 3.36 | 0.138 |
| `sig0.1` | 0.113 | 0.127 | 12.69 | 0.570 |
| `all-pp` | 0.046 | 0.050 | 5.27 | 0.237 |

at 4,000 reads: a world-model arm exceeds `additive` recall by > 0.05 in 5 of 5 seeds; per-seed margins +0.087(sig0.1), +0.058(dyn-pp), +0.114(sig0.1), +0.110(sig0.1), +0.050(sig0.1)

`direct` RSE recall@N 0.071 at 4,000 reads vs 0.078 at 608 reads


## Second addendum — local-neighbourhood data at the same budget (E2.6, E2.7)

E2.4's threshold was crossed, but every arm's recall *fell* when 3,392 uniform random sequences were added — `additive` by 0.208, the neural arms by 0.003 to 0.045 — so the crossing came from the baseline degrading, not from any arm improving. Uniform draws sit at Hamming distance ~30 of 32, where this landscape is largely floored, while the test set is doubles. These arms hold the budget at 4,000 and draw from Hamming distance 3-5 instead, which separates *volume* from *distribution*. Registered, with its scoring code, before the arms ran.

| arm | recall@N (singles, 608) | (4,000 uniform) | (4,000 local) | lift (local) |
|---|---:|---:|---:|---:|
| `additive` | 0.238 | 0.030 | 0.211 | 26.02 |
| `additive+count` | 0.238 | 0.030 | 0.211 | 26.02 |
| `direct` | 0.078 | 0.071 | 0.197 | 22.79 |
| `dyn` | 0.102 | 0.058 | 0.201 | 23.92 |
| `dyn-pp` | 0.105 | 0.094 | 0.199 | 23.68 |
| `inv-pp` | 0.041 | 0.031 | 0.043 | 4.86 |
| `sig0.1` | 0.127 | 0.113 | 0.207 | 24.19 |
| `all-pp` | 0.050 | 0.046 | 0.057 | 6.37 |

`additive` RSE recall@N 0.211 on 4,000 LOCAL reads vs 0.238 on singles only (gap 0.026, bar 0.05); on 4,000 UNIFORM reads it was 0.030

at 4,000 local reads: a world-model arm exceeds `additive` recall by > 0.05 in 0 of 5 seeds; per-seed margins -0.007(sig0.1), +0.001(sig0.1), +0.022(direct), +0.031(sig0.1), -0.034(dyn-pp)

