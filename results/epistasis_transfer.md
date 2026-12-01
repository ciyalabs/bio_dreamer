# Does epistasis transfer across proteins, where fitness does not?

`eps_ij = F(ij) - F(i) - F(j) + F(WT)` is invariant under any affine rescaling of F, so the assay-to-assay scale and offset differences that make absolute fitness incomparable should cancel. Features are built only from the wild-type per-residue encoder states at the two mutated positions and the residue identities, so nothing is indexed by position or assay and the model applies to a protein it has never seen.

Compare against `results/proteingym_transfer.md`, where cross-assay FITNESS transfer scored mean precision@100 = 0.002 with negative Spearman on three of seven assays.

| held-out protein | doubles | ρ(eps) transferred | ρ(eps) within-protein |
|---|---:|---:|---:|
| F7YBW8_MESOW_Aakre_2015 | 499 | +0.280 | +0.698 |
| D7PM05_CLYGR_Somermeyer_2022 | 9517 | +0.077 | +0.244 |
| Q8WTC7_9CNID_Somermeyer_2022 | 10822 | +0.048 | +0.150 |
| Q6WV12_9MAXI_Somermeyer_2022 | 15717 | +0.034 | +0.207 |
| GFP_AEQVI_Sarkisyan_2016 | 11954 | +0.010 | +0.134 |
| CAPSD_AAV2S_Sinai_2021 | 10833 | -0.002 | +0.312 |
| PHOT_CHLRE_Chen_2023 | 176 | -0.045 | +0.838 |
| SPG1_STRSG_Wu_2016 | 2091 | -0.180 | +0.731 |
| **mean** | | **+0.028** | **+0.414** |

Transferred mean ρ(eps) = **+0.028**; within-protein **+0.414**. **Epistasis does not transfer either**, so the affine-invariance argument is not sufficient and the limit is the representation rather than the assay-comparability problem.

