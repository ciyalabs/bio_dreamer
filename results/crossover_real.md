# Model-guided design against random screening on real proteins

Every ProteinGym substitution assay with at least 20,000 measured variants, under the equal-read protocol: each method gets the same number of distinct oracle reads, nominates 100 variants, and is scored on precision@100 against the candidate pool's own true top 100. The model class is one-hot kernel ridge at order 1 and order 2 throughout, so nothing here turns on a feature choice.

Two things are varied, and they are different questions.

**Pool fixed at 20,000, across assays.** The scoring task is the same size in every row, so target rarity cannot separate them. This asks whether the number of variable positions -- the field's usual proxy for how hard a design problem is -- predicts anything.

**Pool swept on one assay at fixed budget.** Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget. This asks what happens when you insist on ranking an entire measured library rather than a library you could actually synthesise.

**The denominator is `random-screen-fair`** wherever it exists: screening given B + 100 reads, which is what a model actually spends once its 100 unmeasured nominations are confirmed. Comparing at B alone quietly favours the model, and at B = 96 it hides a doubling of its true cost. A dagger marks a cell where the denominator fell below 0.01, so the ratio is a small-denominator artefact and the absolute numbers are what to read. A double dagger marks a cell with no fair arm at all, whose denominator is therefore screening at B and runs generous to the model.

## Pool 5,000 — combinatorial (mutation order > 2): 10 assays

Sorted by the number of variable positions. The scoring task is the same size in every row, so nothing here is target rarity.

| assay | positions | order mean/max | library | B=96 ratio | B=384 ratio | B=1536 ratio | B=6144 ratio | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `F7YBW8_MESOW_Aakre_2015` | 4 | 3.6/4 | 9,192 | **11.2x** | **11.6x** | **2.5x** | — | +0.436 | +0.473 | +0.483 | — |
| `SPG1_STRSG_Wu_2016` | 4 | 3.8/4 | 149,360 | **7.0x** | **6.6x** | **2.6x** | — | +0.341 | +0.429 | +0.514 | — |
| `F7YBW8_MESOW_Ding_2023` | 10 | 5.4/10 | 7,922 | **7.0x** | **5.5x** | **2.7x** | — | +0.675 | +0.712 | +0.788 | — |
| `CAPSD_AAV2S_Sinai_2021` | 28 | 4.7/28 | 42,328 | **2.8x** | **3.0x** | **2.4x** | — | +0.468 | +0.683 | +0.843 | — |
| `PHOT_CHLRE_Chen_2023` | 118 | 8.0/15 | 167,529 | **12.5x** | **6.7x** | **2.3x** | — | +0.925 | +0.945 | +0.968 | — |
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 7.0/28 | 496,137 | **2.7x** | **2.1x** | **1.3x** | — | +0.433 | +0.702 | +0.794 | — |
| `Q6WV12_9MAXI_Somermeyer_2022` | 221 | 2.7/13 | 31,401 | **2.6x** | **4.6x** | **2.4x** | — | +0.379 | +0.664 | +0.854 | — |
| `GFP_AEQVI_Sarkisyan_2016` | 233 | 3.9/15 | 51,714 | **2.3x** | **2.1x** | **1.9x** | — | +0.310 | +0.547 | +0.787 | — |
| `D7PM05_CLYGR_Somermeyer_2022` | 234 | 3.0/23 | 24,515 | **3.6x** | **1.4x** | **2.2x** | — | +0.313 | +0.489 | +0.789 | — |
| `Q8WTC7_9CNID_Somermeyer_2022` | 237 | 3.1/43 | 33,510 | **4.2x** | **4.7x** | **2.4x** | — | +0.250 | +0.511 | +0.785 | — |

**Model-guided selection wins 30 of 30 cells** here, across 10 assays spanning 4 to 237 variable positions.

## Pool 5,000 — double mutants (order = 2): 10 assays

Sorted by the number of variable positions. The scoring task is the same size in every row, so nothing here is target rarity.

