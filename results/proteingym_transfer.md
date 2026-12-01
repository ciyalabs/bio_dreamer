# Does the pooled encoder transfer across the seven planning assays?

Leave-one-assay-out, `westlake-repl_SaProt_650M_AF2` pooled embeddings, ridge, every arm scored on the same held-out rows. `emb-transfer` trains on the other six assays with each assay z-scored; `emb-local` trains on 2000 variants of the held-out assay itself. Mean of 3 seeds.

Site-pair indicators are **not defined** here -- these assays are not combinatorially complete over a fixed site set -- which is exactly the case the encoder is supposed to serve.

| held-out assay | precision@100 transfer | precision@100 local | ρ transfer | ρ local |
|---|---:|---:|---:|---:|
| CAPSD_AAV2S_Sinai_2021 | 0.000 | 0.000 | -0.160 | 0.488 |
| D7PM05_CLYGR_Somermeyer_2022 | 0.000 | 0.013 | 0.102 | 0.468 |
| GCN4_YEAST_Staller_2018 | 0.013 | 0.183 | -0.161 | 0.523 |
| GFP_AEQVI_Sarkisyan_2016 | 0.000 | 0.003 | 0.155 | 0.561 |
| PHOT_CHLRE_Chen_2023 | 0.000 | 0.047 | -0.415 | 0.893 |
| Q6WV12_9MAXI_Somermeyer_2022 | 0.000 | 0.017 | 0.103 | 0.400 |
| Q8WTC7_9CNID_Somermeyer_2022 | 0.000 | 0.000 | 0.143 | 0.265 |
| **mean** | **0.002** | **0.038** | | |

**Bold** means transfer beat training on the assay's own data.

