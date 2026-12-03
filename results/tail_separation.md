# Does tail separation predict whether modelling beats screening?

Registered in `PREREGISTRATION.md` Amendment 2026-12-03 (b) **before this ran**. The statistic is model-free: the mean of an assay's top 100 minus its pool median, in units of the pool's standard deviation, on the same 20,000-variant pool the equal-read protocol samples. Outcomes are taken from the committed study rather than recomputed.

**Across 68 assays, tail separation correlates +0.322 (Spearman) with the mean model-minus-screening precision@100 margin.**

## The three registered predictions

| # | claim | verdict | measured |
|---|---|---|---|
| **B1** | separation predicts the advantage | **PASS** | Spearman +0.322, bar +0.30 |
| **B2** | HIS3 is genuinely extreme | **PASS** | HIS3 0.89 against a bottom-decile cut of 1.30 |
| **B3** | assays that lose have thinner tails | **PASS** | mean separation 2.13 among 20 assays with a loss against 2.81 among 48 without |

## Every assay, sorted by tail separation

| assay | top-100 SDs above median | mean margin | cells lost | 
|---|---:|---:|---:|
| `R1AB_SARS2_Flynn_2022` | 0.32 | +0.008 | 1 / 3 |
| `MET_HUMAN_Estevam_2023` | 0.50 | +0.004 | 2 / 3 |
| `GFP_AEQVI_Sarkisyan_2016` | 0.64 | +0.056 | 0 / 6 |
| `MTHR_HUMAN_Weile_2021` | 0.86 | -0.027 | 3 / 3 |
| `HIS7_YEAST_Pokusaeva_2019` | 0.89 | -0.013 | 7 / 12 |
| `PTEN_HUMAN_Mighell_2018` | 1.18 | +0.003 | 1 / 3 |
| `PRKN_HUMAN_Clausen_2023` | 1.24 | +0.207 | 0 / 3 |
| `P53_HUMAN_Giacomelli_2018_Null_Etoposide` | 1.32 | +0.104 | 0 / 3 |
| `RASK_HUMAN_Weng_2022_binding-DARPin_K55` | 1.38 | +0.181 | 0 / 5 |
| `A4GRB6_PSEAI_Chen_2020` | 1.39 | +0.131 | 0 / 3 |
| `KCNJ2_MOUSE_Coyote-Maestas_2022_surface` | 1.41 | +0.068 | 0 / 3 |
| `S22A1_HUMAN_Yee_2023_abundance` | 1.45 | +0.074 | 0 / 3 |
| `CP2C9_HUMAN_Amorosi_2021_abundance` | 1.51 | +0.026 | 1 / 3 |
| `PPARG_HUMAN_Majithia_2016` | 1.53 | +0.127 | 0 / 3 |
| `HXK4_HUMAN_Gersing_2023_abundance` | 1.53 | +0.023 | 0 / 3 |
| `MSH2_HUMAN_Jia_2020` | 1.59 | +0.031 | 1 / 3 |
| `LGK_LIPST_Klesmith_2015` | 1.59 | +0.081 | 0 / 3 |
| `S22A1_HUMAN_Yee_2023_activity` | 1.60 | +0.024 | 1 / 3 |
| `SPG1_STRSG_Olson_2014` | 1.63 | +0.336 | 0 / 9 |
| `SC6A4_HUMAN_Young_2021` | 1.72 | -0.007 | 2 / 3 |
| `Q6WV12_9MAXI_Somermeyer_2022` | 1.77 | +0.284 | 0 / 5 |
| `Q2N0S5_9HIV1_Haddox_2018` | 1.79 | +0.094 | 0 / 3 |
| `DLG4_HUMAN_Faure_2021` | 1.79 | +0.124 | 0 / 3 |
| `CP2C9_HUMAN_Amorosi_2021_activity` | 1.81 | +0.052 | 1 / 3 |
| `PAI1_HUMAN_Huttinger_2021` | 1.81 | +0.034 | 1 / 3 |
| `PTEN_HUMAN_Matreyek_2021` | 1.88 | +0.018 | 1 / 3 |
| `HMDH_HUMAN_Jiang_2019` | 1.89 | +0.025 | 0 / 3 |
| `AMIE_PSEAE_Wrenbeck_2017` | 1.92 | +0.150 | 0 / 3 |
| `HSP82_YEAST_Flynn_2019` | 1.94 | +0.062 | 0 / 3 |
| `CCR5_HUMAN_Gill_2023` | 2.04 | +0.028 | 1 / 3 |
| `P53_HUMAN_Giacomelli_2018_WT_Nutlin` | 2.09 | +0.102 | 0 / 3 |
| `A0A192B1T2_9HIV1_Haddox_2018` | 2.10 | +0.144 | 0 / 3 |
| `D7PM05_CLYGR_Somermeyer_2022` | 2.14 | +0.096 | 0 / 5 |
| `HEM3_HUMAN_Loggerenberg_2023` | 2.18 | -0.016 | 2 / 3 |
| `CAPSD_AAV2S_Sinai_2021` | 2.27 | +0.111 | 0 / 6 |
| `A4_HUMAN_Seuma_2022` | 2.28 | +0.366 | 0 / 3 |
| `OXDA_RHOTO_Vanella_2023_expression` | 2.35 | +0.105 | 0 / 3 |
| `POLG_DEN26_Suphatrakul_2023` | 2.43 | +0.093 | 0 / 3 |
| `MK01_HUMAN_Brenan_2016` | 2.43 | +0.050 | 1 / 3 |
| `PHOT_CHLRE_Chen_2023` | 2.49 | +0.389 | 0 / 6 |
| `POLG_PESV_Tsuboyama_2023_2MXD` | 2.49 | +0.371 | 0 / 3 |
| `A0A2Z5U3Z0_9INFA_Doud_2016` | 2.55 | +0.136 | 0 / 3 |
| `SHOC2_HUMAN_Kwon_2022` | 2.67 | +0.039 | 0 / 3 |
| `Q8WTC7_9CNID_Somermeyer_2022` | 2.68 | +0.401 | 0 / 6 |
| `HECD1_HUMAN_Tsuboyama_2023_3DKM` | 2.70 | +0.323 | 0 / 3 |
| `RASK_HUMAN_Weng_2022_abundance` | 2.75 | +0.227 | 0 / 5 |
| `C6KNH7_9INFA_Lee_2018` | 2.77 | +0.065 | 0 / 3 |
| `CBS_HUMAN_Sun_2020` | 2.86 | +0.033 | 1 / 3 |
| `PPM1D_HUMAN_Miller_2022` | 2.91 | +0.033 | 0 / 3 |
| `PABP_YEAST_Melamed_2013` | 2.92 | +0.143 | 0 / 5 |
| `GRB2_HUMAN_Faure_2021` | 2.94 | +0.212 | 0 / 5 |
| `KCNJ2_MOUSE_Coyote-Maestas_2022_function` | 2.95 | +0.009 | 1 / 3 |
| `NCAP_I34A1_Doud_2015` | 3.04 | +0.064 | 0 / 3 |
| `P53_HUMAN_Giacomelli_2018_Null_Nutlin` | 3.09 | +0.142 | 0 / 3 |
| `F7YBW8_MESOW_Ding_2023` | 3.12 | +0.355 | 0 / 3 |
| `RDRP_I33A0_Li_2023` | 3.13 | +0.075 | 0 / 3 |
| `I6TAH8_I68A0_Doud_2015` | 3.17 | +0.173 | 0 / 3 |
| `POLG_CXB3N_Mattenberger_2021` | 3.46 | +0.122 | 0 / 3 |
| `OXDA_RHOTO_Vanella_2023_activity` | 3.48 | +0.011 | 1 / 3 |
| `CAS9_STRP1_Spencer_2017_positive` | 3.72 | +0.016 | 0 / 3 |
| `ADRB2_HUMAN_Jones_2020` | 3.77 | +0.028 | 1 / 3 |
| `HXK4_HUMAN_Gersing_2022_activity` | 4.08 | +0.145 | 0 / 3 |
| `YAP1_HUMAN_Araya_2012` | 5.36 | +0.292 | 0 / 3 |
| `A4D664_9INFA_Soh_2019` | 6.44 | +0.116 | 0 / 3 |
| `F7YBW8_MESOW_Aakre_2015` | 7.05 | +0.638 | 0 / 3 |
| `ENV_HV1BR_Haddox_2016` | 7.21 | -0.003 | 1 / 3 |
| `A0A140D2T1_ZIKV_Sourisseau_2019` | 7.43 | +0.143 | 0 / 3 |
| `SPG1_STRSG_Wu_2016` | 10.28 | +0.410 | 0 / 6 |
