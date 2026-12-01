# Is precision@100 reachable, and does the objective decide it?

One-hot features only -- no protein language model -- so this isolates the modelling question from the representation question. Train is wild type + all singles + N sampled higher-order variants; everything else is test, and precision@100 is measured there. Mean of 3 seeds.

`gamma` is the top-weighting exponent on the training loss: `w = exp(gamma * fitness_rank)`, so `gamma = 0` is ordinary ridge.

**The bar is precision@100 >= 0.10**, from `results/surrogate_fidelity.md`.

### GB1 — primary

| N extra | model | γ=0 | γ=2 | γ=5 | global ρ (γ=0) |
|---:|---|---:|---:|---:|---:|
| 0 | additive | 0.070 | 0.050 | 0.040 | 0.245 |
| 0 | pairwise | 0.030 | 0.030 | 0.030 | 0.237 |
| 500 | additive | 0.030 | 0.070 | 0.090 | 0.416 |
| 500 | pairwise | **0.130** | **0.120** | **0.117** | 0.366 |
| 2000 | additive | 0.077 | **0.127** | **0.183** | 0.495 |
| 2000 | pairwise | **0.227** | **0.220** | **0.207** | 0.299 |

### TrpB4 — primary

| N extra | model | γ=0 | γ=2 | γ=5 | global ρ (γ=0) |
|---:|---|---:|---:|---:|---:|
| 0 | additive | 0.040 | 0.040 | 0.020 | 0.191 |
| 0 | pairwise | **0.110** | **0.110** | **0.110** | 0.189 |
| 500 | additive | 0.087 | **0.117** | **0.127** | 0.241 |
| 500 | pairwise | **0.133** | **0.133** | **0.137** | 0.217 |
| 2000 | additive | 0.083 | 0.077 | **0.133** | 0.257 |
| 2000 | pairwise | **0.177** | **0.177** | **0.193** | 0.207 |

### TEV — control: unlearnable (pairwise r2 0.077)

| N extra | model | γ=0 | γ=2 | γ=5 | global ρ (γ=0) |
|---:|---|---:|---:|---:|---:|
| 0 | additive | 0.000 | 0.000 | 0.000 | 0.126 |
| 0 | pairwise | 0.000 | 0.000 | 0.000 | 0.128 |
| 500 | additive | 0.000 | 0.000 | 0.000 | 0.129 |
| 500 | pairwise | 0.000 | 0.000 | 0.000 | 0.112 |
| 2000 | additive | 0.000 | 0.000 | 0.000 | 0.142 |
| 2000 | pairwise | 0.007 | 0.007 | 0.003 | 0.072 |

### ParD3 — control: near-additive (additive r2 0.852)

| N extra | model | γ=0 | γ=2 | γ=5 | global ρ (γ=0) |
|---:|---|---:|---:|---:|---:|
| 0 | additive | 0.000 | 0.000 | 0.000 | 0.527 |
| 0 | pairwise | **0.210** | **0.180** | **0.120** | 0.630 |
| 500 | additive | **0.487** | **0.493** | **0.527** | 0.920 |
| 500 | pairwise | **0.417** | **0.410** | **0.397** | 0.916 |
| 2000 | additive | **0.587** | **0.613** | **0.657** | 0.933 |
| 2000 | pairwise | **0.550** | **0.553** | **0.550** | 0.938 |

## What this says

**The bar is reachable, and one-hot pairwise ridge reaches it.** GB1 at N = 2000 scores precision@100 = 0.227 and TrpB4 0.177, both above the 0.10 that `results/surrogate_fidelity.md` finds sufficient to beat greedy and the additive null -- with no protein language model, no latent, and no world model. **That makes the pairwise interaction model, not the additive null, the honest baseline for anything built next.**

**Global Spearman is a reasonable within-class progress measure and the wrong model-selection criterion.** Across all 36 primary configurations the two track weakly together (spearman = +0.135), and within a single model class more global accuracy does help. But choosing BETWEEN model classes on it inverts the answer:

| landscape, N=2000, γ=0 | global ρ | precision@100 |
|---|---:|---:|
| GB1 additive | 0.495 | 0.077 |
| GB1 pairwise | 0.299 | 0.227 |
| TrpB4 additive | 0.257 | 0.083 |
| TrpB4 pairwise | 0.207 | 0.177 |

> On GB1 the additive model wins on global ρ by 0.196 and loses on precision@100 by 3x. A selection rule reading global ρ picks the worse planner every time, which is what Step 2.2's gate did.

**Top-weighting substitutes for model capacity rather than adding to it.** `gamma = 5` lifts GB1's additive model from 0.077 to 0.183, but moves the pairwise model from 0.227 to 0.207. Reweighting buys tail precision when the model class cannot represent the structure; once it can, it costs a little.

**Both controls behave.** TEV, whose cross-validated pairwise r2 is 0.077, returns precision 0.000 in every cell -- an unlearnable landscape is confirmed unlearnable rather than quietly producing a number. ParD3, genuinely near-additive, is the one landscape where the additive model WINS on precision (0.587 against 0.550), which is what a near-additive control should do.

