# Why HIS3 and nowhere else

Registered in `PREREGISTRATION.md` Amendment 2026-12-03 **before this ran**; the script and the predictions are in the same commit and it contains no results. Pool 20,000, budget 6,144, 5 seeds, one-hot order-2 kernel ridge with the ridge coefficient chosen on the training split only.

| assay | role | L | global rho | p@100 | chance | ratio | top-100 SDs above median | median order-2 co-obs |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `HIS7_YEAST_Pokusaeva_2019` | LOSES | 171 | +0.802 | 0.038 | 0.007 | 5.27x | 0.89 | 23 |
| `PHOT_CHLRE_Chen_2023` | wins (higher mean order) | 118 | +0.968 | 0.318 | 0.007 | 44.06x | 2.49 | 1898 |
| `CAPSD_AAV2S_Sinai_2021` | wins (same max order, 28) | 28 | +0.745 | 0.036 | 0.007 | 4.99x | 2.27 | 3 |
| `Q8WTC7_9CNID_Somermeyer_2022` | wins (max order 43) | 237 | +0.845 | 0.628 | 0.007 | 87.02x | 2.68 | 7 |
| `SPG1_STRSG_Olson_2014` | wins (matched-pool control) | 55 | +0.949 | 0.640 | 0.007 | 88.68x | 1.63 | 7 |

## ⚠️ Reconciliation: this harness measures a different quantity from the study

**Read before the verdicts.** The model columns above do **not** reproduce `crossover_real.md`, and the reason is a protocol difference rather than a bug. The study scores nominations against the top 100 of the **whole candidate pool** and lets a method nominate variants it has already measured, so random screening with a budget covering 31% of the pool holds 31% of the top 100 by construction. This harness scores against the top 100 of the **held-out remainder** and forbids nominating measured variants, which is pure out-of-sample tail ranking and a harder task. `CAPSD` is 0.036 here and 0.342 there, so the two are not comparable and nothing about win-or-lose should be read off this table.

**H1's threshold was mis-specified as a result.** It asked for precision at most 1.2x chance, with chance defined as random selection from the held-out set (about 0.007). Against *that* baseline HIS3's model is 5.27x better, so H1 fails. Against the baseline the study actually uses, measuring 31% of the pool, HIS3's model does lose. Both statements are true and the registered threshold conflated them. Recorded as a defect in the registration, not a finding.

**H1's registered failure reading does not apply either.** It said that if H1 failed, the model does not learn HIS3 at all and the question stays open. The data refutes that: HIS3's global Spearman is +0.802, comparable to `CAPSD` at +0.745 and `Q8WTC7` at +0.845. The model learns HIS3 as well as it learns assays it wins on.

**H2 and H3 are unaffected.** Both are computed from the data alone with no model, so the protocol difference cannot touch them. They are the results here.

## The three registered predictions

| # | claim | verdict | measured |
|---|---|---|---|
| **H1** | the failure is tail-specific, not global | **FAIL** | HIS3 rho +0.802 with precision 5.27x chance; 0 of 4 controls show the same combination |
| **H2** | HIS3's top-100 is less separated from the bulk | **PASS** | HIS3 0.89 SDs against controls 2.49, 2.27, 2.68, 1.63 |
| **H3** | pairwise sparsity does not explain it | **PASS** | HIS3 median co-observation 23 against controls 1898, 3, 7, 7 |