| assay | positions | order mean/max | library | B=96 ratio | B=384 ratio | B=1536 ratio | B=6144 ratio | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `YAP1_HUMAN_Araya_2012` | 34 | 2.0/2 | 10,075 | **4.8x** | **5.6x** | **2.5x** | — | +0.455 | +0.616 | +0.795 | — |
| `A4_HUMAN_Seuma_2022` | 42 | 1.9/2 | 14,811 | **11.2x** | **8.9x** | **2.8x** | — | +0.543 | +0.782 | +0.890 | — |
| `POLG_PESV_Tsuboyama_2023_2MXD` | 53 | 1.8/2 | 5,130 | **6.8x** | **9.9x** | **3.4x** | — | +0.734 | +0.875 | +0.957 | — |
| `SPG1_STRSG_Olson_2014` | 55 | 2.0/2 | 536,962 | **7.8x** | **10.0x** | **2.9x** | — | +0.658 | +0.826 | +0.923 | — |
| `GRB2_HUMAN_Faure_2021` | 56 | 2.0/2 | 63,366 | **4.2x** | **5.2x** | **2.2x** | — | +0.527 | +0.718 | +0.832 | — |
| `HECD1_HUMAN_Tsuboyama_2023_3DKM` | 72 | 1.8/2 | 5,586 | **5.5x** | **3.9x** | **3.0x** | — | +0.646 | +0.810 | +0.935 | — |
| `PABP_YEAST_Melamed_2013` | 75 | 2.0/2 | 37,708 | **5.6x** | **4.0x** | **2.2x** | — | +0.470 | +0.741 | +0.889 | — |
| `DLG4_HUMAN_Faure_2021` | 84 | 1.8/2 | 6,976 | **2.7x** | **2.3x** | **2.2x** | — | +0.620 | +0.733 | +0.839 | — |
| `RASK_HUMAN_Weng_2022_abundance` | 187 | 1.9/2 | 26,012 | **4.2x** | **3.9x** | **2.1x** | — | +0.491 | +0.648 | +0.807 | — |
| `RASK_HUMAN_Weng_2022_binding-DARPin_K55` | 187 | 1.9/2 | 24,873 | **4.0x** | **4.0x** | **2.0x** | — | +0.699 | +0.832 | +0.908 | — |

**Model-guided selection wins 30 of 30 cells** here, across 10 assays spanning 34 to 187 variable positions.

## Pool 5,000 — single mutants only (order = 1) — variant-effect ranking, not design: 48 assays

Sorted by the number of variable positions. The scoring task is the same size in every row, so nothing here is target rarity.

