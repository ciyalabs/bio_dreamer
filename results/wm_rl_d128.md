# An actor trained inside the latent world model

Potts, L=32, 4,000 measured variants, horizon 8 substitutions, 300 policy-gradient updates of 128 episodes, 3 seeds. `actor-latent` trains on imagined latent rollouts and never re-encodes; `actor-decoded` re-encodes every step. Deployment decodes in every arm, so only training differs. Cost is in encoder-sequence-equivalents; one encoder pass is 104 dynamics steps.

| arm | d=128 | mean pct | cost |
|---|---:|---:|---:|
| actor-latent | 0.9999 | 0.9999 | 3,464 |
| actor-decoded | 0.9999 | 0.9999 | 307,712 |
| actor-direct | 0.9998 | 0.9998 | 307,712 |
| search-greedy-dyn | 0.9971 | 0.9971 | 4,873 |
| search-greedy-direct | 0.9984 | 0.9984 | 4,873 |
| random-screen | 1.0000 | 1.0000 | 20,000 |

`pct` is the fraction of a 20,000-variant random reference sample the design beats. `random-screen` is given as many real measurements as the actors spent on training, which is the comparison that decides whether model-based RL is worth doing at all at this scale.

Reference: best of 20,000 random = +5.098; best measured variant every arm starts from = +4.757.

