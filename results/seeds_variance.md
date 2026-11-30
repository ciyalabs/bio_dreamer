# Step 7.2 — seeds, variance and reproducibility

**Generated from `results/phase7_seeds.json` and `results/phase7_repro.json`. Do not edit by hand.**

## What counts as a headline number

A definition chosen before the answer was known, and not by me: **a headline number is a metric with a threshold in `plan.yaml`**. There are 32 of them besides Step 7.2's own. They are exactly the numbers that decided a hypothesis or a gate, they were registered in Phase 0, and no selection among them was possible after the fact.

- **29** carry a seed count that the gate reads
- **2** are deterministic *and verified* by an identical re-run, so a seed count does not apply
- **1** were never measured at all
- **`min_seeds_on_headline` = 3**, against a registered floor of 3

### Two things to read with that number

**The minimum excludes 1 registered threshold that was never measured** — `4.2 error_growth_slope_ratio`. A number that was never produced has no seed count to take a minimum over, so excluding it is the only coherent reading; but it is excluded, not satisfied, and counting it as zero would fail this gate. It is recorded as an unmeasured threshold in its own right, which is a worse deficiency than a thin seed count and is not fixed by this step.

That one is unmeasured for a reason that is on the record rather than by neglect: `results/h2_dynamics.md` reports it **NOT APPLICABLE** because the denominator, World Model B's error-growth slope, is itself <= 0 (-0.00096 +/- 0.00020) -- B's rollout error does not compound, so a ratio against it is undefined -- and the flow arm it would be compared to diverged on all three seeds. The condition is **not met rather than waived**; it cannot be made meaningful by running more seeds.

**For step(s) 2.2, 2.4 the seeds are *split* seeds, not training seeds.** They re-draw H1's 300-point training split and refit; they do not re-initialise a network. That is the variance the H1 headline was most exposed to, and re-seeding it is what withdrew `zeroshot_feature_margin`'s PASS below — but it is a narrower claim than seed-robustness of a trained model, and the census's seed column does not distinguish them.


## The full census

| step | hypothesis | condition | seeds | source |
|---|---|---|---:|---|
| 0.3 | hard-gate | `firewall_tests_passing == 1` | det | deterministic: re-run identical in results/phase7_repro.json |
| 1.1 | H4-precondition | `greedy_optimum_hit_rate <= 0.8 [min]` | 10 | n_seeds recorded on the run |
| 1.1 | H4-precondition | `nonadditive_variance_fraction >= 0.15 [max]` | det | deterministic: re-run identical in results/phase7_repro.json |
| 2.2 | H1 | `frac_assays_beating_null >= 0.7` | 5 | distinct seed values across runs |
| 2.2 | H1 | `margin_over_additive_null > 0.05` | 5 | distinct seed values across runs |
| 2.2 | H1 | `spearman_mean >= 0.55` | 5 | distinct seed values across runs |
| 2.2 | H1 | `spearman_mean_vs_frozen_regression > 0.0` | 5 | distinct seed values across runs |
| 2.4 | H1 | `gp_margin_over_ridge > 0.05` | 5 | distinct seed values across runs |
| 2.4 | H1 | `spearman_mean_gp >= 0.55` | 5 | distinct seed values across runs |
| 2.4 | H1 | `zeroshot_feature_margin > 0.05` | 5 | distinct seed values across runs |
| 2.5 | H1 | `msa_prior_margin_over_esm2 > 0.05` | 5 | n_seeds recorded on the run |
| 2.5 | H1 | `spearman_mean_gp_complete >= 0.55` | 5 | n_seeds recorded on the run |
| 2.5 | H1 | `structure_kernel_margin > 0.05` | 5 | n_seeds recorded on the run |
| 3.2 | no-collapse | `latent_effective_rank_ratio >= 0.5` | 3 | distinct seed values across runs |
| 3.2 | no-collapse | `one_step_vs_identity <= 0.25 [mean]` | 3 | distinct seed values across runs |
| 3.2 | no-collapse | `one_step_vs_identity <= 0.5 [max]` | 3 | distinct seed values across runs |
| 3.2 | no-collapse | `rank_preserved_vs_input >= 0.7 [mean]` | 3 | distinct seed values across runs |
| 3.2 | no-collapse | `rank_preserved_vs_input >= 0.5 [min]` | 3 | distinct seed values across runs |
| 4.1 | H2-precondition | `few_step_fidelity >= 0.95` | 3 | n_seeds recorded on the run |
| 4.2 | H2 | `candidate_diversity_ratio >= 1.1` | 3 | n_seeds recorded on the run |
| 4.2 | H2 | `error_growth_gap_over_seed_sd >= 2.0` | 3 | n_seeds recorded on the run |
| 4.2 | H2 | `error_growth_slope_ratio <= 0.75` | -- | not measured |
| 4.2 | H2 | `n_seeds >= 3 [min]` | 3 | n_seeds recorded on the run |
| 6.2 | H3 | `eta_zero_reported == 1` | 10 | n_seeds recorded on the run |
| 6.2 | H3 | `n_seeds >= 5 [min]` | 10 | n_seeds recorded on the run |
| 6.2 | H3 | `policy_gap_over_seed_sd >= 2.0` | 10 | n_seeds recorded on the run |
| 6.2 | H3 | `spearman_calibration_vs_policy_rank >= 0.5` | 10 | n_seeds recorded on the run |
| 6.3 | H4 | `best_fitness_margin_over_best_baseline > 0.05` | 20 | n_seeds recorded on the run |
| 6.3 | H4-falsification | `correlation_with_additive <= 0.95 [max]` | 20 | n_seeds recorded on the run |
| 6.3 | H4-falsification | `margin_on_negative_controls <= 0.05 [max]` | 20 | n_seeds recorded on the run |
| 6.3 | H4 | `n_seeds >= 5 [min]` | 20 | n_seeds recorded on the run |
| 6.3 | H4 | `optimum_hit_rate_margin_over_best_baseline > 0.1` | 20 | n_seeds recorded on the run |