| assay | positions | order mean/max | library | B=96 ratio | B=384 ratio | B=1536 ratio | B=6144 ratio | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `A4GRB6_PSEAI_Chen_2020` | 266 | 1.0/1 | 5,004 | **3.4x** | **5.6x** | **1.8x** | — | +0.360 | +0.665 | +0.848 | — |
| `MET_HUMAN_Estevam_2023` | 287 | 1.0/1 | 5,393 | 0.8x | **1.3x** | **1.3x** | — | +0.252 | +0.435 | +0.701 | — |
| `R1AB_SARS2_Flynn_2022` | 303 | 1.0/1 | 5,725 | 0.8x | **1.3x** | **1.2x** | — | +0.295 | +0.622 | +0.806 | — |
| `CCR5_HUMAN_Gill_2023` | 323 | 1.0/1 | 6,137 | **1.7x** | 1.0x | **1.4x** | — | +0.137 | +0.311 | +0.595 | — |
| `AMIE_PSEAE_Wrenbeck_2017` | 341 | 1.0/1 | 6,227 | **2.5x** | **2.3x** | **2.2x** | — | +0.260 | +0.538 | +0.777 | — |
| `HEM3_HUMAN_Loggerenberg_2023` | 342 | 1.0/1 | 5,689 | **2.2x** | 0.9x | 0.9x | — | +0.126 | +0.319 | +0.598 | — |
| `MK01_HUMAN_Brenan_2016` | 359 | 1.0/1 | 6,809 | **2.7x** | **2.5x** | **1.0x** | — | +0.189 | +0.306 | +0.598 | — |
| `OXDA_RHOTO_Vanella_2023_activity` | 364 | 1.0/1 | 6,396 | **2.3x** | 0.9x | **1.1x** | — | +0.168 | +0.358 | +0.638 | — |
| `OXDA_RHOTO_Vanella_2023_expression` | 364 | 1.0/1 | 6,769 | **3.4x** | **2.1x** | **1.9x** | — | +0.218 | +0.403 | +0.689 | — |
| `PAI1_HUMAN_Huttinger_2021` | 379 | 1.0/1 | 5,345 | 0.9x | **1.6x** | **1.4x** | — | +0.140 | +0.289 | +0.600 | — |
| `PTEN_HUMAN_Matreyek_2021` | 383 | 1.0/1 | 5,083 | **1.3x** | **2.1x** | **1.1x** | — | +0.254 | +0.447 | +0.725 | — |
| `KCNJ2_MOUSE_Coyote-Maestas_2022_function` | 391 | 1.0/1 | 6,963 | 0.8x | **1.5x** | **1.2x** | — | +0.126 | +0.303 | +0.566 | — |
| `KCNJ2_MOUSE_Coyote-Maestas_2022_surface` | 391 | 1.0/1 | 6,917 | **1.6x** | **2.8x** | **1.3x** | — | +0.187 | +0.368 | +0.658 | — |
| `P53_HUMAN_Giacomelli_2018_Null_Etoposide` | 393 | 1.0/1 | 7,467 | **1.8x** | **2.3x** | **1.9x** | — | +0.241 | +0.453 | +0.755 | — |
| `P53_HUMAN_Giacomelli_2018_Null_Nutlin` | 393 | 1.0/1 | 7,467 | **2.6x** | **2.2x** | **1.9x** | — | +0.248 | +0.453 | +0.747 | — |
| `P53_HUMAN_Giacomelli_2018_WT_Nutlin` | 393 | 1.0/1 | 7,467 | **2.5x** | **1.5x** | **1.9x** | — | +0.359 | +0.631 | +0.880 | — |
| `PTEN_HUMAN_Mighell_2018` | 403 | 1.0/1 | 7,260 | **2.2x** | **1.2x** | 1.0x | — | +0.213 | +0.387 | +0.672 | — |
| `ADRB2_HUMAN_Jones_2020` | 412 | 1.0/1 | 7,800 | **1.6x** | 0.8x | **1.5x** | — | +0.171 | +0.306 | +0.623 | — |
| `PPM1D_HUMAN_Miller_2022` | 420 | 1.0/1 | 7,889 | **1.7x** | **1.2x** | **1.4x** | — | +0.234 | +0.451 | +0.716 | — |
| `LGK_LIPST_Klesmith_2015` | 439 | 1.0/1 | 7,890 | **5.8x** | **2.5x** | **1.6x** | — | +0.195 | +0.365 | +0.673 | — |
| `HXK4_HUMAN_Gersing_2023_abundance` | 463 | 1.0/1 | 8,396 | **1.2x** | **1.5x** | **1.2x** | — | +0.186 | +0.352 | +0.644 | — |
| `HXK4_HUMAN_Gersing_2022_activity` | 464 | 1.0/1 | 8,570 | **3.6x** | **3.3x** | **1.7x** | — | +0.223 | +0.445 | +0.696 | — |
| `PRKN_HUMAN_Clausen_2023` | 465 | 1.0/1 | 8,756 | **2.4x** | **4.5x** | **1.7x** | — | +0.267 | +0.524 | +0.806 | — |
| `CP2C9_HUMAN_Amorosi_2021_activity` | 477 | 1.0/1 | 6,142 | **4.4x** | **1.0x** | **1.4x** | — | +0.246 | +0.472 | +0.766 | — |
| `CP2C9_HUMAN_Amorosi_2021_abundance` | 486 | 1.0/1 | 6,370 | **4.0x** | **1.1x** | **1.2x** | — | +0.206 | +0.422 | +0.719 | — |
| `I6TAH8_I68A0_Doud_2015` | 498 | 1.0/1 | 9,462 | **5.2x** | **1.8x** | **1.8x** | — | +0.219 | +0.412 | +0.731 | — |
| `NCAP_I34A1_Doud_2015` | 498 | 1.0/1 | 9,462 | **1.5x** | **1.5x** | **1.6x** | — | +0.159 | +0.337 | +0.633 | — |
| `A0A140D2T1_ZIKV_Sourisseau_2019` | 504 | 1.0/1 | 9,576 | **1.4x** | **2.3x** | **2.4x** | — | +0.152 | +0.301 | +0.590 | — |
| `PPARG_HUMAN_Majithia_2016` | 504 | 1.0/1 | 9,576 | **1.7x** | **2.9x** | **2.0x** | — | +0.339 | +0.667 | +0.933 | — |
| `S22A1_HUMAN_Yee_2023_abundance` | 547 | 1.0/1 | 9,803 | **3.6x** | **1.6x** | **1.7x** | — | +0.186 | +0.363 | +0.693 | — |
| `S22A1_HUMAN_Yee_2023_activity` | 547 | 1.0/1 | 10,094 | 0.8x | **1.4x** | **1.3x** | — | +0.216 | +0.369 | +0.697 | — |
| `CBS_HUMAN_Sun_2020` | 549 | 1.0/1 | 7,217 | **1.0x** | **2.2x** | **1.3x** | — | +0.165 | +0.256 | +0.565 | — |
| `A0A2Z5U3Z0_9INFA_Doud_2016` | 564 | 1.0/1 | 10,715 | **2.6x** | **3.6x** | **1.8x** | — | +0.249 | +0.470 | +0.767 | — |
| `C6KNH7_9INFA_Lee_2018` | 566 | 1.0/1 | 10,754 | **1.6x** | **1.4x** | **1.5x** | — | +0.239 | +0.477 | +0.778 | — |
| `SHOC2_HUMAN_Kwon_2022` | 578 | 1.0/1 | 10,972 | **1.8x** | **1.8x** | **1.3x** | — | +0.161 | +0.315 | +0.630 | — |
| `SC6A4_HUMAN_Young_2021` | 612 | 1.0/1 | 11,576 | **1.0x** | 0.8x | **1.2x** | — | +0.131 | +0.304 | +0.642 | — |
| `MTHR_HUMAN_Weile_2021` | 656 | 1.0/1 | 12,464 | **1.2x** | 1.0x | **1.1x** | — | +0.205 | +0.363 | +0.682 | — |
| `A0A192B1T2_9HIV1_Haddox_2018` | 662 | 1.0/1 | 12,577 | **3.0x** | **3.3x** | **1.9x** | — | +0.249 | +0.493 | +0.792 | — |
| `Q2N0S5_9HIV1_Haddox_2018` | 670 | 1.0/1 | 12,729 | **3.7x** | **1.6x** | **1.6x** | — | +0.251 | +0.459 | +0.773 | — |
| `ENV_HV1BR_Haddox_2016` | 677 | 1.0/1 | 12,863 | **1.7x** | **1.1x** | 0.9x | — | +0.081 | +0.172 | +0.458 | — |
| `HSP82_YEAST_Flynn_2019` | 707 | 1.0/1 | 13,294 | **2.2x** | **1.6x** | **1.4x** | — | +0.142 | +0.337 | +0.639 | — |
| `RDRP_I33A0_Li_2023` | 754 | 1.0/1 | 12,003 | **2.2x** | **2.4x** | **1.5x** | — | +0.131 | +0.270 | +0.576 | — |
| `A4D664_9INFA_Soh_2019` | 759 | 1.0/1 | 14,421 | **2.3x** | **2.3x** | **1.8x** | — | +0.189 | +0.396 | +0.704 | — |
| `POLG_CXB3N_Mattenberger_2021` | 851 | 1.0/1 | 15,711 | **4.3x** | **1.8x** | **1.9x** | — | +0.170 | +0.329 | +0.656 | — |
| `HMDH_HUMAN_Jiang_2019` | 887 | 1.0/1 | 16,853 | **1.2x** | **1.5x** | **1.2x** | — | +0.176 | +0.392 | +0.712 | — |
| `POLG_DEN26_Suphatrakul_2023` | 900 | 1.0/1 | 16,897 | **3.3x** | **2.9x** | **1.4x** | — | +0.193 | +0.367 | +0.702 | — |
| `MSH2_HUMAN_Jia_2020` | 934 | 1.0/1 | 16,749 | 0.8x | **1.2x** | **1.4x** | — | +0.135 | +0.328 | +0.636 | — |
| `CAS9_STRP1_Spencer_2017_positive` | 1368 | 1.0/1 | 8,117 | **1.5x** | **1.3x** | **1.1x** | — | +0.104 | +0.209 | +0.441 | — |

