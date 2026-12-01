# Does a learned adapter make epistasis transfer?

Same leave-one-protein-out folds, targets and metric as `results/epistasis_transfer.md`, so these numbers are directly comparable to its fixed-random-projection result of **+0.028**. Mean of 3 seeds.

`onehot-only` is the control that matters: the adapter removed, so the model sees only which residues were swapped. Anything `learned` does not beat it by is amino-acid chemistry rather than the encoder.

| held-out protein | doubles | onehot-only | learned (adapter) |
|---|---:|---:|---:|
| SPG1_STRSG_Wu_2016 | 2091 | +0.027 | +0.250 |
| F7YBW8_MESOW_Aakre_2015 | 499 | +0.172 | +0.129 |
| D7PM05_CLYGR_Somermeyer_2022 | 9517 | +0.018 | +0.046 |
| Q6WV12_9MAXI_Somermeyer_2022 | 15717 | -0.003 | +0.029 |
| Q8WTC7_9CNID_Somermeyer_2022 | 10822 | +0.009 | +0.019 |
| GFP_AEQVI_Sarkisyan_2016 | 11954 | -0.005 | +0.000 |
| CAPSD_AAV2S_Sinai_2021 | 10833 | -0.015 | -0.007 |
| PHOT_CHLRE_Chen_2023 | 176 | +0.118 | -0.051 |
| **mean** | | **+0.040** | **+0.052** |

Learned adapter **+0.052**, residue identities alone **+0.040**, fixed random projection **+0.028**, within-protein ceiling **+0.414**.

## Is the adapter's gain real?

Across all 8 folds the gain over residue identities alone is +0.0120 (median +0.0095), Wilcoxon signed-rank p = 0.547. On its own that is nothing.

But the aggregate is dominated by the two smallest folds, which are also the least stable across seeds:

| fold | doubles | Δ(learned − onehot) | seed sd |
|---|---:|---:|---:|
| SPG1_STRSG_Wu_2016 | 2091 | +0.223 | 0.301 |
| Q6WV12_9MAXI_Somermeyer_2022 | 15717 | +0.032 | 0.008 |
| D7PM05_CLYGR_Somermeyer_2022 | 9517 | +0.028 | 0.020 |
| Q8WTC7_9CNID_Somermeyer_2022 | 10822 | +0.010 | 0.007 |
| CAPSD_AAV2S_Sinai_2021 | 10833 | +0.008 | 0.023 |
| GFP_AEQVI_Sarkisyan_2016 | 11954 | +0.005 | 0.002 |
| F7YBW8_MESOW_Aakre_2015 | 499 | -0.042 | 0.124 |
| PHOT_CHLRE_Chen_2023 | 176 | -0.168 | 0.212 |

Restricted to the 5 folds with more than 5,000 doubles, where the seed sd is 0.002-0.023, the adapter beats residue identities on **5/5** folds, by +0.0168 on average. So there IS a small reproducible encoder contribution -- it is simply tiny: about 4% of the within-protein ceiling.

> **The conclusion is about scope, not about failure.** Epistasis is roughly eight times more learnable within a protein (+0.414) than across proteins (+0.052), and the encoder moves the cross-protein number by ~+0.017. That argues for fitting the interaction model PER PROTEIN -- which is already what the proposal specifies for World Model B, whose adapter is fitted to one protein's encoder states and whose position embedding is sized to that protein's length. The reward model should be scoped the same way.

**What this does not establish.** One architecture, 60 epochs, no hyperparameter search. A negative result from a single configuration is weaker than a positive one would have been. What is apples-to-apples, and therefore solid, is the comparison against `onehot-only`: identical training setup, identical folds, the adapter the only difference.

