# How accurate must the surrogate be before planning beats greedy?

Synthetic surrogates against the true landscape, swept on two axes: **global Spearman** (left) and **precision@B**, the fraction of the landscape's true top-B that the surrogate's own top-B contains (right). Everything is charged in **distinct true-oracle calls**, the currency H4 uses: `CountingOracle` charges greedy for every neighbour, so a 4-site budget of 100 buys it roughly one step.

Each cell is the best true fitness found, mean over 5 seeds. The additive null is the baseline that matters: under a fixed budget it is stronger than greedy on every landscape here.

### GB1, budget 100

optimum **8.7620** · wild type 1.0000 · greedy **4.0460** (±0.0000, hit 0%) · additive-null **5.0753** (100 calls) · random 2.3089

| global ρ | best found | hit | | precision@B | best found | hit |
|---:|---:|---:|---|---:|---:|---:|
| 0.30 | 3.9991 | 0% | | 0.00 | 2.9649 | 0% |
| 0.50 | 4.2736 | 0% | | 0.02 | **6.1512** | 0% |
| 0.60 | 4.1652 | 0% | | 0.05 | **6.7458** | 0% |
| 0.70 | 4.6498 | 0% | | 0.10 | **6.9607** | 0% |
| 0.80 | 5.0378 | 0% | | 0.20 | **7.9347** | 40% |
| 0.90 | 4.9865 | 0% | | 0.50 | **8.6186** | 80% |
| 0.95 | **6.4754** | 0% | | 1.00 | **8.7620** | 100% |
| 0.99 | **6.5731** | 0% | |  | |  |

**Bold** beats BOTH greedy and the additive null.

### GB1, budget 300

optimum **8.7620** · wild type 1.0000 · greedy **5.7720** (±0.0000, hit 0%) · additive-null **7.2287** (300 calls) · random 4.7360

| global ρ | best found | hit | | precision@B | best found | hit |
|---:|---:|---:|---|---:|---:|---:|
| 0.30 | 4.6259 | 0% | | 0.00 | 2.8999 | 0% |
| 0.50 | 5.3829 | 0% | | 0.02 | 5.4210 | 0% |
| 0.60 | 5.7789 | 0% | | 0.05 | 6.0564 | 0% |
| 0.70 | 5.2185 | 0% | | 0.10 | **7.5880** | 0% |
| 0.80 | 5.7329 | 0% | | 0.20 | **7.9551** | 20% |
| 0.90 | 6.6095 | 0% | | 0.50 | **8.3319** | 40% |
| 0.95 | 6.8082 | 0% | | 1.00 | **8.7620** | 100% |
| 0.99 | **7.2827** | 20% | |  | |  |

**Bold** beats BOTH greedy and the additive null.

### TrpB4, budget 100

optimum **1.0000** · wild type 0.4081 · greedy **0.7529** (±0.0000, hit 0%) · additive-null **0.7491** (100 calls) · random 0.4299

| global ρ | best found | hit | | precision@B | best found | hit |
|---:|---:|---:|---|---:|---:|---:|
| 0.30 | 0.5904 | 0% | | 0.00 | 0.3953 | 0% |
| 0.50 | 0.6500 | 0% | | 0.02 | **0.8148** | 0% |
| 0.60 | 0.6849 | 0% | | 0.05 | **0.7946** | 0% |
| 0.70 | 0.6657 | 0% | | 0.10 | **0.8524** | 0% |
| 0.80 | 0.7182 | 0% | | 0.20 | **0.9573** | 40% |
| 0.90 | 0.7367 | 0% | | 0.50 | **0.9554** | 40% |
| 0.95 | **0.8502** | 0% | | 1.00 | **1.0000** | 100% |
| 0.99 | **0.8478** | 20% | |  | |  |

**Bold** beats BOTH greedy and the additive null.

### TrpB4, budget 300

optimum **1.0000** · wild type 0.4081 · greedy **0.7529** (±0.0000, hit 0%) · additive-null **0.7529** (300 calls) · random 0.5928