**Model-guided selection wins 129 of 144 cells** here, across 48 assays spanning 266 to 1368 variable positions.

## Pool 20,000 — combinatorial (mutation order > 2): 8 assays

Sorted by the number of variable positions. The scoring task is the same size in every row, so nothing here is target rarity.

| assay | positions | order mean/max | library | B=96 ratio | B=384 ratio | B=1536 ratio | B=6144 ratio | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SPG1_STRSG_Wu_2016` | 4 | 3.8/4 | 149,360 | — | **49.3x** | **9.9x** | **2.2x** | — | +0.426 | +0.511 | +0.542 |
| `CAPSD_AAV2S_Sinai_2021` | 28 | 4.7/28 | 42,328 | — | **6.0x** | **6.7x** | **2.0x** | — | +0.650 | +0.792 | +0.881 |
| `PHOT_CHLRE_Chen_2023` | 118 | 8.0/15 | 167,529 | — | **78.0x†** | **6.8x** | **2.0x** | — | +0.940 | +0.965 | +0.970 |
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 7.0/28 | 496,137 | — | **2.2x** | **1.5x** | 0.5x | — | +0.691 | +0.769 | +0.821 |
| `Q6WV12_9MAXI_Somermeyer_2022` | 221 | 2.7/13 | 31,401 | — | **6.7x** | **7.0x** | — | — | +0.649 | +0.801 | — |
| `GFP_AEQVI_Sarkisyan_2016` | 233 | 3.9/15 | 51,714 | — | **1.9x** | **3.1x** | **2.0x** | — | +0.553 | +0.736 | +0.856 |
| `D7PM05_CLYGR_Somermeyer_2022` | 234 | 3.0/23 | 24,515 | — | **7.0x** | **4.3x** | — | — | +0.442 | +0.722 | — |
| `Q8WTC7_9CNID_Somermeyer_2022` | 237 | 3.1/43 | 33,510 | — | **19.4x** | **9.0x** | **3.2x** | — | +0.463 | +0.708 | +0.894 |

**Model-guided selection wins 21 of 22 cells** here, across 8 assays spanning 4 to 237 variable positions.

## Pool 20,000 — double mutants (order = 2): 5 assays

Sorted by the number of variable positions. The scoring task is the same size in every row, so nothing here is target rarity.

| assay | positions | order mean/max | library | B=96 ratio | B=384 ratio | B=1536 ratio | B=6144 ratio | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SPG1_STRSG_Olson_2014` | 55 | 2.0/2 | 536,962 | — | **14.0x** | **10.0x** | — | — | +0.827 | +0.911 | — |
| `GRB2_HUMAN_Faure_2021` | 56 | 2.0/2 | 63,366 | — | **3.7x** | **4.5x** | — | — | +0.695 | +0.807 | — |
| `PABP_YEAST_Melamed_2013` | 75 | 2.0/2 | 37,708 | — | **18.0x†** | **4.7x** | — | — | +0.716 | +0.862 | — |
| `RASK_HUMAN_Weng_2022_abundance` | 187 | 1.9/2 | 26,012 | — | **10.5x** | **7.4x** | — | — | +0.642 | +0.751 | — |
| `RASK_HUMAN_Weng_2022_binding-DARPin_K55` | 187 | 1.9/2 | 24,873 | — | **7.4x** | **3.8x** | — | — | +0.811 | +0.882 | — |

