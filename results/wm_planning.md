# Does the latent dynamics model buy search breadth?

Potts, L=32, 4,000 measured variants, search started from the best of them, no oracle feedback during the search. 5 seeds, widths d=128. Cost is in encoder-sequence-equivalents, counted from module parameter shapes: one encoder pass costs about **104 dynamics steps**, which is the entire case for latent planning.

| model | search | d=128 fitness | mean fitness | mean pct of ref | cost |
|---|---|---:|---:|---:|---:|
| direct | exact-greedy | +5.038 | +5.038 | 0.9989 | 4,873 |
| direct | exact-beam8 | +4.400 | +4.400 | 0.9917 | 34,049 |
| dyn | exact-greedy | +4.676 | +4.676 | 0.9983 | 4,873 |
| dyn | latent-greedy | +4.851 | +4.851 | 0.9997 | 65 |
| dyn | latent-look2 | +4.851 | +4.851 | 0.9997 | 1,640 |
| dyn | latent-beam8 | +4.988 | +4.988 | 0.9997 | 13,118 |

## Searching harder makes the design worse

Beam-8 against greedy on the *same* reward model, paired within each (width, seed) cell: mean Δ true fitness **-0.638** over 5 cells, 0 of them positive, at 7.0x the cost. The beam finds sequences the model scores higher and the landscape scores lower, which is Goodhart's law with a number on it: with an imperfect reward model, search strength is not free, and the cheap shallow search is also the better one.


`pct of ref` is the fraction of a 20,000-variant random sample the returned design beats. Both `direct` and `dyn` rows use the same architecture, data and seed; they differ only in whether the encoder was trained with the latent-dynamics objective, which is what makes a dynamics head usable at all.

## Rollout fidelity vs horizon

Pearson between the reward a rollout predicts and the reward the encoder assigns the sequence actually reached. This is what decides whether a deeper latent search is worth anything.

| horizon | pearson | rmse / sd |
|---|---:|---:|
| 1 | +0.946 | 0.32 |
| 2 | +0.899 | 0.44 |
| 3 | +0.854 | 0.52 |
| 5 | +0.763 | 0.65 |
| 8 | +0.661 | 0.77 |

## Did any of it beat the variant it started from?

Every arm starts from the best of the 4,000 measured variants, whose true fitness averages **+5.089**. The best arm, `direct/exact-greedy`, returns **+5.038**. A fresh sample of 20,000 random variants contains one at **+5.461**.

So **no planning arm improves on its own starting point** — the best of them ends 0.051 below it — and none comes within 0.423 of what redrawing the library would have handed over for free. Every arm does land in the top 0.1% of the reference sample, which is the number a paper would normally report, and which is why `pct of ref` above is a misleading way to read this table: the whole top sliver is reachable by accident at this scale, and 'beats 99.9% of a random sample' describes the sliver rather than the method.


Reference: best of 20,000 random = +5.461; best measured variant every search starts from = +5.089.