| global ρ | best found | hit | | precision@B | best found | hit |
|---:|---:|---:|---|---:|---:|---:|
| 0.30 | 0.6491 | 0% | | 0.00 | 0.3762 | 0% |
| 0.50 | 0.7092 | 0% | | 0.02 | **0.7935** | 0% |
| 0.60 | 0.7251 | 0% | | 0.05 | **0.7992** | 0% |
| 0.70 | 0.7088 | 0% | | 0.10 | **0.8313** | 0% |
| 0.80 | 0.7463 | 0% | | 0.20 | **0.9511** | 60% |
| 0.90 | **0.7758** | 0% | | 0.50 | **0.9430** | 40% |
| 0.95 | **0.8751** | 0% | | 1.00 | **1.0000** | 100% |
| 0.99 | **0.8872** | 20% | |  | |  |

**Bold** beats BOTH greedy and the additive null.

### TEV, budget 100

optimum **1.4044** · wild type 0.4144 · greedy **0.5373** (±0.0000, hit 0%) · additive-null **0.5373** (100 calls) · random 0.3645

| global ρ | best found | hit | | precision@B | best found | hit |
|---:|---:|---:|---|---:|---:|---:|
| 0.30 | **0.5378** | 0% | | 0.00 | 0.3514 | 0% |
| 0.50 | **0.6234** | 0% | | 0.02 | **0.8110** | 0% |
| 0.60 | **0.7613** | 0% | | 0.05 | **1.1191** | 20% |
| 0.70 | **0.9238** | 0% | | 0.10 | **1.1430** | 20% |
| 0.80 | **0.8819** | 0% | | 0.20 | **1.1794** | 20% |
| 0.90 | **0.6200** | 0% | | 0.50 | **1.3529** | 80% |
| 0.95 | **0.6948** | 0% | | 1.00 | **1.4044** | 100% |
| 0.99 | **0.9412** | 20% | |  | |  |

**Bold** beats BOTH greedy and the additive null.

### TEV, budget 300

optimum **1.4044** · wild type 0.4144 · greedy **0.5576** (±0.0400, hit 0%) · additive-null **0.5373** (300 calls) · random 0.4955

| global ρ | best found | hit | | precision@B | best found | hit |
|---:|---:|---:|---|---:|---:|---:|
| 0.30 | **0.7659** | 20% | | 0.00 | 0.4026 | 0% |
| 0.50 | **0.7765** | 0% | | 0.02 | **0.6751** | 0% |
| 0.60 | **0.8290** | 0% | | 0.05 | **1.0058** | 0% |
| 0.70 | **0.9644** | 0% | | 0.10 | **1.0777** | 20% |
| 0.80 | **0.8941** | 0% | | 0.20 | **1.1136** | 0% |
| 0.90 | **0.9739** | 0% | | 0.50 | **1.3608** | 80% |
| 0.95 | **0.7951** | 0% | | 1.00 | **1.4044** | 100% |
| 0.99 | **1.1051** | 20% | |  | |  |

**Bold** beats BOTH greedy and the additive null.

## Where the surrogate the planner actually searched sits on this axis

| assay | n | global ρ | precision@100 | precision@300 |
|---|---:|---:|---:|---:|
| CAPSD_AAV2S_Sinai_2021 | 30963 | 0.586 | 0.000 | 0.007 |
| D7PM05_CLYGR_Somermeyer_2022 | 13198 | 0.322 | 0.020 | 0.087 |
| GCN4_YEAST_Staller_2018 | 2550 | 0.162 | 0.100 | 0.177 |
| GFP_AEQVI_Sarkisyan_2016 | 37853 | 0.335 | 0.000 | 0.013 |
| PHOT_CHLRE_Chen_2023 | 165231 | 0.791 | 0.040 | 0.080 |
| Q6WV12_9MAXI_Somermeyer_2022 | 14268 | 0.408 | 0.040 | 0.047 |
| Q8WTC7_9CNID_Somermeyer_2022 | 21049 | 0.267 | 0.130 | 0.083 |

Mean precision@100 is **0.047**, against the **0.05-0.10** this sweep finds sufficient to beat both greedy and the additive null. Two assays sit at **0.000**.

> **Global Spearman does not buy top-k precision here. It anti-correlates with it** -- spearman(global rho, precision@100) = **-0.509**, at B = 300 **-0.714**, over 7 assays. PHOT has the best global rho (0.791) and a precision@100 of 0.040; GCN4 has the worst (0.162) and the best precision@100 (0.100). With seven points the SIGN is weak evidence, but the absence of a positive relationship is not: **the quantity H1 was scored on is close to unrelated to the quantity a planner consumes.**