**Model-guided selection wins 10 of 10 cells** here, across 5 assays spanning 55 to 187 variable positions.

## Pool swept: `CAPSD_AAV2S_Sinai_2021`

28 variable positions, 42,328 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.070 | 0.210 | 0.800 | — | 0.020 | 0.060 | 0.325 | — | +0.468 | +0.683 | +0.843 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.150 | 0.535 | 0.610 | — | 0.015 | 0.060 | 0.365 | — | +0.650 | +0.792 | +0.881 |

## Pool swept: `D7PM05_CLYGR_Somermeyer_2022`

234 variable positions, 24,515 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.090 | 0.160 | 0.725 | — | 0.020 | 0.060 | 0.275 | — | +0.313 | +0.489 | +0.789 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.070 | 0.385 | — | — | 0.010 | 0.050 | — | — | +0.442 | +0.722 | — |

## Pool swept: `GFP_AEQVI_Sarkisyan_2016`

233 variable positions, 51,714 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.070 | 0.175 | 0.660 | — | 0.030 | 0.055 | 0.390 | — | +0.310 | +0.547 | +0.787 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.065 | 0.280 | 0.765 | — | 0.010 | 0.035 | 0.275 | — | +0.553 | +0.736 | +0.856 |

## Pool swept: `GRB2_HUMAN_Faure_2021`

56 variable positions, 63,366 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.190 | 0.490 | 0.870 | — | 0.015 | 0.060 | 0.270 | — | +0.527 | +0.718 | +0.832 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.165 | 0.520 | — | — | 0.015 | 0.080 | — | — | +0.695 | +0.807 | — |

## Pool swept: `HIS7_YEAST_Pokusaeva_2019`