## H1's headline could not be re-seeded at all

`h1_split` draws 300 training points at random from each assay's order<=2 pool. Only the draw seed 0 made was ever encoded -- 300 of D7PM05's 11,317 -- so every other seed asked for a variant with no embedding and died on a `KeyError`. H1's verdict rested on one split not because one was judged enough but because one was all the cache could serve.

Fixing it took encoding the whole order<=2 pool: **60,424 variants, 21.4M residues**, on a rented A40. Two things about that encode are part of the result:

- **The leakage firewall bans four of H1's eleven assays from the training corpus** (`F7YBW8_MESOW` x2, `HIS7_YEAST`, `SPG1_STRSG`). They were not widened. Their training draw is whatever was already cached and does not move with the seed, so the spread below is a **lower bound** on H1's split-to-split variance.
- `h1_split` now takes an eligibility mask, applied **only as a fallback** after the registered draw. An earlier version applied it up front and silently moved the seed-0 split wherever more variants happened to be cached; `scripts/phase7_repro.py` caught it at max |delta| 0.328 before anything was committed. `tests/unit/test_reward.py` pins both halves.

| metric | registered bar | seed 0 | mean ± sd (n=5) | seeds clearing |
|---|---|---:|---:|---:|
| `spearman_mean_gp` | `>= 0.55` | 0.5247 | 0.5238 ± 0.0075 | **0/5** |
| `gp_margin_over_ridge` | `> 0.05` | 0.1347 | 0.1338 ± 0.0075 | **5/5** |
| `gp_structure_kernel` | -- | 0.5741 | 0.5805 ± 0.0106 | -- |
| `zeroshot_feature_margin` | `> 0.05` | 0.0546 | 0.0463 ± 0.0051 | **1/5** |

### `zeroshot_feature_margin` — a recorded PASS that does not survive re-seeding

The ledger records **PASS** at 0.0546 against `> 0.05`. Over five split seeds the mean is **0.046308 ± 0.005062** and **1 of 5** seeds clear the bar -- the one that does is the registered seed, which sits 1.6 sd above the mean.

Nothing was done wrong. The seed was locked before measurement (`--seed`'s own help reads "split seed; LOCKED to H1's 0"), and the recorded value is what seed 0 gives. The problem is that this quantity's seed noise (0.0051) is the same size as its distance from its threshold (0.0037), so a one-seed reading could not resolve the comparison it was asked to decide. Logged in `PREREGISTRATION.md`'s amendment table; the threshold is unchanged and the PASS is withdrawn as not reproducible.

The other two conditions re-seed cleanly in opposite directions, so this is not a case of re-seeding washing everything out: `gp_margin_over_ridge` passes at every seed and `spearman_mean_gp` fails at every seed.


## Reproducibility

Re-run at `8756104e`, working tree DIRTY.

| target | what | outcome | values compared | max abs | max rel |
|---|---|---|---:|---:|---:|
| `firewall` | Step 0.3's hard gate: the leakage firewall's own test suite | reproduced | -- | -- | -- |
| `epistasis` | Step 1.1's gate metrics over every landscape | identical | 709 | 0 | 0 |
| `h1` | the H1 headline at its registered split seed 0 | identical on every shared value; 33 field(s) added | 146 | 0 | 0 |
| `manifest` | every sha256 recorded in DATA_REGISTER.md, recomputed from disk | 0 mismatch(es), 1 missing | -- | -- | -- |

Wall-clock fields are excluded from the comparison. They are stored inside `epistasis_audit.json` and reported a 182-second "disagreement" on a run whose every number was identical.

### The dirty-tree flag is about provenance, not arithmetic

The tracker has flagged *"306 completed runs from a dirty tree"* since Phase 0. That flag is correct and it still stands: the recorded git sha does not identify the code those runs used. What it does **not** say is that the numbers are wrong, and the re-runs above are the first direct evidence either way. Every shared value reproduced exactly, including a GP fitted by 300 steps of Adam on a GPU. The honest statement is: the arithmetic reproduces; the provenance chain does not, and only committing before running fixes that.

