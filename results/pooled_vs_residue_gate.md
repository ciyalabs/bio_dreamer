# Step 3.2's gate on both states

**Generated from `results/phase7_gate.json`. Do not edit by hand.**

Step 3.2 failed once, on the registered per-residue state, at one seed. This reads the same four registered clauses on both states, over the same six planning assays, at the same 20 epochs and 60,000 cap, at three seeds each.

**Why it could not be asked before.** The pooled cache was built for the H1 and literature splits and excluded the low-order *parents* of transitions, so a pooled arm saw 55 of D7PM05's 20,513 transitions. Step 7.2's H1 re-seed encode supplied every missing parent as a side effect, and the pooled caches now admit exactly what the per-residue ones do.

## pooled state

| clause | registered bar | measured (3 seeds) | verdict |
|---|---|---:|---|
| `rank_preserved_vs_input` mean | `>= 0.7` | 0.4788 ± 0.0075 | **FAIL** 0/3 |
| `rank_preserved_vs_input` min | `>= 0.5` | 0.2593 ± 0.0005 | **FAIL** 0/3 |
| `one_step_vs_identity` mean | `<= 0.25` | 0.0787 ± 0.0050 | **PASS** 3/3 |
| `one_step_vs_identity` max | `<= 0.5` | 0.1137 ± 0.0203 | **PASS** 3/3 |

### pooled, per assay (mean over seeds)

| assay | transitions | input eff. rank | latent eff. rank | `rank_preserved` | seed sd |
|---|---:|---:|---:|---:|---:|
| CAPSD_AAV2S_Sinai_2021 | 45,848 | 13.24 | **5.62** | 0.4240 | 0.0180 |
| D7PM05_CLYGR_Somermeyer_2022 | 20,513 | 35.08 | **9.10** | 0.2593 | 0.0005 |
| GFP_AEQVI_Sarkisyan_2016 | 29,074 | 22.94 | **7.44** | 0.3245 | 0.0115 |
| PHOT_CHLRE_Chen_2023 | 60,000 | 6.43 | **7.82** | 1.2166 | 0.0237 |
| Q6WV12_9MAXI_Somermeyer_2022 | 34,111 | 27.13 | **8.96** | 0.3301 | 0.0105 |
| Q8WTC7_9CNID_Somermeyer_2022 | 34,533 | 25.01 | **7.97** | 0.3186 | 0.0071 |

## residue: not yet measured

## What this settles

Step 3.2's gate is not rescued by changing the state: both states fail both rank clauses at three seeds, and the seed variance is far too small for more seeds to change that. Both pass both one-step clauses. The gate's verdict stands as recorded.