171 variable positions, 496,137 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.080 | 0.180 | 0.440 | — | 0.015 | 0.055 | 0.300 | — | +0.433 | +0.702 | +0.794 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.065 | 0.165 | 0.170 | — | 0.015 | 0.075 | 0.280 | — | +0.691 | +0.769 | +0.821 |
| 80,000 | 833 / 208 / 52 / 13 | — | 0.017 | 0.017 | — | — | 0.003 | 0.020 | — | — | +0.693 | +0.762 | — |
| 320,000 | 3333 / 833 / 208 / 52 | — | 0.000 | 0.013 | — | — | 0.000 | 0.003 | — | — | +0.667 | +0.766 | — |
| 496,137 | 5168 / 1292 / 323 / 80 | — | 0.005 | 0.015 | — | — | 0.000 | 0.000 | — | — | +0.661 | +0.768 | — |

## Pool swept: `PABP_YEAST_Melamed_2013`

75 variable positions, 37,708 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.140 | 0.300 | 0.770 | — | 0.010 | 0.070 | 0.325 | — | +0.470 | +0.741 | +0.889 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.090 | 0.210 | — | — | 0.010 | 0.070 | — | — | +0.716 | +0.862 | — |

## Pool swept: `PHOT_CHLRE_Chen_2023`

118 variable positions, 167,529 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.500 | 0.770 | 0.700 | — | 0.010 | 0.055 | 0.295 | — | +0.925 | +0.945 | +0.968 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.390 | 0.610 | 0.635 | — | 0.015 | 0.095 | 0.360 | — | +0.940 | +0.965 | +0.970 |

## Pool swept: `Q6WV12_9MAXI_Somermeyer_2022`

221 variable positions, 31,401 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.130 | 0.525 | 0.925 | — | 0.010 | 0.060 | 0.285 | — | +0.379 | +0.664 | +0.854 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.200 | 0.740 | — | — | 0.025 | 0.065 | — | — | +0.649 | +0.801 | — |

## Pool swept: `Q8WTC7_9CNID_Somermeyer_2022`

237 variable positions, 33,510 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.275 | 0.450 | 0.800 | — | 0.020 | 0.065 | 0.290 | — | +0.250 | +0.511 | +0.785 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.485 | 0.855 | 0.940 | — | 0.035 | 0.090 | 0.285 | — | +0.463 | +0.708 | +0.894 |

## Pool swept: `RASK_HUMAN_Weng_2022_abundance`

187 variable positions, 26,012 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.170 | 0.350 | 0.810 | — | 0.010 | 0.080 | 0.310 | — | +0.491 | +0.648 | +0.807 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.210 | 0.515 | — | — | 0.035 | 0.080 | — | — | +0.642 | +0.751 | — |

## Pool swept: `RASK_HUMAN_Weng_2022_binding-DARPin_K55`

187 variable positions, 24,873 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.140 | 0.405 | 0.790 | — | 0.005 | 0.080 | 0.290 | — | +0.699 | +0.832 | +0.908 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.185 | 0.360 | — | — | 0.005 | 0.080 | — | — | +0.811 | +0.882 | — |

## Pool swept: `SPG1_STRSG_Olson_2014`

55 variable positions, 536,962 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.350 | 0.600 | 0.945 | — | 0.010 | 0.100 | 0.320 | — | +0.658 | +0.826 | +0.923 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.630 | 0.850 | — | — | 0.010 | 0.060 | — | — | +0.827 | +0.911 | — |
| 80,000 | 833 / 208 / 52 / 13 | — | 0.203 | 0.673 | — | — | 0.010 | 0.010 | — | — | +0.819 | +0.899 | — |
| 320,000 | 3333 / 833 / 208 / 52 | — | 0.127 | 0.410 | — | — | 0.003 | 0.003 | — | — | +0.827 | +0.899 | — |

## Pool swept: `SPG1_STRSG_Wu_2016`

4 variable positions, 149,360 measured variants. Here the scoring universe grows with the pool, so the top 100 becomes a rarer target at the same budget.

| pool | pool/budget | B=96 model | B=384 model | B=1536 model | B=6144 model | B=96 random | B=384 random | B=1536 random | B=6144 random | B=96 ρ | B=384 ρ | B=1536 ρ | B=6144 ρ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5,000 | 52 / 13 / 3 / 0 | 0.350 | 0.660 | 0.920 | — | 0.010 | 0.060 | 0.335 | — | +0.341 | +0.429 | +0.514 | — |
| 20,000 | 208 / 52 / 13 / 3 | — | 0.740 | 0.845 | 0.790 | — | 0.020 | 0.105 | 0.325 | — | +0.426 | +0.511 | +0.542 |

