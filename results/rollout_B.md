# Steps 3.3 + 3.4 re-read at the SIGReg weight that fixes Step 3.2

`18` runs: 6 planning assays x lambda in {1, 10, 30}, seed 0, `--latent-norm`, 20 epochs, one A40. lambda = 1 is an in-pass control, not the 2026-11-28 figures.

## Step 3.3 -- one step

`lat/id` and `rew/id` are errors relative to a do-nothing baseline (lower is better); `corr` is the correlation between predicted and true reward (higher is better).

| assay | max k | lam=1 lat/id | lam=1 rew/id | lam=1 corr | lam=10 lat/id | lam=10 rew/id | lam=10 corr | lam=30 lat/id | lam=30 rew/id | lam=30 corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CAPSD | 9 | 0.2517 | 0.3693 | 0.9880 | 0.2263 | 0.3322 | 0.9912 | 0.2242 | 0.2763 | 0.9906 |
| D7PM05 | 2 | 0.0686 | 0.2396 | 0.9833 | 0.1749 | 0.3223 | 0.9863 | 0.2143 | 0.2561 | 0.9823 |
| GFP | 2 | 0.0718 | 0.3203 | 0.9872 | 0.1520 | 0.3302 | 0.9870 | 0.1976 | 0.2520 | 0.9919 |
| PHOT | 9 | 0.0349 | 0.1346 | 0.9977 | 0.0332 | 0.1226 | 0.9982 | 0.0334 | 0.1142 | 0.9985 |
| Q6WV12 | 2 | 0.0576 | 0.2807 | 0.9885 | 0.1666 | 0.4150 | 0.9862 | 0.1972 | 0.2886 | 0.9872 |
| Q8WTC7 | 2 | 0.0629 | 0.3612 | 0.9808 | 0.1587 | 0.2852 | 0.9665 | 0.2033 | 0.2816 | 0.9757 |

Aggregated the way the gate is defined -- across assays, per arm:

| lambda | lat mean | lat max | rew mean | corr mean | corr min | one-step clauses |
|---:|---:|---:|---:|---:|---:|---|
| 1 | 0.0913 | 0.2517 | 0.2843 | 0.9876 | 0.9808 | **pass** (mean <= 0.25, max <= 0.5) |
| 10 | 0.1519 | 0.2263 | 0.3012 | 0.9859 | 0.9665 | **pass** (mean <= 0.25, max <= 0.5) |
| 30 | 0.1783 | 0.2242 | 0.2448 | 0.9877 | 0.9757 | **pass** (mean <= 0.25, max <= 0.5) |

> Every arm clears both one-step clauses. Raising lambda from 1 to 30 costs 0.0913 -> 0.1783 on mean latent error -- still 0.0717 under the ceiling -- while mean reward error IMPROVES (0.2843 -> 0.2448) and reward correlation does not move (0.9876 -> 0.9877). The worst single assay also improves: lat max 0.2517 -> 0.2242.

## Step 3.4 -- k-step chains

Chains come from each assay's own transition graph. Only CAPSD and PHOT reach k = 9, and they disagree, so the depth question is answered per assay rather than pooled.

### CAPSD (length 735, 89.3% of k=1 chain edges seen in training)

| k | lam=1 lat/id | lam=1 corr | lam=10 lat/id | lam=10 corr | lam=30 lat/id | lam=30 corr | lam=1 raw latent_mse | lam=1 identity_mse |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.2995 | 0.9886 | 0.2982 | 0.9909 | 0.3131 | 0.9907 | 957.5 | 3166.0 |
| 2 | 0.3225 | 0.9751 | 0.3252 | 0.9795 | 0.3527 | 0.9828 | 2045.7 | 6303.8 |
| 3 | 0.3195 | 0.9638 | 0.3236 | 0.9681 | 0.3554 | 0.9728 | 3003.9 | 9356.4 |
| 4 | 0.3265 | 0.9489 | 0.3310 | 0.9507 | 0.3645 | 0.9629 | 4138.7 | 12602.9 |
| 5 | 0.3235 | 0.9272 | 0.3257 | 0.9320 | 0.3601 | 0.9430 | 5144.0 | 15804.1 |
| 6 | 0.3207 | 0.8986 | 0.3210 | 0.9068 | 0.3576 | 0.9190 | 6048.7 | 18799.4 |
| 7 | 0.3187 | 0.8664 | 0.3178 | 0.8662 | 0.3567 | 0.8812 | 6940.6 | 21738.3 |
| 8 | 0.3217 | 0.8101 | 0.3193 | 0.8182 | 0.3599 | 0.8264 | 8006.1 | 24841.3 |
| 9 | 0.3272 | 0.7240 | 0.3233 | 0.7331 | 0.3673 | 0.7183 | 9100.9 | 27778.9 |

Reward correlation lost between k = 1 and k = 9: **lambda=1 +0.2647**, **lambda=10 +0.2578**, **lambda=30 +0.2724**. Raw one-step latent error grows 9.5x over 9 steps at lambda = 1 (the ratio column falls only because the identity baseline grows faster).

### PHOT (length 118, 5.1% of k=1 chain edges seen in training)

| k | lam=1 lat/id | lam=1 corr | lam=10 lat/id | lam=10 corr | lam=30 lat/id | lam=30 corr | lam=1 raw latent_mse | lam=1 identity_mse |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.0372 | 0.9975 | 0.0362 | 0.9979 | 0.0359 | 0.9983 | 149.4 | 4018.6 |
| 2 | 0.0358 | 0.9954 | 0.0344 | 0.9963 | 0.0338 | 0.9967 | 292.6 | 8190.5 |
| 3 | 0.0331 | 0.9933 | 0.0322 | 0.9944 | 0.0315 | 0.9950 | 412.1 | 12437.2 |
| 4 | 0.0324 | 0.9904 | 0.0317 | 0.9919 | 0.0299 | 0.9925 | 550.4 | 16965.4 |
| 5 | 0.0304 | 0.9876 | 0.0304 | 0.9907 | 0.0280 | 0.9903 | 650.6 | 21373.5 |
| 6 | 0.0289 | 0.9842 | 0.0299 | 0.9882 | 0.0267 | 0.9875 | 743.4 | 25751.5 |
| 7 | 0.0281 | 0.9813 | 0.0298 | 0.9869 | 0.0253 | 0.9858 | 837.4 | 29841.0 |
| 8 | 0.0268 | 0.9797 | 0.0298 | 0.9866 | 0.0245 | 0.9849 | 912.7 | 34009.3 |
| 9 | 0.0260 | 0.9747 | 0.0298 | 0.9848 | 0.0232 | 0.9835 | 984.0 | 37846.7 |

Reward correlation lost between k = 1 and k = 9: **lambda=1 +0.0228**, **lambda=10 +0.0131**, **lambda=30 +0.0148**. Raw one-step latent error grows 6.6x over 9 steps at lambda = 1 (the ratio column falls only because the identity baseline grows faster).

> **Depth capability is assay-dependent and lambda-independent.** CAPSD loses 0.265 of reward correlation by k = 9 and PHOT loses 0.023 -- a gap of 0.24, an order of magnitude. Across the three weights that gap moves by at most 0.0077 on CAPSD. Whatever decides whether this world model can be rolled out nine steps, it is not the SIGReg weight.

> Note it is not edge familiarity either, and in the direction that rules the easy explanation out: CAPSD had 89% of its chain edges in training and collapses, PHOT had 5% and holds. The two differ by 735 vs 118 residues.

