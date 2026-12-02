# Why the inverse-dynamics anchor costs precision

`results/wm_objectives.md` finds the inverse anchor is the one objective that hurts at every weight tested (0 of 6 independent cells, p = 0.031), and offers a mechanism: making the substitution decodable from a latent pair forces the encoder to retain which-residue-where information, competing for the same dimensions as fitness structure. This measures that rather than asserting it.

Two models per seed, identical but for λ_inv, on held-out single-substitution transitions built from test sequences. The **position probe** is multinomial logistic regression from the pooled latent to the mutated position — the standard way to ask what a representation linearly encodes.

Potts, L=32, 3 seeds, d=128.

| arm | precision@100 | inverse acc (position) | inverse acc (residue) | position probe |
|---|---:|---:|---:|---:|
| `direct` | 0.120 | 0.032 | 0.051 | 0.032 |
| `inv` | 0.070 | 0.033 | 0.057 | 0.030 |
| chance | — | 0.031 | 0.050 | 0.031 |

**The mechanism does not hold as stated.** The anchor costs precision (0.120 → 0.070) without making the position materially more decodable (0.032 → 0.030), so the harm comes from somewhere else and the explanation written in `wm_objectives.md` should be withdrawn.