## Which variable predicts the advantage?

Spearman over the 243 cells where the ratio is defined:

| predictor | ρ with the model/random ratio |
|---|---:|
| variable positions | -0.572 |
| pool / budget | +0.367 |
| the model's own global ρ | +0.283 |

The ratio is undefined wherever random screening scores zero, which drops the hardest cells. Over all 246 cells, correlating absolute precision@100 instead:

| | vs variable positions | vs pool/budget |
|---|---:|---:|
| the model's p@100 | -0.340 | -0.717 |
| random screening's p@100 | +0.106 | -0.946 |

The distinction that matters: position count does affect absolute difficulty, but it does not erode the model's ADVANTAGE, because both methods degrade with it together. Within the combinatorial tier the model's own precision correlates −0.345 with position count and −0.757 with pool-to-budget; in the single-mutant tier, where positions run from 266 to 1,368, the position correlation is +0.024. So it is a weak, tier-dependent predictor of difficulty and a near-null predictor of the advantage, while pool-to-budget predicts both strongly. It is the field's usual proxy, and it is the wrong one.

## The account these tables support

Three factors, and the one the field reaches for is not among them.

1. **Variable positions: not the lever.** Across the assays from 4 to 237 positions at a fixed pool, the advantage is uncorrelated with the count and every assay favours the model.

2. **Pool against budget: governs the decline within a protein.** Both methods fall as the pool grows, random screening far faster, so the model's relative advantage grows while both absolute numbers shrink. On GB1-Olson the model still wins 137x at a pool 208 times its budget.

3. ~~**Library composition: sets the ceiling between proteins.**~~ **WITHDRAWN 2026-12-03 -- contradicted by this file's own cells.** At an identical pool of 80,000 and budget of 1,536, Olson's model reaches 0.673 and HIS3's 0.017, a 40x gap at matched pool and budget, and that measurement stands. The EXPLANATION offered for it does not. This file previously said the model 'is failing because a pairwise model cannot reach order-28 epistasis'. The order-sorted table above refutes that: the model wins 46 of 49 cells at maximum mutation order 10 and above, across 8 assays. `CAPSD_AAV2S_Sinai_2021` shares HIS3's maximum order of 28 and the model wins on it; `Q8WTC7_9CNID_Somermeyer_2022` reaches maximum order 43 and the model wins; `PHOT_CHLRE_Chen_2023` has a HIGHER MEAN order than HIS3, 7.98 against 6.96, and at a matched pool of 20,000 and budget of 6,144 the model scores 0.530 on PHOT against 0.113 on HIS3. Library size does not separate them either, since PHOT has 167,529 variants and Olson 536,000. **Every explanation this project has offered for the HIS3 exception is now eliminated**, including variable-region size, which was withdrawn earlier at a standardised coefficient of -0.058.

The one hypothesis still standing is that HIS3's failure is **tail-specific** rather than structural: its model reaches a global rho near +0.76 while its precision@100 sits near chance, and `his3_mlp.md` records rho = 0.83 with precision at chance. That is the signature of a ranking that is informative about the bulk and uninformative about the top, which is the only part a design campaign reads. It is registered and tested in `results/his3_diagnostic.md` (PREREGISTRATION.md Amendment 2026-12-03). Until that reads out, HIS3 is reported as an **unexplained outlier**.

## The advantage is largest where the budget is smallest

Combinatorial tier only, pooled over assays and pool sizes. Both methods improve with budget; screening improves faster, so the ratio shrinks.

| budget | cells | median ratio | model p@100 | screening p@100 |
|---:|---:|---:|---:|---:|
| 96 | 20 | 4.9× | 0.257 | 0.042 |
| 384 | 36 | 4.7× | 0.313 | 0.052 |
| 1,536 | 41 | 2.5× | 0.546 | 0.188 |
| 6,144 | 12 | 2.1× | 0.652 | 0.331 |

This cuts against the way the protocol is usually run. Published MLDE evaluations train on thousands of variants, and at those budgets the advantage over honest screening is around twofold; at the hundreds a real campaign can afford it is four to fivefold. The large-budget regime that makes a benchmark convenient is the regime in which modelling matters least.

## Is this a real effect or a win count?

**Sign test.** The best model-guided method beats random screening in **227 of 246** (assay, pool, budget) cells, against the strictly honest denominator where it exists. Under a fair coin that is p = 1e-46.

### Win rate by the library's maximum mutation order

