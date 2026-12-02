# Does the latent dynamics model buy anything the reward model does not?

Potts, L=32, 4,000 measured variants to train on, search started from the best of them, no oracle feedback during the search. 5 seeds. `pct of ref` is the fraction of a 20,000-variant random sample the returned design beats. Cost is in encoder-sequence-equivalents, counted from module parameter shapes: one encoder pass costs 104x one dynamics step, which is the entire case for latent planning.

| model | plan | true fitness | pct of ref | cost (enc-equiv) | hops |
|---|---|---:|---:|---:|---:|
| direct | exact-greedy | +5.038 | 0.9989 | 4,873 | 8.0 |
| direct | exact-beam8 | +4.400 | 0.9917 | 34,049 | 8.0 |
| dyn | exact-greedy | +4.676 | 0.9983 | 4,873 | 7.8 |
| dyn | latent-greedy | +4.851 | 0.9997 | 65 | 1.0 |
| dyn | latent-look2 | +4.851 | 0.9997 | 1,640 | 1.0 |
| dyn | latent-beam8 | +4.988 | 0.9997 | 13,118 | 1.2 |

Reference: best of 20,000 random = +5.461; best measured variant the search starts from = +5.089.

## Rollout fidelity vs horizon

Pearson between the reward the rollout predicts and the reward the encoder assigns the sequence actually reached. This is the quantity that decides whether a deeper latent search is worth anything.

| horizon | pearson | rmse / sd |
|---|---:|---:|
| 1 | +0.946 | 0.32 |
| 2 | +0.899 | 0.44 |
| 3 | +0.854 | 0.52 |
| 5 | +0.763 | 0.65 |
| 8 | +0.661 | 0.77 |

