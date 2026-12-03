# Does the reported metric invert model-class ordering across the benchmark?

Registered in `PREREGISTRATION.md` Amendment 2026-12-03 (b) **before this ran**. No model was fit here. Each assay is averaged over every (pool, budget, seed) cell in which **both** the additive (`order1`) and pairwise (`order2`) one-hot classes were measured, so the comparison is paired.

**17 of 68 assays are inverted**: global Spearman rho prefers the *additive* class while precision@100 prefers the *pairwise* class. A method chosen on the metric these benchmarks report is therefore the worse method for design in 25% of assays.

| outcome | assays | share |
|---|---:|---:|
| **inverted** (rho prefers additive, precision prefers pairwise) | 17 | 25% |
| both metrics prefer pairwise | 31 | 46% |
| both metrics prefer additive | 7 | 10% |

## The two registered predictions

| # | claim | verdict | measured |
|---|---|---|---|
| **A1** | the inversion is the common case | **FAIL** | 17 of 68 assays, against a bar of a majority |
| **A2** | it is not an artifact of near-ties | **FAIL** | median |rho gap| 0.016, median |precision gap| 0.063, bar 0.02 |

## Every assay

| assay | max order | rho additive | rho pairwise | prec additive | prec pairwise | inverted |
|---|---:|---:|---:|---:|---:|---|
| `CAPSD_AAV2S_Sinai_2021` | 28 | +0.499 | +0.573 | 0.117 | 0.389 | no |
| `SPG1_STRSG_Wu_2016` | 4 | +0.452 | +0.329 | 0.446 | 0.700 | **yes** |
| `GFP_AEQVI_Sarkisyan_2016` | 15 | +0.593 | +0.602 | 0.110 | 0.324 | no |
| `F7YBW8_MESOW_Ding_2023` | 10 | +0.591 | +0.462 | 0.427 | 0.610 | **yes** |
| `HECD1_HUMAN_Tsuboyama_2023_3DKM` | 2 | +0.640 | +0.611 | 0.402 | 0.578 | **yes** |
| `POLG_PESV_Tsuboyama_2023_2MXD` | 2 | +0.607 | +0.529 | 0.355 | 0.507 | **yes** |
| `RASK_HUMAN_Weng_2022_abundance` | 2 | +0.539 | +0.572 | 0.271 | 0.411 | no |
| `D7PM05_CLYGR_Somermeyer_2022` | 23 | +0.502 | +0.519 | 0.141 | 0.276 | no |
| `GRB2_HUMAN_Faure_2021` | 2 | +0.599 | +0.601 | 0.282 | 0.415 | no |
| `YAP1_HUMAN_Araya_2012` | 2 | +0.504 | +0.487 | 0.383 | 0.512 | **yes** |
| `Q6WV12_9MAXI_Somermeyer_2022` | 13 | +0.594 | +0.577 | 0.356 | 0.482 | **yes** |
| `SPG1_STRSG_Olson_2014` | 2 | +0.619 | +0.644 | 0.322 | 0.439 | no |
| `PHOT_CHLRE_Chen_2023` | 15 | +0.837 | +0.871 | 0.482 | 0.588 | no |
| `RASK_HUMAN_Weng_2022_binding-DARPin_K55` | 2 | +0.612 | +0.633 | 0.255 | 0.359 | no |
| `A4_HUMAN_Seuma_2022` | 2 | +0.620 | +0.639 | 0.437 | 0.540 | no |
| `PABP_YEAST_Melamed_2013` | 2 | +0.480 | +0.446 | 0.192 | 0.293 | **yes** |
| `DLG4_HUMAN_Faure_2021` | 2 | +0.653 | +0.669 | 0.222 | 0.297 | no |
| `MTHR_HUMAN_Weile_2021` | 1 | +0.297 | +0.294 | 0.128 | 0.197 | **yes** |
| `CP2C9_HUMAN_Amorosi_2021_activity` | 1 | +0.326 | +0.320 | 0.157 | 0.220 | **yes** |
| `MET_HUMAN_Estevam_2023` | 1 | +0.284 | +0.300 | 0.127 | 0.188 | no |
| `RDRP_I33A0_Li_2023` | 1 | +0.261 | +0.285 | 0.147 | 0.208 | no |
| `LGK_LIPST_Klesmith_2015` | 1 | +0.302 | +0.297 | 0.180 | 0.238 | **yes** |
| `F7YBW8_MESOW_Aakre_2015` | 4 | +0.463 | +0.287 | 0.782 | 0.835 | **yes** |
| `AMIE_PSEAE_Wrenbeck_2017` | 1 | +0.334 | +0.350 | 0.138 | 0.190 | no |
| `POLG_DEN26_Suphatrakul_2023` | 1 | +0.326 | +0.325 | 0.187 | 0.237 | **yes** |
| `P53_HUMAN_Giacomelli_2018_Null_Nutlin` | 1 | +0.329 | +0.317 | 0.238 | 0.288 | **yes** |
| `S22A1_HUMAN_Yee_2023_activity` | 1 | +0.306 | +0.316 | 0.155 | 0.198 | no |
| `POLG_CXB3N_Mattenberger_2021` | 1 | +0.288 | +0.311 | 0.237 | 0.278 | no |
| `HIS7_YEAST_Pokusaeva_2019` | 28 | +0.470 | +0.453 | 0.035 | 0.076 | **yes** |
| `S22A1_HUMAN_Yee_2023_abundance` | 1 | +0.300 | +0.298 | 0.157 | 0.195 | **yes** |
| `C6KNH7_9INFA_Lee_2018` | 1 | +0.338 | +0.329 | 0.208 | 0.243 | **yes** |
| `MK01_HUMAN_Brenan_2016` | 1 | +0.263 | +0.282 | 0.183 | 0.215 | no |
| `P53_HUMAN_Giacomelli_2018_WT_Nutlin` | 1 | +0.378 | +0.387 | 0.212 | 0.242 | no |
| `HXK4_HUMAN_Gersing_2022_activity` | 1 | +0.309 | +0.311 | 0.192 | 0.218 | no |
| `CBS_HUMAN_Sun_2020` | 1 | +0.264 | +0.276 | 0.167 | 0.193 | no |
| `HXK4_HUMAN_Gersing_2023_abundance` | 1 | +0.263 | +0.284 | 0.147 | 0.163 | no |
| `ENV_HV1BR_Haddox_2016` | 1 | +0.215 | +0.218 | 0.103 | 0.118 | no |
| `PTEN_HUMAN_Mighell_2018` | 1 | +0.267 | +0.287 | 0.118 | 0.132 | no |
| `MSH2_HUMAN_Jia_2020` | 1 | +0.279 | +0.294 | 0.175 | 0.187 | no |
| `A0A192B1T2_9HIV1_Haddox_2018` | 1 | +0.329 | +0.340 | 0.247 | 0.258 | no |
| `A0A140D2T1_ZIKV_Sourisseau_2019` | 1 | +0.248 | +0.268 | 0.270 | 0.280 | no |
| `P53_HUMAN_Giacomelli_2018_Null_Etoposide` | 1 | +0.301 | +0.305 | 0.193 | 0.202 | no |
| `CP2C9_HUMAN_Amorosi_2021_abundance` | 1 | +0.298 | +0.295 | 0.148 | 0.157 | **yes** |
| `HSP82_YEAST_Flynn_2019` | 1 | +0.280 | +0.283 | 0.185 | 0.190 | no |
| `OXDA_RHOTO_Vanella_2023_activity` | 1 | +0.266 | +0.295 | 0.188 | 0.192 | no |
| `A4D664_9INFA_Soh_2019` | 1 | +0.314 | +0.318 | 0.285 | 0.287 | no |
| `NCAP_I34A1_Doud_2015` | 1 | +0.274 | +0.283 | 0.205 | 0.207 | no |
| `CCR5_HUMAN_Gill_2023` | 1 | +0.242 | +0.258 | 0.170 | 0.170 | no |
| `ADRB2_HUMAN_Jones_2020` | 1 | +0.262 | +0.288 | 0.185 | 0.182 | no |
| `OXDA_RHOTO_Vanella_2023_expression` | 1 | +0.304 | +0.312 | 0.225 | 0.220 | no |
| `R1AB_SARS2_Flynn_2022` | 1 | +0.343 | +0.349 | 0.157 | 0.152 | no |
| `PAI1_HUMAN_Huttinger_2021` | 1 | +0.238 | +0.262 | 0.167 | 0.157 | no |
| `HEM3_HUMAN_Loggerenberg_2023` | 1 | +0.254 | +0.264 | 0.148 | 0.137 | no |
| `HMDH_HUMAN_Jiang_2019` | 1 | +0.321 | +0.313 | 0.168 | 0.155 | no |
| `CAS9_STRP1_Spencer_2017_positive` | 1 | +0.234 | +0.248 | 0.167 | 0.152 | no |
| `PRKN_HUMAN_Clausen_2023` | 1 | +0.329 | +0.319 | 0.207 | 0.190 | no |
| `KCNJ2_MOUSE_Coyote-Maestas_2022_function` | 1 | +0.244 | +0.261 | 0.147 | 0.130 | no |
| `Q8WTC7_9CNID_Somermeyer_2022` | 43 | +0.530 | +0.546 | 0.563 | 0.545 | no |
| `KCNJ2_MOUSE_Coyote-Maestas_2022_surface` | 1 | +0.252 | +0.269 | 0.195 | 0.175 | no |
| `I6TAH8_I68A0_Doud_2015` | 1 | +0.315 | +0.329 | 0.257 | 0.235 | no |
| `SC6A4_HUMAN_Young_2021` | 1 | +0.288 | +0.284 | 0.165 | 0.140 | no |
| `PTEN_HUMAN_Matreyek_2021` | 1 | +0.313 | +0.329 | 0.165 | 0.138 | no |
| `PPM1D_HUMAN_Miller_2022` | 1 | +0.316 | +0.311 | 0.192 | 0.163 | no |
| `A0A2Z5U3Z0_9INFA_Doud_2016` | 1 | +0.339 | +0.335 | 0.260 | 0.230 | no |
| `SHOC2_HUMAN_Kwon_2022` | 1 | +0.281 | +0.290 | 0.197 | 0.165 | no |
| `Q2N0S5_9HIV1_Haddox_2018` | 1 | +0.354 | +0.341 | 0.252 | 0.217 | no |
| `PPARG_HUMAN_Majithia_2016` | 1 | +0.426 | +0.394 | 0.282 | 0.235 | no |
| `A4GRB6_PSEAI_Chen_2020` | 1 | +0.366 | +0.368 | 0.330 | 0.198 | no |

## ⚠️ Unregistered observation, computed after A1 and A2 failed

Recorded as an observation and **not** as a finding, because it was computed after the
registered predictions failed and is exactly the kind of quantity a pre-registration exists to
stop being promoted. It is reported because it changes how the failure should be read.

Across all 68 assays, the absolute gap between the additive and pairwise classes is:

| metric | median gap | mean gap |
|---|---:|---:|
| global Spearman rho | 0.0152 | 0.0213 |
| precision@100 | 0.0333 | 0.0584 |

The precision gap exceeds the rank-correlation gap in **55 of 68 assays**, and the median gap
is **2.2 times larger**. So the registered framing was wrong in a specific way. The problem with
reporting rank correlation is not mainly that it *inverts* the ordering of model classes, which
it does in 17 of 68 assays. It is that rank correlation is close to **blind** to a distinction
that precision@100 resolves, separating the two classes by 0.015 where the design metric
separates them by 0.033.

**This must be tested before it is claimed.** It is not registered, it was found after the fact,
and it is reported here so that it can be registered and tested properly rather than written
into a paper on the strength of having been noticed.