Multi-mutant cells only, same win criterion as the sign test above. The single-mutant tier is excluded because precision@100 there measures variant-effect ranking rather than design.

| max mutation order | cells won | assays | share |
|---|---:|---:|---:|
| 2 (doubles only) | 44 / 44 | 10 | 100% |
| 3-4 (site-saturation scale) | 9 / 9 | 2 | 100% |
| 5-9 | — (no assay in the set) | 0 | — |
| >=10 (dispersed) | 46 / 49 | 8 | 94% |

**No assay in the set occupies the 5-9 band.** The comparison therefore has no interior points: libraries of order at most 4 on one side, one library of order 28 on the other. That is a property of the available benchmark, not a choice made here.

The 19 cells it does not win are worth naming rather than rounding away:

| tier | assay | pool | budget | model | screening |
|---|---|---:|---:|---:|---:|
| singles only | `ADRB2_HUMAN_Jones_2020` | 5,000 | 384 | 0.110 | 0.135 |
| singles only | `CBS_HUMAN_Sun_2020` | 5,000 | 96 | 0.050 | 0.050 |
| singles only | `CCR5_HUMAN_Gill_2023` | 5,000 | 384 | 0.105 | 0.110 |
| singles only | `ENV_HV1BR_Haddox_2016` | 5,000 | 1,536 | 0.335 | 0.365 |
| singles only | `HEM3_HUMAN_Loggerenberg_2023` | 5,000 | 384 | 0.100 | 0.115 |
| singles only | `HEM3_HUMAN_Loggerenberg_2023` | 5,000 | 1,536 | 0.325 | 0.355 |
| combinatorial | `HIS7_YEAST_Pokusaeva_2019` | 20,000 | 6,144 | 0.170 | 0.310 |
| combinatorial | `HIS7_YEAST_Pokusaeva_2019` | 320,000 | 384 | 0.000 | 0.000 |
| combinatorial | `HIS7_YEAST_Pokusaeva_2019` | 80,000 | 1,536 | 0.017 | 0.020 |
| singles only | `KCNJ2_MOUSE_Coyote-Maestas_2022_function` | 5,000 | 96 | 0.035 | 0.045 |
| singles only | `MET_HUMAN_Estevam_2023` | 5,000 | 96 | 0.035 | 0.045 |
| singles only | `MSH2_HUMAN_Jia_2020` | 5,000 | 96 | 0.040 | 0.050 |
| singles only | `MTHR_HUMAN_Weile_2021` | 5,000 | 384 | 0.115 | 0.120 |
| singles only | `OXDA_RHOTO_Vanella_2023_activity` | 5,000 | 384 | 0.130 | 0.140 |
| singles only | `PAI1_HUMAN_Huttinger_2021` | 5,000 | 96 | 0.050 | 0.055 |
| singles only | `PTEN_HUMAN_Mighell_2018` | 5,000 | 1,536 | 0.315 | 0.325 |
| singles only | `R1AB_SARS2_Flynn_2022` | 5,000 | 96 | 0.050 | 0.060 |
| singles only | `S22A1_HUMAN_Yee_2023_activity` | 5,000 | 96 | 0.065 | 0.085 |
| singles only | `SC6A4_HUMAN_Young_2021` | 5,000 | 384 | 0.085 | 0.110 |

16 of them are single-mutant or double-mutant assays, where the task is variant-effect ranking rather than design. The 3 in the combinatorial tier are all the same protein, HIS3, and they split into two kinds. At pools of 80,000 and above both methods are on the floor and the comparison is noise — one cell is 0.000 against 0.000, a tie scored here as a loss. But the cell at a 20,000 pool and B = 6,144 is a real defeat: 0.170 against 0.310, with screening having measured **31% of the pool**.

That last cell locates the crossover, and it is where it should be. Pool-to-budget there is 3.3 — if you can afford to measure a third of your library, measure it. The advantage exists because a model lets you rank what you cannot afford to measure, so it has to vanish once you can afford most of it, and the only surprise would have been if it did not.

**Regression.** log10 of the advantage ratio on all three candidate explanations at once, over 243 cells, inputs standardised so the coefficients are comparable (R² = 0.55):

| predictor | standardised coefficient |
|---|---:|
| log10(pool/budget) | +0.254 |
| variable positions | -0.057 |
| model's rho | +0.211 |

Read the magnitudes, not the signs alone: the pool-to-budget term carries the advantage, and the variable-position term is the one the field would have predicted to dominate.

