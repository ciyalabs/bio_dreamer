# ProteinDreamer — results summary

_Generated from `plan.yaml` (`f95f9d4f9b01`). Do not edit by hand; regenerate with `bdtrack export`._

- Steps complete: **24/39**
- Runs recorded: **1810** (5 failed, 413 from a dirty tree)
- Gates open: **0** · steps missing pre-registration: **0**

## Phase 0 — Groundwork

### 0.1 — Project bootstrap and code triage · `complete`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `e5ff3848` | module_triage | scope=protein_dreamer/legacy | delete=3, earlier_triage_errors=3, extend=3, frac_surviving=0.4, lines_total=5998, modules_total=19, new_components=3, reuse=9, rewrite=4 | 804b0cf ⚠dirty |
| `47f9d1c1` | env_bootstrap | cuda=13.0, python=3.12 | cuda_available=1, tests_passing=26, vram_gib=3.62 | 4a7f3b3 ⚠dirty |

### 0.2 — Data acquisition and licence register · `complete`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `9f5febaa` | hypercube_index | dataset=HIS3, segment=6_40 | dim_1=4.971e+05, dim_2=1.793e+06, dim_3=3.479e+06, dim_4=3.899e+06, dim_5=2.577e+06, dim_6=9.888e+05, dim_7=2.091e+05, dim_8=2.174e+04, dim_9=817, genotypes=5.801e+04, hypercubes_total=1.346e+07, max_dimension=9, multiplication_factor=232.1, wall_clock_s=2.29e+04 | 47b6b07 ⚠dirty |
| `b2a28cdd` | hypercube_index | dataset=HIS3, segment=80_100 | dim_1=1196, dim_2=2003, dim_3=1209, dim_4=238, genotypes=242, hypercubes_total=4646, max_dimension=4, multiplication_factor=19.2 | b63ad0f ⚠dirty |
| `25655521` | hypercube_index | dataset=HIS3, segment=60_80 | dim_1=1211, dim_2=1954, dim_3=1266, dim_4=241, dim_5=30, dim_6=1, genotypes=264, hypercubes_total=4703, max_dimension=6, multiplication_factor=17.81 | b63ad0f ⚠dirty |
| `659042b4` | hypercube_index | dataset=HIS3, segment=160_180 | dim_1=4185, dim_2=8085, dim_3=7324, dim_4=3241, dim_5=682, dim_6=51, genotypes=799, hypercubes_total=2.357e+04, max_dimension=6, multiplication_factor=29.5 | b63ad0f ⚠dirty |
| `b5d4ab20` | hypercube_index | dataset=HIS3, segment=140_160 | dim_1=4681, dim_2=9191, dim_3=8190, dim_4=3154, dim_5=446, dim_6=18, genotypes=916, hypercubes_total=2.568e+04, max_dimension=6, multiplication_factor=28.03 | b63ad0f ⚠dirty |
| `cbafeb86` | mutation_order_histogram | landscape=TrpB4, source=SSMuLA | additive_r2=0.2568, completeness_vs_20=0.9946, frac_above_wild_type=0.5676, frac_dead=0, n_genotypes=1.591e+05, n_sites=4, nonadditive_variance_fraction=0.7432 | d1884c4 ⚠dirty |
| `83fe4372` | mutation_order_histogram | landscape=TrpB3I, source=SSMuLA | additive_r2=0.5349, completeness_vs_20=0.973, frac_above_wild_type=0.0084, frac_dead=0.0001, n_genotypes=7784, n_sites=3, nonadditive_variance_fraction=0.4651 | d1884c4 ⚠dirty |
| `7da894f7` | mutation_order_histogram | landscape=TrpB3H, source=SSMuLA | additive_r2=0.0277, completeness_vs_20=0.9645, frac_above_wild_type=0.6109, frac_dead=0.0001, n_genotypes=7716, n_sites=3, nonadditive_variance_fraction=0.9723 | d1884c4 ⚠dirty |
| `6f2a61a8` | mutation_order_histogram | landscape=TrpB3G, source=SSMuLA | additive_r2=0.1453, completeness_vs_20=0.9864, frac_above_wild_type=0.7263, frac_dead=0.0003, n_genotypes=7891, n_sites=3, nonadditive_variance_fraction=0.8547 | d1884c4 ⚠dirty |
| `2a30c2d6` | mutation_order_histogram | landscape=TrpB3F, source=SSMuLA | additive_r2=0.1227, completeness_vs_20=0.9671, frac_above_wild_type=0.5961, frac_dead=0.0001, n_genotypes=7737, n_sites=3, nonadditive_variance_fraction=0.8773 | d1884c4 ⚠dirty |
| `e15003b9` | mutation_order_histogram | landscape=TrpB3E, source=SSMuLA | additive_r2=0.053, completeness_vs_20=0.9955, frac_above_wild_type=0.4282, frac_dead=0.0001, n_genotypes=7964, n_sites=3, nonadditive_variance_fraction=0.947 | d1884c4 ⚠dirty |
| `d9dd6157` | mutation_order_histogram | landscape=TrpB3D, source=SSMuLA | additive_r2=0.2507, completeness_vs_20=0.9704, frac_above_wild_type=0.9728, frac_dead=0.0003, n_genotypes=7763, n_sites=3, nonadditive_variance_fraction=0.7493 | d1884c4 ⚠dirty |
| `c8f4d947` | mutation_order_histogram | landscape=TrpB3C, source=SSMuLA | additive_r2=0.1663, completeness_vs_20=0.9992, frac_above_wild_type=0.0135, frac_dead=0.0001, n_genotypes=7994, n_sites=3, nonadditive_variance_fraction=0.8337 | d1884c4 ⚠dirty |
| `f4d7943a` | mutation_order_histogram | landscape=TrpB3B, source=SSMuLA | additive_r2=0.1002, completeness_vs_20=0.9995, frac_above_wild_type=0.1096, frac_dead=0.0001, n_genotypes=7996, n_sites=3, nonadditive_variance_fraction=0.8998 | d1884c4 ⚠dirty |
| `223b3841` | mutation_order_histogram | landscape=TrpB3A, source=SSMuLA | additive_r2=0.2202, completeness_vs_20=0.9964, frac_above_wild_type=0.7769, frac_dead=0.0001, n_genotypes=7971, n_sites=3, nonadditive_variance_fraction=0.7798 | d1884c4 ⚠dirty |
| `42c14d1f` | mutation_order_histogram | landscape=TEV, source=SSMuLA | additive_r2=0.048, completeness_vs_20=0.9946, frac_above_wild_type=0.5053, frac_dead=0.0026, n_genotypes=1.591e+05, n_sites=4, nonadditive_variance_fraction=0.952 | d1884c4 ⚠dirty |
| `615fba2e` | mutation_order_histogram | landscape=T7, source=SSMuLA | additive_r2=0.0406, completeness_vs_20=0.8406, frac_above_wild_type=0.3405, frac_dead=0.17, n_genotypes=6725, n_sites=3, nonadditive_variance_fraction=0.9594 | d1884c4 ⚠dirty |
| `ab974c27` | mutation_order_histogram | landscape=ParD3, source=SSMuLA | additive_r2=0.8517, completeness_vs_20=0.9852, frac_above_wild_type=0.5211, frac_dead=0.0001, n_genotypes=7882, n_sites=3, nonadditive_variance_fraction=0.1483 | d1884c4 ⚠dirty |
| `12f0f12f` | mutation_order_histogram | landscape=ParD2, source=SSMuLA | additive_r2=0.8419, completeness_vs_20=0.9852, frac_above_wild_type=0.0488, frac_dead=0.0003, n_genotypes=7882, n_sites=3, nonadditive_variance_fraction=0.1581 | d1884c4 ⚠dirty |
| `6a788b6e` | mutation_order_histogram | landscape=GB1, source=SSMuLA | additive_r2=0.1944, completeness_vs_20=0.9335, frac_above_wild_type=0.4518, frac_dead=0.9195, n_genotypes=1.494e+05, n_sites=4, nonadditive_variance_fraction=0.8056 | d1884c4 ⚠dirty |
| `8757bcf0` | mutation_order_histogram | landscape=DHFR, source=SSMuLA | additive_r2=0.2771, completeness_vs_20=0, frac_above_wild_type=0.5699, frac_dead=0, n_genotypes=2.613e+05, n_sites=9, nonadditive_variance_fraction=0.7229 | d1884c4 ⚠dirty |
| `d1dfd021` | mutation_order_histogram | source=ProteinGym, version=v1.3 | assays_ge_10k_multimutants=14, assays_with_multimutants=69, frac_multiple=0.7176, multiple_mutants=1.769e+06, n_assays=217, single_mutants=6.963e+05, total_mutants=2.466e+06 | d1884c4 ⚠dirty |

### 0.3 — Leakage firewall **[GATE]** · `complete`
- Verdict: **go** (2026-10-27T02:06:58+00:00) 7 leaks found and excluded (3 unanticipated); 23 firewall tests pass; every poison case blocked; 0 residual sequence-level leaks in the 210-assay training split
- ✅ `firewall_tests_passing == 1` → observed `1`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `84f2ee03` | firewall_poison_test | scope=ProteinGym+FLIP2, threshold=0.7 | clean_cases_passed=2, firewall_tests_passing=1, leaks_found=7, leaks_unanticipated=3, poison_cases_blocked=6, proteingym_excluded=7, proteingym_train_assays=210, residual_sequence_leaks=0 | 4b2db6f ⚠dirty |

### 0.4 — Encoder harness and embedding cache · `complete`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `db237201` | cache_throughput | L=56, backbone=saprot, batch_size=32 | backbone_dim=1280, bytes_per_sequence=1.435e+05, cache_speedup=1449, cold_seq_per_s=2.1, forward_pass_frac_of_time=0.98, gpu_power_limit_w=50, sustained_tflops=0.27, warm_seq_per_s=3036 | d4a37c1 ⚠dirty |
| `04ef48db` | per_residue_rank_test | backbone=saprot, guard=Cache.put + encode | backbone_dim=1280, per_residue_enforced=1, tests_passing=22, tests_total=22 | eb28191 ⚠dirty |
| `0f8e4ca3` | tooling_verified | host=local | tools_required=3, tools_working=3 | 69d9b9d ⚠dirty |

### 0.5 — Evaluation harness and the additive null **[GATE]** · `complete`
- Verdict: **go** (2026-10-27T03:22:09+00:00) eval harness and additive null built before any model; 34 metric tests against analytic cases; measuring baselines on real landscapes showed greedy-with-restarts solves 4/5, which reframed H4 around oracle budget and made TEV primary

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `92aac288` | metric_validation | scope=synthetic cases with analytic answers | additive_null_r2_on_additive_landscape=1, disguised_additive_model_caught=1, greedy_trapped_by_constructed_valley=1, tests_passing=34, tests_total=34 | 90ba0e8 ⚠dirty |
| `f6872bcd` | additive_null_impl | landscape=ParD3 | additive_r2_full=0.8517, additive_spearman_higher_order=0.8902, greedy_hit_restarts_1=0, greedy_hit_restarts_100=1, greedy_hit_restarts_20=1, greedy_hit_restarts_5=1 | 90ba0e8 ⚠dirty |
| `82e4de28` | additive_null_impl | landscape=ParD2 | additive_r2_full=0.8419, additive_spearman_higher_order=0.8439, greedy_hit_restarts_1=1, greedy_hit_restarts_100=1, greedy_hit_restarts_20=1, greedy_hit_restarts_5=1 | 90ba0e8 ⚠dirty |
| `b8d21899` | additive_null_impl | landscape=GB1 | additive_r2_full=0.1944, additive_spearman_higher_order=0.476, greedy_hit_restarts_1=0, greedy_hit_restarts_100=1, greedy_hit_restarts_20=1, greedy_hit_restarts_5=1 | 90ba0e8 ⚠dirty |
| `d18f3324` | additive_null_impl | landscape=TEV | additive_r2_full=0.048, additive_spearman_higher_order=-0.005, greedy_hit_restarts_1=0, greedy_hit_restarts_100=0.4, greedy_hit_restarts_20=0, greedy_hit_restarts_5=0 | 90ba0e8 ⚠dirty |
| `6a2443a0` | additive_null_impl | landscape=TrpB4 | additive_r2_full=0.2568, additive_spearman_higher_order=0.0696, greedy_hit_restarts_1=0, greedy_hit_restarts_100=1, greedy_hit_restarts_20=1, greedy_hit_restarts_5=1 | 90ba0e8 ⚠dirty |

### 0.6 — Pre-register thresholds for H1-H4 **[GATE]** · `complete`
- Verdict: **go** (2026-10-27T03:32:13+00:00) H1-H4 registered with measurement-grounded thresholds; 4.2 and 6.2 had none before; greedy/baseline/budget ambiguities fixed in advance; 19 drift tests tie the document to plan.yaml

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `8811276a` | preregistration | scope=H1-H4 | amendments_after_phase1=0, hypotheses_registered=4, integrity_tests=19, pre_phase1_revisions_logged=6, steps_missing_thresholds=0, steps_with_thresholds=9 | 719b349 ⚠dirty |

## Phase 1 — Kill-shot diagnostics

### 1.1 — D3: Epistasis headroom audit **[GATE]** · `complete`
- Verdict: **go** (2026-11-26T17:09:20+00:00) Both thresholds pass (max 0.972, min 0.00) but the gate metric is rank-correlated with exploitable epistasis at rho=-0.49; reporting standard is now the out-of-fold order-1-to-2 increment. 6 of 16 landscapes dropped as noise; TEV depth-filtered; DHFR reclassified as a protein-level negative control. Depth result: greedy 0.906 -> 0.242 and path accessibility 0.609 -> 0.095 over HIS3 hypercube dimensions 3-9. H4's B=100 budget conflicts with its registered greedy (order 1e3 calls) - blocking on 6.3.
- ✅ `nonadditive_variance_fraction >= 0.15 [max]` → observed `0.9723`
- ✅ `greedy_optimum_hit_rate <= 0.8 [min]` → observed `0`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `3a81bce1` | negative_control | landscape=ParD3, measurement=rse_count, seed=0 | rse_fraction=0, rse_pairs=0, rse_pairs_examined=1069 | 83042ee ⚠dirty |
| `4dbd956b` | negative_control | landscape=ParD3, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=1, additive_null_hit_rate_b100=1, global_optimum_fitness=1.018, stack_topk_gain_fraction=1, stack_topk_hit_rate=1, stack_topk_oracle_calls=57, wild_type_fitness=1 | 83042ee ⚠dirty |
| `c3f870e3` | negative_control | landscape=ParD3, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=1, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=1, greedy_optimum_hit_rate=1, greedy_oracle_calls=526.5, greedy_oracle_calls_restarts_1=95, greedy_oracle_calls_restarts_100=4624, greedy_oracle_calls_restarts_20=1662, greedy_oracle_calls_restarts_5=526.5, n_seeds=10, n_singles_available=57, path_accessibility=1 | 83042ee ⚠dirty |
| `f312b5e7` | negative_control | landscape=ParD3, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.8492, cv_r2_best=0.9369, cv_r2_order_1=0.8492, cv_r2_order_2=0.9369, cv_r2_order_3=0.9367, max_order_fitted=3, pairwise_increment=0.08769, structured_nonadditive_fraction=0.08769 | 83042ee ⚠dirty |
| `56536feb` | negative_control | landscape=ParD3, measurement=additive_fit, seed=0 | additive_r2_full=0.8517, additive_spearman_higher_order=0.5998, alphabet_size=20, frac_above_wild_type=0.0007612, frac_dead=0.0001269, frac_order_ge2=0.9926, n_alive=7881, n_genotypes=7882, n_sites=3, nonadditive_variance_fraction=0.1483, nonadditive_variance_fraction_alive=0.1484 | 83042ee ⚠dirty |
| `19c25503` | negative_control | landscape=ParD2, measurement=rse_count, seed=0 | rse_fraction=0, rse_pairs=0, rse_pairs_examined=1076 | 83042ee ⚠dirty |
| `9106e4c9` | negative_control | landscape=ParD2, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=1, additive_null_hit_rate_b100=1, global_optimum_fitness=1.027, stack_topk_gain_fraction=1, stack_topk_hit_rate=1, stack_topk_oracle_calls=57, wild_type_fitness=1 | 83042ee ⚠dirty |
| `cdf398b5` | negative_control | landscape=ParD2, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=1, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=1, greedy_optimum_hit_rate=1, greedy_oracle_calls=529.5, greedy_oracle_calls_restarts_1=96, greedy_oracle_calls_restarts_100=4606, greedy_oracle_calls_restarts_20=1642, greedy_oracle_calls_restarts_5=529.5, n_seeds=10, n_singles_available=57, path_accessibility=1 | 83042ee ⚠dirty |
| `b1228e62` | negative_control | landscape=ParD2, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.8391, cv_r2_best=0.9493, cv_r2_order_1=0.8391, cv_r2_order_2=0.9493, cv_r2_order_3=0.9493, max_order_fitted=3, pairwise_increment=0.1102, structured_nonadditive_fraction=0.1102 | 83042ee ⚠dirty |
| `d49d1968` | negative_control | landscape=ParD2, measurement=additive_fit, seed=0 | additive_r2_full=0.8419, additive_spearman_higher_order=0.8589, alphabet_size=20, frac_above_wild_type=0.001396, frac_dead=0.0002537, frac_order_ge2=0.9926, n_alive=7880, n_genotypes=7882, n_sites=3, nonadditive_variance_fraction=0.1581, nonadditive_variance_fraction_alive=0.1581 | 83042ee ⚠dirty |
| `50fcbc40` | rse_count | landscape=TrpB3I, measurement=rse_count, seed=0 | rse_fraction=0.004621, rse_pairs=5, rse_pairs_examined=1082 | 83042ee ⚠dirty |
| `875e61b4` | stack_topk_headroom | landscape=TrpB3I, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=1, additive_null_hit_rate_b100=1, global_optimum_fitness=0.9997, stack_topk_gain_fraction=0.9179, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=0.5834 | 83042ee ⚠dirty |
| `e3871934` | greedy_reachability | landscape=TrpB3I, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=1, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=1, greedy_optimum_hit_rate=1, greedy_oracle_calls=635.7, greedy_oracle_calls_restarts_1=133, greedy_oracle_calls_restarts_100=5212, greedy_oracle_calls_restarts_20=1948, greedy_oracle_calls_restarts_5=635.7, n_seeds=10, n_singles_available=57, path_accessibility=1 | 83042ee ⚠dirty |
| `2679e988` | pairwise_fit | landscape=TrpB3I, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.5265, cv_r2_best=0.7825, cv_r2_order_1=0.5265, cv_r2_order_2=0.782, cv_r2_order_3=0.7825, max_order_fitted=3, pairwise_increment=0.2555, structured_nonadditive_fraction=0.256 | 83042ee ⚠dirty |
| `56d59dbd` | additive_fit | landscape=TrpB3I, measurement=additive_fit, seed=0 | additive_r2_full=0.5349, additive_spearman_higher_order=0.6441, alphabet_size=20, frac_above_wild_type=0.00835, frac_dead=0.0001285, frac_order_ge2=0.9925, n_alive=7783, n_genotypes=7784, n_sites=3, nonadditive_variance_fraction=0.4651, nonadditive_variance_fraction_alive=0.4651 | 83042ee ⚠dirty |
| `b4ae7b7d` | rse_count | landscape=TrpB3H, measurement=rse_count, seed=0 | rse_fraction=0.1333, rse_pairs=144, rse_pairs_examined=1080 | 83042ee ⚠dirty |
| `f57718ee` | stack_topk_headroom | landscape=TrpB3H, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.08505, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.08504, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.01939 | 83042ee ⚠dirty |
| `ed95d80a` | greedy_reachability | landscape=TrpB3H, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=1, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=1, greedy_optimum_hit_rate=1, greedy_oracle_calls=563.9, greedy_oracle_calls_restarts_1=170, greedy_oracle_calls_restarts_100=5586, greedy_oracle_calls_restarts_20=1967, greedy_oracle_calls_restarts_5=563.9, n_seeds=10, n_singles_available=57, path_accessibility=0.1667 | 83042ee ⚠dirty |
| `53121cd8` | pairwise_fit | landscape=TrpB3H, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.0161, cv_r2_best=0.06178, cv_r2_order_1=0.0161, cv_r2_order_2=0.05915, cv_r2_order_3=0.06178, max_order_fitted=3, pairwise_increment=0.04306, structured_nonadditive_fraction=0.04568 | 83042ee ⚠dirty |
| `6fb8df2f` | additive_fit | landscape=TrpB3H, measurement=additive_fit, seed=0 | additive_r2_full=0.02766, additive_spearman_higher_order=0.00215, alphabet_size=20, frac_above_wild_type=0.6109, frac_dead=0.0001296, frac_order_ge2=0.9925, n_alive=7715, n_genotypes=7716, n_sites=3, nonadditive_variance_fraction=0.9723, nonadditive_variance_fraction_alive=0.9725 | 83042ee ⚠dirty |
| `a50a87b2` | rse_count | landscape=TrpB3G, measurement=rse_count, seed=0 | rse_fraction=0.01016, rse_pairs=11, rse_pairs_examined=1083 | 83042ee ⚠dirty |
| `521ad187` | stack_topk_headroom | landscape=TrpB3G, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.5955, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.0658, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.01432 | 83042ee ⚠dirty |
| `94b47781` | greedy_reachability | landscape=TrpB3G, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=0.8, greedy_optimum_hit_rate=0.8, greedy_oracle_calls=652.6, greedy_oracle_calls_restarts_1=133, greedy_oracle_calls_restarts_100=5530, greedy_oracle_calls_restarts_20=2060, greedy_oracle_calls_restarts_5=652.6, n_seeds=10, n_singles_available=57, path_accessibility=0.6667 | 83042ee ⚠dirty |
| `44f881a9` | pairwise_fit | landscape=TrpB3G, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.1302, cv_r2_best=0.2468, cv_r2_order_1=0.1302, cv_r2_order_2=0.2468, cv_r2_order_3=0.2413, max_order_fitted=3, pairwise_increment=0.1166, structured_nonadditive_fraction=0.1166 | 83042ee ⚠dirty |
| `af35a033` | additive_fit | landscape=TrpB3G, measurement=additive_fit, seed=0 | additive_r2_full=0.1453, additive_spearman_higher_order=0.118, alphabet_size=20, frac_above_wild_type=0.7263, frac_dead=0.0002535, frac_order_ge2=0.9926, n_alive=7889, n_genotypes=7891, n_sites=3, nonadditive_variance_fraction=0.8547, nonadditive_variance_fraction_alive=0.8539 | 83042ee ⚠dirty |
| `5d6cea6a` | rse_count | landscape=TrpB3F, measurement=rse_count, seed=0 | rse_fraction=0.05725, rse_pairs=62, rse_pairs_examined=1083 | 83042ee ⚠dirty |
| `998f97e0` | stack_topk_headroom | landscape=TrpB3F, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=1, additive_null_hit_rate_b100=1, global_optimum_fitness=1, stack_topk_gain_fraction=1, stack_topk_hit_rate=1, stack_topk_oracle_calls=57, wild_type_fitness=-0.03024 | 83042ee ⚠dirty |
| `8153c9ab` | greedy_reachability | landscape=TrpB3F, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=1, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=1, greedy_optimum_hit_rate=1, greedy_oracle_calls=552.2, greedy_oracle_calls_restarts_1=133, greedy_oracle_calls_restarts_100=5415, greedy_oracle_calls_restarts_20=1942, greedy_oracle_calls_restarts_5=552.2, n_seeds=10, n_singles_available=57, path_accessibility=1 | 83042ee ⚠dirty |
| `5e9ebc89` | pairwise_fit | landscape=TrpB3F, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.1089, cv_r2_best=0.1303, cv_r2_order_1=0.1089, cv_r2_order_2=0.1278, cv_r2_order_3=0.1303, max_order_fitted=3, pairwise_increment=0.01894, structured_nonadditive_fraction=0.02144 | 83042ee ⚠dirty |
| `b03b76e5` | additive_fit | landscape=TrpB3F, measurement=additive_fit, seed=0 | additive_r2_full=0.1227, additive_spearman_higher_order=0.1794, alphabet_size=20, frac_above_wild_type=0.5961, frac_dead=0.0001292, frac_order_ge2=0.9925, n_alive=7736, n_genotypes=7737, n_sites=3, nonadditive_variance_fraction=0.8773, nonadditive_variance_fraction_alive=0.8767 | 83042ee ⚠dirty |
| `8a67b2b5` | rse_count | landscape=TrpB3E, measurement=rse_count, seed=0 | rse_fraction=0.1043, rse_pairs=113, rse_pairs_examined=1083 | 83042ee ⚠dirty |
| `62e6da6a` | stack_topk_headroom | landscape=TrpB3E, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.04134, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.07702, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=0.003716 | 83042ee ⚠dirty |
| `518d7c08` | greedy_reachability | landscape=TrpB3E, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=0.9, greedy_hit_rate_restarts_5=0.4, greedy_optimum_hit_rate=0.4, greedy_oracle_calls=605, greedy_oracle_calls_restarts_1=96, greedy_oracle_calls_restarts_100=5812, greedy_oracle_calls_restarts_20=2098, greedy_oracle_calls_restarts_5=605, n_seeds=10, n_singles_available=57, path_accessibility=0.3333 | 83042ee ⚠dirty |
| `074596d6` | pairwise_fit | landscape=TrpB3E, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.04111, cv_r2_best=0.2374, cv_r2_order_1=0.04111, cv_r2_order_2=0.2374, cv_r2_order_3=0.2358, max_order_fitted=3, pairwise_increment=0.1963, structured_nonadditive_fraction=0.1963 | 83042ee ⚠dirty |
| `e17132dd` | additive_fit | landscape=TrpB3E, measurement=additive_fit, seed=0 | additive_r2_full=0.05298, additive_spearman_higher_order=0.02817, alphabet_size=20, frac_above_wild_type=0.4282, frac_dead=0.0001256, frac_order_ge2=0.9927, n_alive=7963, n_genotypes=7964, n_sites=3, nonadditive_variance_fraction=0.947, nonadditive_variance_fraction_alive=0.9461 | 83042ee ⚠dirty |
| `1690527a` | rse_count | landscape=TrpB3D, measurement=rse_count, seed=0 | rse_fraction=0, rse_pairs=0, rse_pairs_examined=1077 | 83042ee ⚠dirty |
| `134ea76a` | stack_topk_headroom | landscape=TrpB3D, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.7486, additive_null_hit_rate_b100=0, global_optimum_fitness=0.9982, stack_topk_gain_fraction=0.219, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.07272 | 83042ee ⚠dirty |
| `985e048d` | greedy_reachability | landscape=TrpB3D, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=0.7, greedy_optimum_hit_rate=0.7, greedy_oracle_calls=693, greedy_oracle_calls_restarts_1=169, greedy_oracle_calls_restarts_100=5382, greedy_oracle_calls_restarts_20=1962, greedy_oracle_calls_restarts_5=693, n_seeds=10, n_singles_available=57, path_accessibility=1 | 83042ee ⚠dirty |
| `a40e290d` | pairwise_fit | landscape=TrpB3D, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.2345, cv_r2_best=0.4723, cv_r2_order_1=0.2345, cv_r2_order_2=0.4559, cv_r2_order_3=0.4723, max_order_fitted=3, pairwise_increment=0.2214, structured_nonadditive_fraction=0.2378 | 83042ee ⚠dirty |
| `d9478ae6` | additive_fit | landscape=TrpB3D, measurement=additive_fit, seed=0 | additive_r2_full=0.2507, additive_spearman_higher_order=0.2388, alphabet_size=20, frac_above_wild_type=0.9728, frac_dead=0.0002576, frac_order_ge2=0.9925, n_alive=7761, n_genotypes=7763, n_sites=3, nonadditive_variance_fraction=0.7493, nonadditive_variance_fraction_alive=0.7483 | 83042ee ⚠dirty |
| `11830cb4` | rse_count | landscape=TrpB3C, measurement=rse_count, seed=0 | rse_fraction=0.02124, rse_pairs=23, rse_pairs_examined=1083 | 83042ee ⚠dirty |
| `5adca610` | stack_topk_headroom | landscape=TrpB3C, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=1, additive_null_hit_rate_b100=1, global_optimum_fitness=1, stack_topk_gain_fraction=0.101, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=0.1293 | 83042ee ⚠dirty |
| `4c334bfd` | greedy_reachability | landscape=TrpB3C, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=0.8, greedy_hit_rate_restarts_5=0.2, greedy_optimum_hit_rate=0.2, greedy_oracle_calls=632.1, greedy_oracle_calls_restarts_1=96, greedy_oracle_calls_restarts_100=5720, greedy_oracle_calls_restarts_20=2114, greedy_oracle_calls_restarts_5=632.1, n_seeds=10, n_singles_available=57, path_accessibility=0 | 83042ee ⚠dirty |
| `56ed684f` | pairwise_fit | landscape=TrpB3C, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.1495, cv_r2_best=0.1518, cv_r2_order_1=0.1495, cv_r2_order_2=0.1518, cv_r2_order_3=0.1517, max_order_fitted=3, pairwise_increment=0.002278, structured_nonadditive_fraction=0.002278 | 83042ee ⚠dirty |
| `54ab70c3` | additive_fit | landscape=TrpB3C, measurement=additive_fit, seed=0 | additive_r2_full=0.1663, additive_spearman_higher_order=0.1906, alphabet_size=20, frac_above_wild_type=0.01351, frac_dead=0.0001251, frac_order_ge2=0.9927, n_alive=7993, n_genotypes=7994, n_sites=3, nonadditive_variance_fraction=0.8337, nonadditive_variance_fraction_alive=0.8314 | 83042ee ⚠dirty |
| `512ae12a` | rse_count | landscape=TrpB3B, measurement=rse_count, seed=0 | rse_fraction=0.07202, rse_pairs=78, rse_pairs_examined=1083 | 83042ee ⚠dirty |
| `6046d78d` | stack_topk_headroom | landscape=TrpB3B, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.09238, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.09238, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.01726 | 83042ee ⚠dirty |
| `ee9d683d` | greedy_reachability | landscape=TrpB3B, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=0.6, greedy_hit_rate_restarts_5=0.4, greedy_optimum_hit_rate=0.4, greedy_oracle_calls=628.7, greedy_oracle_calls_restarts_1=96, greedy_oracle_calls_restarts_100=5838, greedy_oracle_calls_restarts_20=2143, greedy_oracle_calls_restarts_5=628.7, n_seeds=10, n_singles_available=57, path_accessibility=0 | 83042ee ⚠dirty |
| `b807343f` | pairwise_fit | landscape=TrpB3B, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.08644, cv_r2_best=0.09154, cv_r2_order_1=0.08644, cv_r2_order_2=0.09154, cv_r2_order_3=0.09145, max_order_fitted=3, pairwise_increment=0.005099, structured_nonadditive_fraction=0.005099 | 83042ee ⚠dirty |
| `57e9c584` | additive_fit | landscape=TrpB3B, measurement=additive_fit, seed=0 | additive_r2_full=0.1002, additive_spearman_higher_order=0.09689, alphabet_size=20, frac_above_wild_type=0.1096, frac_dead=0.0001251, frac_order_ge2=0.9927, n_alive=7995, n_genotypes=7996, n_sites=3, nonadditive_variance_fraction=0.8998, nonadditive_variance_fraction_alive=0.897 | 83042ee ⚠dirty |
| `c2f3dfce` | rse_count | landscape=TrpB3A, measurement=rse_count, seed=0 | rse_fraction=0.1634, rse_pairs=177, rse_pairs_examined=1083 | 83042ee ⚠dirty |
| `eadb55ee` | stack_topk_headroom | landscape=TrpB3A, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.1516, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.04657, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.06989 | 83042ee ⚠dirty |
| `a8a410d8` | greedy_reachability | landscape=TrpB3A, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=0.4, greedy_optimum_hit_rate=0.4, greedy_oracle_calls=740.3, greedy_oracle_calls_restarts_1=207, greedy_oracle_calls_restarts_100=5781, greedy_oracle_calls_restarts_20=2212, greedy_oracle_calls_restarts_5=740.3, n_seeds=10, n_singles_available=57, path_accessibility=0.1667 | 83042ee ⚠dirty |
| `4b946268` | pairwise_fit | landscape=TrpB3A, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.2055, cv_r2_best=0.2227, cv_r2_order_1=0.2055, cv_r2_order_2=0.2113, cv_r2_order_3=0.2227, max_order_fitted=3, pairwise_increment=0.005873, structured_nonadditive_fraction=0.0172 | 83042ee ⚠dirty |
| `b3249133` | additive_fit | landscape=TrpB3A, measurement=additive_fit, seed=0 | additive_r2_full=0.2202, additive_spearman_higher_order=0.1265, alphabet_size=20, frac_above_wild_type=0.7769, frac_dead=0.0001255, frac_order_ge2=0.9927, n_alive=7970, n_genotypes=7971, n_sites=3, nonadditive_variance_fraction=0.7798, nonadditive_variance_fraction_alive=0.7734 | 83042ee ⚠dirty |
| `0811c247` | rse_count | landscape=DHFR, measurement=rse_count, seed=0 | rse_fraction=0.1543, rse_pairs=50, rse_pairs_examined=324 | 83042ee ⚠dirty |
| `92a6aef7` | stack_topk_headroom | landscape=DHFR, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=28, additive_null_gain_fraction_b100=0.1573, additive_null_hit_rate_b100=0, global_optimum_fitness=1.396, stack_topk_gain_fraction=0.08648, stack_topk_hit_rate=0, stack_topk_oracle_calls=27, wild_type_fitness=-0.7256 | 83042ee ⚠dirty |
| `2965baae` | greedy_reachability | landscape=DHFR, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=0.7, greedy_hit_rate_restarts_20=0.2, greedy_hit_rate_restarts_5=0, greedy_optimum_hit_rate=0, greedy_oracle_calls=624.6, greedy_oracle_calls_restarts_1=213, greedy_oracle_calls_restarts_100=9163, greedy_oracle_calls_restarts_20=2179, greedy_oracle_calls_restarts_5=624.6, n_seeds=10, n_singles_available=27, path_accessibility=0.03472 | 83042ee ⚠dirty |
| `c334e327` | pairwise_fit | landscape=DHFR, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.2769, cv_r2_best=0.8248, cv_r2_order_1=0.2769, cv_r2_order_2=0.729, cv_r2_order_3=0.8248, max_order_fitted=3, pairwise_increment=0.4521, structured_nonadditive_fraction=0.5478 | 83042ee ⚠dirty |
| `ee35ee72` | additive_fit | landscape=DHFR, measurement=additive_fit, seed=0 | additive_r2_full=0.2771, additive_spearman_higher_order=0.02716, alphabet_size=4, frac_above_wild_type=0.5699, frac_dead=3.827e-06, frac_order_ge2=0.9999, n_alive=2.613e+05, n_genotypes=2.613e+05, n_sites=9, nonadditive_variance_fraction=0.7229, nonadditive_variance_fraction_alive=0.7229 | 83042ee ⚠dirty |
| `f4e126da` | rse_count | landscape=T7, measurement=rse_count, seed=0 | rse_fraction=0.09438, rse_pairs=99, rse_pairs_examined=1049 | 83042ee ⚠dirty |
| `6b604a6e` | stack_topk_headroom | landscape=T7, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.6632, additive_null_hit_rate_b100=0, global_optimum_fitness=0.8512, stack_topk_gain_fraction=0.4916, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.4528 | 83042ee ⚠dirty |
| `272f631f` | greedy_reachability | landscape=T7, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=0.7, greedy_hit_rate_restarts_20=0.3, greedy_hit_rate_restarts_5=0, greedy_optimum_hit_rate=0, greedy_oracle_calls=471.4, greedy_oracle_calls_restarts_1=95, greedy_oracle_calls_restarts_100=4882, greedy_oracle_calls_restarts_20=1688, greedy_oracle_calls_restarts_5=471.4, n_seeds=10, n_singles_available=57, path_accessibility=0 | 83042ee ⚠dirty |
| `f3a902d6` | pairwise_fit | landscape=T7, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.02343, cv_r2_best=0.02688, cv_r2_order_1=0.02343, cv_r2_order_2=0.02688, cv_r2_order_3=0.02685, hiconf_cv_r2_additive=0.039, hiconf_cv_r2_pairwise=0.04835, hiconf_pairwise_increment=0.009349, hiconf_read_threshold=11, max_order_fitted=3, n_hiconf=3499, pairwise_increment=0.003447, structured_nonadditive_fraction=0.003447 | 83042ee ⚠dirty |
| `ad705018` | additive_fit | landscape=T7, measurement=additive_fit, seed=0 | additive_r2_full=0.04061, additive_spearman_higher_order=-0.03741, alphabet_size=20, frac_above_wild_type=0.3405, frac_dead=0.17, frac_order_ge2=0.9914, n_alive=5582, n_genotypes=6725, n_sites=3, noise_fraction=0.2656, noise_fraction_median=0.09471, nonadditive_variance_fraction=0.9594, nonadditive_variance_fraction_alive=0.9513, reliability_ceiling=0.7344 | 83042ee ⚠dirty |
| `d315fd7c` | rse_count | landscape=GB1, measurement=rse_count, seed=0 | rse_fraction=0.006695, rse_pairs=14, rse_pairs_examined=2091 | 83042ee ⚠dirty |
| `17721228` | stack_topk_headroom | landscape=GB1, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=77, additive_null_gain_fraction_b100=0.8025, additive_null_hit_rate_b100=0, global_optimum_fitness=8.762, stack_topk_gain_fraction=0.3924, stack_topk_hit_rate=0, stack_topk_oracle_calls=76, wild_type_fitness=1 | 83042ee ⚠dirty |
| `d2012cc8` | greedy_reachability | landscape=GB1, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=0.7, greedy_optimum_hit_rate=0.7, greedy_oracle_calls=1266, greedy_oracle_calls_restarts_1=243, greedy_oracle_calls_restarts_100=1.651e+04, greedy_oracle_calls_restarts_20=4284, greedy_oracle_calls_restarts_5=1266, n_seeds=10, n_singles_available=76, path_accessibility=0.2083 | 83042ee ⚠dirty |
| `5bcc2703` | pairwise_fit | landscape=GB1, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.1933, cv_r2_best=0.8851, cv_r2_order_1=0.1933, cv_r2_order_2=0.6103, cv_r2_order_3=0.8851, hiconf_cv_r2_additive=0.2259, hiconf_cv_r2_pairwise=0.6465, hiconf_pairwise_increment=0.4206, hiconf_read_threshold=249, max_order_fitted=3, n_hiconf=7.478e+04, pairwise_increment=0.417, structured_nonadditive_fraction=0.6918 | 83042ee ⚠dirty |
| `683f320b` | additive_fit | landscape=GB1, measurement=additive_fit, seed=0 | additive_r2_full=0.1944, additive_spearman_higher_order=0.2451, alphabet_size=20, frac_above_wild_type=0.02439, frac_dead=0.9195, frac_order_ge2=0.9995, n_alive=1.202e+04, n_genotypes=1.494e+05, n_sites=4, nonadditive_variance_fraction=0.8056, nonadditive_variance_fraction_alive=0.6341 | 83042ee ⚠dirty |
| `891f9c50` | rse_count | landscape=TEV, measurement=rse_count, seed=0 | rse_fraction=0.008772, rse_pairs=19, rse_pairs_examined=2166 | 83042ee ⚠dirty |
| `0ea0ecb0` | stack_topk_headroom | landscape=TEV, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=77, additive_null_gain_fraction_b100=0.03645, additive_null_hit_rate_b100=0, global_optimum_fitness=1.404, stack_topk_gain_fraction=0.1242, stack_topk_hit_rate=0, stack_topk_oracle_calls=76, wild_type_fitness=0.4144 | 83042ee ⚠dirty |
| `a6c84257` | greedy_reachability | landscape=TEV, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=0.6, greedy_hit_rate_restarts_20=0, greedy_hit_rate_restarts_5=0, greedy_optimum_hit_rate=0, greedy_oracle_calls=895, greedy_oracle_calls_restarts_1=134, greedy_oracle_calls_restarts_100=1.75e+04, greedy_oracle_calls_restarts_20=3955, greedy_oracle_calls_restarts_5=895, n_seeds=10, n_singles_available=76, path_accessibility=0 | 83042ee ⚠dirty |
| `a9b8077a` | pairwise_fit | landscape=TEV, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.04698, cv_r2_best=0.07747, cv_r2_order_1=0.04698, cv_r2_order_2=0.07669, cv_r2_order_3=0.07747, hiconf_cv_r2_additive=0.2349, hiconf_cv_r2_pairwise=0.492, hiconf_pairwise_increment=0.2571, hiconf_read_threshold=209, max_order_fitted=3, n_hiconf=7.963e+04, pairwise_increment=0.02971, structured_nonadditive_fraction=0.03049 | 83042ee ⚠dirty |
| `201cbb33` | additive_fit | landscape=TEV, measurement=additive_fit, seed=0 | additive_r2_full=0.04796, additive_spearman_higher_order=0.134, alphabet_size=20, frac_above_wild_type=0.004173, frac_dead=0.00257, frac_order_ge2=0.9995, n_alive=1.587e+05, n_genotypes=1.591e+05, n_sites=4, noise_fraction=0.3316, noise_fraction_median=0.03467, nonadditive_variance_fraction=0.952, nonadditive_variance_fraction_alive=0.9546, reliability_ceiling=0.6684 | 83042ee ⚠dirty |
| `a97c021c` | rse_count | landscape=TrpB4, measurement=rse_count, seed=0 | rse_fraction=0.01385, rse_pairs=30, rse_pairs_examined=2166 | 83042ee |
| `bb778fdb` | stack_topk_headroom | landscape=TrpB4, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=77, additive_null_gain_fraction_b100=0.5825, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.397, stack_topk_hit_rate=0, stack_topk_oracle_calls=76, wild_type_fitness=0.4081 | 83042ee |
| `d3f94a75` | greedy_reachability | landscape=TrpB4, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=0.4, greedy_optimum_hit_rate=0.4, greedy_oracle_calls=1096, greedy_oracle_calls_restarts_1=190, greedy_oracle_calls_restarts_100=1.718e+04, greedy_oracle_calls_restarts_20=4251, greedy_oracle_calls_restarts_5=1096, n_seeds=10, n_singles_available=76, path_accessibility=0 | 83042ee |
| `c9b284a2` | pairwise_fit | landscape=TrpB4, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.2562, cv_r2_best=0.7594, cv_r2_order_1=0.2562, cv_r2_order_2=0.6002, cv_r2_order_3=0.7594, max_order_fitted=3, pairwise_increment=0.344, structured_nonadditive_fraction=0.5032 | 83042ee |
| `0f92f963` | additive_fit | landscape=TrpB4, measurement=additive_fit, seed=0 | additive_r2_full=0.2568, additive_spearman_higher_order=0.1958, alphabet_size=20, frac_above_wild_type=0.006862, frac_dead=2.514e-05, frac_order_ge2=0.9995, n_alive=1.591e+05, n_genotypes=1.591e+05, n_sites=4, nonadditive_variance_fraction=0.7432, nonadditive_variance_fraction_alive=0.7432 | 83042ee |
| `7728910f` | greedy_reachability | dataset=HIS3, dimension=6, measurement=hypercube_paths, seed=0, segment=140_160 | dimension=6, frac_hypercubes_greedy_always_solves=0.3889, frac_hypercubes_greedy_never_solves=0, frac_hypercubes_no_monotone_path=0.3889, frac_hypercubes_with_reciprocal_sign=0.8889, frac_wild_type_corner_is_best=0.05556, mean_greedy_hit_rate=0.6778, mean_greedy_oracle_calls=41.47, mean_nonadditive_variance_fraction=0.8358, mean_order_1_fraction=0.1642, mean_order_2_fraction=0.2916, mean_order_3plus_fraction=0.5443, mean_path_accessibility=0.3824, mean_reciprocal_sign_pairs=2.167, mean_stack_topk_gain_fraction=0.5822, n_hypercubes=18, n_seeds=10, population=18, sampling_fraction=1 | 5f27ea5 ⚠dirty |
| `53222d9c` | greedy_reachability | dataset=HIS3, dimension=5, measurement=hypercube_paths, seed=0, segment=140_160 | dimension=5, frac_hypercubes_greedy_always_solves=0.48, frac_hypercubes_greedy_never_solves=0, frac_hypercubes_no_monotone_path=0.345, frac_hypercubes_with_reciprocal_sign=0.5, frac_wild_type_corner_is_best=0.035, mean_greedy_hit_rate=0.8295, mean_greedy_oracle_calls=26.35, mean_nonadditive_variance_fraction=0.8226, mean_order_1_fraction=0.1774, mean_order_2_fraction=0.3332, mean_order_3plus_fraction=0.4895, mean_path_accessibility=0.4387, mean_reciprocal_sign_pairs=0.945, mean_stack_topk_gain_fraction=0.6284, n_hypercubes=200, n_seeds=10, population=446, sampling_fraction=0.4484 | 5f27ea5 ⚠dirty |
| `4246aba0` | greedy_reachability | dataset=HIS3, dimension=4, measurement=hypercube_paths, seed=0, segment=140_160 | dimension=4, frac_hypercubes_greedy_always_solves=0.695, frac_hypercubes_greedy_never_solves=0, frac_hypercubes_no_monotone_path=0.255, frac_hypercubes_with_reciprocal_sign=0.325, frac_wild_type_corner_is_best=0.055, mean_greedy_hit_rate=0.926, mean_greedy_oracle_calls=14.91, mean_nonadditive_variance_fraction=0.7312, mean_order_1_fraction=0.2688, mean_order_2_fraction=0.3886, mean_order_3plus_fraction=0.3426, mean_path_accessibility=0.5503, mean_reciprocal_sign_pairs=0.475, mean_stack_topk_gain_fraction=0.6915, n_hypercubes=200, n_seeds=10, population=3154, sampling_fraction=0.06341 | 5f27ea5 ⚠dirty |
| `2d9e2551` | greedy_reachability | dataset=HIS3, dimension=3, measurement=hypercube_paths, seed=0, segment=140_160 | dimension=3, frac_hypercubes_greedy_always_solves=0.93, frac_hypercubes_greedy_never_solves=0, frac_hypercubes_no_monotone_path=0.2, frac_hypercubes_with_reciprocal_sign=0.235, frac_wild_type_corner_is_best=0.09, mean_greedy_hit_rate=0.9905, mean_greedy_oracle_calls=7.895, mean_nonadditive_variance_fraction=0.5821, mean_order_1_fraction=0.4179, mean_order_2_fraction=0.4276, mean_order_3plus_fraction=0.1544, mean_path_accessibility=0.6621, mean_reciprocal_sign_pairs=0.28, mean_stack_topk_gain_fraction=0.6033, n_hypercubes=200, n_seeds=10, population=8190, sampling_fraction=0.02442 | 5f27ea5 ⚠dirty |
| `def51b06` | greedy_reachability | dataset=HIS3, dimension=9, measurement=hypercube_paths, seed=0, segment=6_40 | dimension=9, frac_hypercubes_greedy_always_solves=0.06, frac_hypercubes_greedy_never_solves=0.12, frac_hypercubes_no_monotone_path=0.62, frac_hypercubes_with_reciprocal_sign=0.63, frac_wild_type_corner_is_best=0, mean_greedy_hit_rate=0.242, mean_greedy_oracle_calls=97.31, mean_nonadditive_variance_fraction=0.7225, mean_order_1_fraction=0.2775, mean_order_2_fraction=0.2391, mean_order_3plus_fraction=0.4833, mean_path_accessibility=0.09542, mean_reciprocal_sign_pairs=2.33, mean_stack_topk_gain_fraction=0.4329, n_hypercubes=100, n_seeds=10, population=817, sampling_fraction=0.1224 | 5f27ea5 ⚠dirty |
| `2a4ef534` | greedy_reachability | dataset=HIS3, dimension=8, measurement=hypercube_paths, seed=0, segment=6_40 | dimension=8, frac_hypercubes_greedy_always_solves=0.09, frac_hypercubes_greedy_never_solves=0.07, frac_hypercubes_no_monotone_path=0.64, frac_hypercubes_with_reciprocal_sign=0.72, frac_wild_type_corner_is_best=0, mean_greedy_hit_rate=0.325, mean_greedy_oracle_calls=77.56, mean_nonadditive_variance_fraction=0.731, mean_order_1_fraction=0.269, mean_order_2_fraction=0.2294, mean_order_3plus_fraction=0.5016, mean_path_accessibility=0.1562, mean_reciprocal_sign_pairs=2.1, mean_stack_topk_gain_fraction=0.384, n_hypercubes=100, n_seeds=10, population=2.174e+04, sampling_fraction=0.0046 | 5f27ea5 ⚠dirty |
| `95b81e99` | greedy_reachability | dataset=HIS3, dimension=7, measurement=hypercube_paths, seed=0, segment=6_40 | dimension=7, frac_hypercubes_greedy_always_solves=0.205, frac_hypercubes_greedy_never_solves=0.005, frac_hypercubes_no_monotone_path=0.455, frac_hypercubes_with_reciprocal_sign=0.54, frac_wild_type_corner_is_best=0.01, mean_greedy_hit_rate=0.5495, mean_greedy_oracle_calls=59.87, mean_nonadditive_variance_fraction=0.7146, mean_order_1_fraction=0.2854, mean_order_2_fraction=0.2317, mean_order_3plus_fraction=0.4829, mean_path_accessibility=0.2827, mean_reciprocal_sign_pairs=1.37, mean_stack_topk_gain_fraction=0.5567, n_hypercubes=200, n_seeds=10, population=2.091e+05, sampling_fraction=0.0009563 | 5f27ea5 ⚠dirty |
| `2965dc54` | greedy_reachability | dataset=HIS3, dimension=6, measurement=hypercube_paths, seed=0, segment=6_40 | dimension=6, frac_hypercubes_greedy_always_solves=0.345, frac_hypercubes_greedy_never_solves=0.005, frac_hypercubes_no_monotone_path=0.425, frac_hypercubes_with_reciprocal_sign=0.445, frac_wild_type_corner_is_best=0.02, mean_greedy_hit_rate=0.7225, mean_greedy_oracle_calls=41.4, mean_nonadditive_variance_fraction=0.6903, mean_order_1_fraction=0.3097, mean_order_2_fraction=0.243, mean_order_3plus_fraction=0.4473, mean_path_accessibility=0.329, mean_reciprocal_sign_pairs=0.945, mean_stack_topk_gain_fraction=0.5928, n_hypercubes=200, n_seeds=10, population=9.888e+05, sampling_fraction=0.0002023 | 5f27ea5 ⚠dirty |
| `5559a37b` | greedy_reachability | dataset=HIS3, dimension=5, measurement=hypercube_paths, seed=0, segment=6_40 | dimension=5, frac_hypercubes_greedy_always_solves=0.545, frac_hypercubes_greedy_never_solves=0, frac_hypercubes_no_monotone_path=0.315, frac_hypercubes_with_reciprocal_sign=0.315, frac_wild_type_corner_is_best=0.075, mean_greedy_hit_rate=0.8455, mean_greedy_oracle_calls=26.03, mean_nonadditive_variance_fraction=0.6072, mean_order_1_fraction=0.3928, mean_order_2_fraction=0.267, mean_order_3plus_fraction=0.3403, mean_path_accessibility=0.4605, mean_reciprocal_sign_pairs=0.52, mean_stack_topk_gain_fraction=0.2017, n_hypercubes=200, n_seeds=10, population=2.577e+06, sampling_fraction=7.761e-05 | 5f27ea5 ⚠dirty |
| `9774a8ff` | greedy_reachability | dataset=HIS3, dimension=4, measurement=hypercube_paths, seed=0, segment=6_40 | dimension=4, frac_hypercubes_greedy_always_solves=0.76, frac_hypercubes_greedy_never_solves=0, frac_hypercubes_no_monotone_path=0.26, frac_hypercubes_with_reciprocal_sign=0.235, frac_wild_type_corner_is_best=0.135, mean_greedy_hit_rate=0.9185, mean_greedy_oracle_calls=14.83, mean_nonadditive_variance_fraction=0.5235, mean_order_1_fraction=0.4765, mean_order_2_fraction=0.3099, mean_order_3plus_fraction=0.2136, mean_path_accessibility=0.5348, mean_reciprocal_sign_pairs=0.285, mean_stack_topk_gain_fraction=0.6766, n_hypercubes=200, n_seeds=10, population=3.899e+06, sampling_fraction=5.13e-05 | 5f27ea5 ⚠dirty |
| `4dfb156e` | greedy_reachability | dataset=HIS3, dimension=3, measurement=hypercube_paths, seed=0, segment=6_40 | dimension=3, frac_hypercubes_greedy_always_solves=0.8, frac_hypercubes_greedy_never_solves=0, frac_hypercubes_no_monotone_path=0.255, frac_hypercubes_with_reciprocal_sign=0.14, frac_wild_type_corner_is_best=0.225, mean_greedy_hit_rate=0.9055, mean_greedy_oracle_calls=7.874, mean_nonadditive_variance_fraction=0.3983, mean_order_1_fraction=0.6017, mean_order_2_fraction=0.3038, mean_order_3plus_fraction=0.09443, mean_path_accessibility=0.6089, mean_reciprocal_sign_pairs=0.16, mean_stack_topk_gain_fraction=0.8356, n_hypercubes=200, n_seeds=10, population=3.479e+06, sampling_fraction=5.749e-05 | 5f27ea5 ⚠dirty |
| `c28b3502` | negative_control | landscape=ParD3, measurement=rse_count, seed=0 | rse_fraction=0.004617, rse_pairs=5, rse_pairs_examined=1083 | 5f27ea5 ⚠dirty |
| `5ac653cf` | negative_control | landscape=ParD3, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.9846, additive_null_hit_rate_b100=0, global_optimum_fitness=1.018, stack_topk_gain_fraction=0.9766, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=0.2681 | 5f27ea5 ⚠dirty |
| `d620881b` | negative_control | landscape=ParD3, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=1, greedy_optimum_hit_rate=1, greedy_oracle_calls=627.1, greedy_oracle_calls_restarts_1=168, greedy_oracle_calls_restarts_100=4649, greedy_oracle_calls_restarts_20=1734, greedy_oracle_calls_restarts_5=627.1, n_seeds=10, n_singles_available=57, path_accessibility=0.5 | 5f27ea5 ⚠dirty |
| `23cfad3f` | negative_control | landscape=ParD3, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.8492, cv_r2_best=0.9369, cv_r2_order_1=0.8492, cv_r2_order_2=0.9369, cv_r2_order_3=0.9367, max_order_fitted=3, pairwise_increment=0.08769, structured_nonadditive_fraction=0.08769 | 5f27ea5 ⚠dirty |
| `cc4c4734` | negative_control | landscape=ParD3, measurement=additive_fit, seed=0 | additive_r2_full=0.8517, additive_spearman_higher_order=0.8902, alphabet_size=20, frac_above_wild_type=0.5211, frac_dead=0.0001269, frac_order_ge2=0.9926, n_alive=7881, n_genotypes=7882, n_sites=3, nonadditive_variance_fraction=0.1483, nonadditive_variance_fraction_alive=0.1484 | 5f27ea5 ⚠dirty |
| `ad2dea73` | negative_control | landscape=ParD2, measurement=rse_count, seed=0 | rse_fraction=0, rse_pairs=0, rse_pairs_examined=1083 | 5f27ea5 ⚠dirty |
| `78946732` | negative_control | landscape=ParD2, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=1, additive_null_hit_rate_b100=1, global_optimum_fitness=1.027, stack_topk_gain_fraction=1, stack_topk_hit_rate=1, stack_topk_oracle_calls=57, wild_type_fitness=0.8722 | 5f27ea5 ⚠dirty |
| `1b9b6ce5` | negative_control | landscape=ParD2, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=1, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=1, greedy_optimum_hit_rate=1, greedy_oracle_calls=559.6, greedy_oracle_calls_restarts_1=133, greedy_oracle_calls_restarts_100=4615, greedy_oracle_calls_restarts_20=1658, greedy_oracle_calls_restarts_5=559.6, n_seeds=10, n_singles_available=57, path_accessibility=1 | 5f27ea5 ⚠dirty |
| `4c155383` | negative_control | landscape=ParD2, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.8391, cv_r2_best=0.9493, cv_r2_order_1=0.8391, cv_r2_order_2=0.9493, cv_r2_order_3=0.9493, max_order_fitted=3, pairwise_increment=0.1102, structured_nonadditive_fraction=0.1102 | 5f27ea5 ⚠dirty |
| `e3ee777e` | negative_control | landscape=ParD2, measurement=additive_fit, seed=0 | additive_r2_full=0.8419, additive_spearman_higher_order=0.8439, alphabet_size=20, frac_above_wild_type=0.04885, frac_dead=0.0002537, frac_order_ge2=0.9926, n_alive=7880, n_genotypes=7882, n_sites=3, nonadditive_variance_fraction=0.1581, nonadditive_variance_fraction_alive=0.1581 | 5f27ea5 ⚠dirty |
| `350a1f10` | rse_count | landscape=TrpB3I, measurement=rse_count, seed=0 | rse_fraction=0.004621, rse_pairs=5, rse_pairs_examined=1082 | 5f27ea5 ⚠dirty |
| `adce66fe` | stack_topk_headroom | landscape=TrpB3I, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=1, additive_null_hit_rate_b100=1, global_optimum_fitness=0.9997, stack_topk_gain_fraction=0.9179, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=0.5834 | 5f27ea5 ⚠dirty |
| `7fdc50a6` | greedy_reachability | landscape=TrpB3I, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=1, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=1, greedy_optimum_hit_rate=1, greedy_oracle_calls=635.7, greedy_oracle_calls_restarts_1=133, greedy_oracle_calls_restarts_100=5212, greedy_oracle_calls_restarts_20=1948, greedy_oracle_calls_restarts_5=635.7, n_seeds=10, n_singles_available=57, path_accessibility=1 | 5f27ea5 ⚠dirty |
| `2f291c95` | pairwise_fit | landscape=TrpB3I, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.5265, cv_r2_best=0.7825, cv_r2_order_1=0.5265, cv_r2_order_2=0.782, cv_r2_order_3=0.7825, max_order_fitted=3, pairwise_increment=0.2555, structured_nonadditive_fraction=0.256 | 5f27ea5 ⚠dirty |
| `80b50d7c` | additive_fit | landscape=TrpB3I, measurement=additive_fit, seed=0 | additive_r2_full=0.5349, additive_spearman_higher_order=0.6441, alphabet_size=20, frac_above_wild_type=0.00835, frac_dead=0.0001285, frac_order_ge2=0.9925, n_alive=7783, n_genotypes=7784, n_sites=3, nonadditive_variance_fraction=0.4651, nonadditive_variance_fraction_alive=0.4651 | 5f27ea5 ⚠dirty |
| `4f375c9e` | rse_count | landscape=TrpB3H, measurement=rse_count, seed=0 | rse_fraction=0.1333, rse_pairs=144, rse_pairs_examined=1080 | 5f27ea5 ⚠dirty |
| `918bdda2` | stack_topk_headroom | landscape=TrpB3H, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.08505, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.08504, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.01939 | 5f27ea5 ⚠dirty |
| `d0742d93` | greedy_reachability | landscape=TrpB3H, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=1, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=1, greedy_optimum_hit_rate=1, greedy_oracle_calls=563.9, greedy_oracle_calls_restarts_1=170, greedy_oracle_calls_restarts_100=5586, greedy_oracle_calls_restarts_20=1967, greedy_oracle_calls_restarts_5=563.9, n_seeds=10, n_singles_available=57, path_accessibility=0.1667 | 5f27ea5 ⚠dirty |
| `21db3aa9` | pairwise_fit | landscape=TrpB3H, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.0161, cv_r2_best=0.06178, cv_r2_order_1=0.0161, cv_r2_order_2=0.05915, cv_r2_order_3=0.06178, max_order_fitted=3, pairwise_increment=0.04306, structured_nonadditive_fraction=0.04568 | 5f27ea5 ⚠dirty |
| `565fbb3f` | additive_fit | landscape=TrpB3H, measurement=additive_fit, seed=0 | additive_r2_full=0.02766, additive_spearman_higher_order=0.00215, alphabet_size=20, frac_above_wild_type=0.6109, frac_dead=0.0001296, frac_order_ge2=0.9925, n_alive=7715, n_genotypes=7716, n_sites=3, nonadditive_variance_fraction=0.9723, nonadditive_variance_fraction_alive=0.9725 | 5f27ea5 ⚠dirty |
| `9bc9a544` | rse_count | landscape=TrpB3G, measurement=rse_count, seed=0 | rse_fraction=0.01016, rse_pairs=11, rse_pairs_examined=1083 | 5f27ea5 ⚠dirty |
| `04f79fd4` | stack_topk_headroom | landscape=TrpB3G, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.5955, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.0658, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.01432 | 5f27ea5 ⚠dirty |
| `ce1fc5bf` | greedy_reachability | landscape=TrpB3G, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=0.8, greedy_optimum_hit_rate=0.8, greedy_oracle_calls=652.6, greedy_oracle_calls_restarts_1=133, greedy_oracle_calls_restarts_100=5530, greedy_oracle_calls_restarts_20=2060, greedy_oracle_calls_restarts_5=652.6, n_seeds=10, n_singles_available=57, path_accessibility=0.6667 | 5f27ea5 ⚠dirty |
| `ea252089` | pairwise_fit | landscape=TrpB3G, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.1302, cv_r2_best=0.2468, cv_r2_order_1=0.1302, cv_r2_order_2=0.2468, cv_r2_order_3=0.2413, max_order_fitted=3, pairwise_increment=0.1166, structured_nonadditive_fraction=0.1166 | 5f27ea5 ⚠dirty |
| `cb323c58` | additive_fit | landscape=TrpB3G, measurement=additive_fit, seed=0 | additive_r2_full=0.1453, additive_spearman_higher_order=0.118, alphabet_size=20, frac_above_wild_type=0.7263, frac_dead=0.0002535, frac_order_ge2=0.9926, n_alive=7889, n_genotypes=7891, n_sites=3, nonadditive_variance_fraction=0.8547, nonadditive_variance_fraction_alive=0.8539 | 5f27ea5 ⚠dirty |
| `998f6fa2` | rse_count | landscape=TrpB3F, measurement=rse_count, seed=0 | rse_fraction=0.05725, rse_pairs=62, rse_pairs_examined=1083 | 5f27ea5 ⚠dirty |
| `793d587e` | stack_topk_headroom | landscape=TrpB3F, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=1, additive_null_hit_rate_b100=1, global_optimum_fitness=1, stack_topk_gain_fraction=1, stack_topk_hit_rate=1, stack_topk_oracle_calls=57, wild_type_fitness=-0.03024 | 5f27ea5 ⚠dirty |
| `69ef5f0f` | greedy_reachability | landscape=TrpB3F, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=1, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=1, greedy_optimum_hit_rate=1, greedy_oracle_calls=552.2, greedy_oracle_calls_restarts_1=133, greedy_oracle_calls_restarts_100=5415, greedy_oracle_calls_restarts_20=1942, greedy_oracle_calls_restarts_5=552.2, n_seeds=10, n_singles_available=57, path_accessibility=1 | 5f27ea5 ⚠dirty |
| `f7c39d8d` | pairwise_fit | landscape=TrpB3F, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.1089, cv_r2_best=0.1303, cv_r2_order_1=0.1089, cv_r2_order_2=0.1278, cv_r2_order_3=0.1303, max_order_fitted=3, pairwise_increment=0.01894, structured_nonadditive_fraction=0.02144 | 5f27ea5 ⚠dirty |
| `57075576` | additive_fit | landscape=TrpB3F, measurement=additive_fit, seed=0 | additive_r2_full=0.1227, additive_spearman_higher_order=0.1794, alphabet_size=20, frac_above_wild_type=0.5961, frac_dead=0.0001292, frac_order_ge2=0.9925, n_alive=7736, n_genotypes=7737, n_sites=3, nonadditive_variance_fraction=0.8773, nonadditive_variance_fraction_alive=0.8767 | 5f27ea5 ⚠dirty |
| `a184e50e` | rse_count | landscape=TrpB3E, measurement=rse_count, seed=0 | rse_fraction=0.1043, rse_pairs=113, rse_pairs_examined=1083 | 5f27ea5 ⚠dirty |
| `78646c84` | stack_topk_headroom | landscape=TrpB3E, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.04134, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.07702, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=0.003716 | 5f27ea5 ⚠dirty |
| `305abec5` | greedy_reachability | landscape=TrpB3E, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=0.9, greedy_hit_rate_restarts_5=0.4, greedy_optimum_hit_rate=0.4, greedy_oracle_calls=605, greedy_oracle_calls_restarts_1=96, greedy_oracle_calls_restarts_100=5812, greedy_oracle_calls_restarts_20=2098, greedy_oracle_calls_restarts_5=605, n_seeds=10, n_singles_available=57, path_accessibility=0.3333 | 5f27ea5 ⚠dirty |
| `ccf0b32f` | pairwise_fit | landscape=TrpB3E, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.04111, cv_r2_best=0.2374, cv_r2_order_1=0.04111, cv_r2_order_2=0.2374, cv_r2_order_3=0.2358, max_order_fitted=3, pairwise_increment=0.1963, structured_nonadditive_fraction=0.1963 | 5f27ea5 ⚠dirty |
| `4984a182` | additive_fit | landscape=TrpB3E, measurement=additive_fit, seed=0 | additive_r2_full=0.05298, additive_spearman_higher_order=0.02817, alphabet_size=20, frac_above_wild_type=0.4282, frac_dead=0.0001256, frac_order_ge2=0.9927, n_alive=7963, n_genotypes=7964, n_sites=3, nonadditive_variance_fraction=0.947, nonadditive_variance_fraction_alive=0.9461 | 5f27ea5 ⚠dirty |
| `914e0315` | rse_count | landscape=TrpB3D, measurement=rse_count, seed=0 | rse_fraction=0, rse_pairs=0, rse_pairs_examined=1077 | 5f27ea5 ⚠dirty |
| `2ea8b299` | stack_topk_headroom | landscape=TrpB3D, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.7486, additive_null_hit_rate_b100=0, global_optimum_fitness=0.9982, stack_topk_gain_fraction=0.219, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.07272 | 5f27ea5 ⚠dirty |
| `2f4e2971` | greedy_reachability | landscape=TrpB3D, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=0.7, greedy_optimum_hit_rate=0.7, greedy_oracle_calls=693, greedy_oracle_calls_restarts_1=169, greedy_oracle_calls_restarts_100=5382, greedy_oracle_calls_restarts_20=1962, greedy_oracle_calls_restarts_5=693, n_seeds=10, n_singles_available=57, path_accessibility=1 | 5f27ea5 ⚠dirty |
| `1f73ddd1` | pairwise_fit | landscape=TrpB3D, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.2345, cv_r2_best=0.4723, cv_r2_order_1=0.2345, cv_r2_order_2=0.4559, cv_r2_order_3=0.4723, max_order_fitted=3, pairwise_increment=0.2214, structured_nonadditive_fraction=0.2378 | 5f27ea5 ⚠dirty |
| `4a633a31` | additive_fit | landscape=TrpB3D, measurement=additive_fit, seed=0 | additive_r2_full=0.2507, additive_spearman_higher_order=0.2388, alphabet_size=20, frac_above_wild_type=0.9728, frac_dead=0.0002576, frac_order_ge2=0.9925, n_alive=7761, n_genotypes=7763, n_sites=3, nonadditive_variance_fraction=0.7493, nonadditive_variance_fraction_alive=0.7483 | 5f27ea5 ⚠dirty |
| `b4ea04e6` | rse_count | landscape=TrpB3C, measurement=rse_count, seed=0 | rse_fraction=0.02124, rse_pairs=23, rse_pairs_examined=1083 | 5f27ea5 ⚠dirty |
| `b60e3ef4` | stack_topk_headroom | landscape=TrpB3C, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=1, additive_null_hit_rate_b100=1, global_optimum_fitness=1, stack_topk_gain_fraction=0.101, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=0.1293 | 5f27ea5 ⚠dirty |
| `775f60c0` | greedy_reachability | landscape=TrpB3C, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=0.8, greedy_hit_rate_restarts_5=0.2, greedy_optimum_hit_rate=0.2, greedy_oracle_calls=632.1, greedy_oracle_calls_restarts_1=96, greedy_oracle_calls_restarts_100=5720, greedy_oracle_calls_restarts_20=2114, greedy_oracle_calls_restarts_5=632.1, n_seeds=10, n_singles_available=57, path_accessibility=0 | 5f27ea5 ⚠dirty |
| `8e599329` | pairwise_fit | landscape=TrpB3C, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.1495, cv_r2_best=0.1518, cv_r2_order_1=0.1495, cv_r2_order_2=0.1518, cv_r2_order_3=0.1517, max_order_fitted=3, pairwise_increment=0.002278, structured_nonadditive_fraction=0.002278 | 5f27ea5 ⚠dirty |
| `f31547a5` | additive_fit | landscape=TrpB3C, measurement=additive_fit, seed=0 | additive_r2_full=0.1663, additive_spearman_higher_order=0.1906, alphabet_size=20, frac_above_wild_type=0.01351, frac_dead=0.0001251, frac_order_ge2=0.9927, n_alive=7993, n_genotypes=7994, n_sites=3, nonadditive_variance_fraction=0.8337, nonadditive_variance_fraction_alive=0.8314 | 5f27ea5 ⚠dirty |
| `e2b032c7` | rse_count | landscape=TrpB3B, measurement=rse_count, seed=0 | rse_fraction=0.07202, rse_pairs=78, rse_pairs_examined=1083 | 5f27ea5 ⚠dirty |
| `a4bad79b` | stack_topk_headroom | landscape=TrpB3B, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.09238, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.09238, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.01726 | 5f27ea5 ⚠dirty |
| `377c9ac0` | greedy_reachability | landscape=TrpB3B, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=0.6, greedy_hit_rate_restarts_5=0.4, greedy_optimum_hit_rate=0.4, greedy_oracle_calls=628.7, greedy_oracle_calls_restarts_1=96, greedy_oracle_calls_restarts_100=5838, greedy_oracle_calls_restarts_20=2143, greedy_oracle_calls_restarts_5=628.7, n_seeds=10, n_singles_available=57, path_accessibility=0 | 5f27ea5 ⚠dirty |
| `ac29aa01` | pairwise_fit | landscape=TrpB3B, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.08644, cv_r2_best=0.09154, cv_r2_order_1=0.08644, cv_r2_order_2=0.09154, cv_r2_order_3=0.09145, max_order_fitted=3, pairwise_increment=0.005099, structured_nonadditive_fraction=0.005099 | 5f27ea5 ⚠dirty |
| `6ab6482a` | additive_fit | landscape=TrpB3B, measurement=additive_fit, seed=0 | additive_r2_full=0.1002, additive_spearman_higher_order=0.09689, alphabet_size=20, frac_above_wild_type=0.1096, frac_dead=0.0001251, frac_order_ge2=0.9927, n_alive=7995, n_genotypes=7996, n_sites=3, nonadditive_variance_fraction=0.8998, nonadditive_variance_fraction_alive=0.897 | 5f27ea5 ⚠dirty |
| `dce092dc` | rse_count | landscape=TrpB3A, measurement=rse_count, seed=0 | rse_fraction=0.1634, rse_pairs=177, rse_pairs_examined=1083 | 5f27ea5 ⚠dirty |
| `3ac4a33a` | stack_topk_headroom | landscape=TrpB3A, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.1516, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.04657, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.06989 | 5f27ea5 ⚠dirty |
| `bf72a604` | greedy_reachability | landscape=TrpB3A, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=0.4, greedy_optimum_hit_rate=0.4, greedy_oracle_calls=740.3, greedy_oracle_calls_restarts_1=207, greedy_oracle_calls_restarts_100=5781, greedy_oracle_calls_restarts_20=2212, greedy_oracle_calls_restarts_5=740.3, n_seeds=10, n_singles_available=57, path_accessibility=0.1667 | 5f27ea5 ⚠dirty |
| `7d649cfe` | pairwise_fit | landscape=TrpB3A, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.2055, cv_r2_best=0.2227, cv_r2_order_1=0.2055, cv_r2_order_2=0.2113, cv_r2_order_3=0.2227, max_order_fitted=3, pairwise_increment=0.005873, structured_nonadditive_fraction=0.0172 | 5f27ea5 ⚠dirty |
| `51702596` | additive_fit | landscape=TrpB3A, measurement=additive_fit, seed=0 | additive_r2_full=0.2202, additive_spearman_higher_order=0.1265, alphabet_size=20, frac_above_wild_type=0.7769, frac_dead=0.0001255, frac_order_ge2=0.9927, n_alive=7970, n_genotypes=7971, n_sites=3, nonadditive_variance_fraction=0.7798, nonadditive_variance_fraction_alive=0.7734 | 5f27ea5 ⚠dirty |
| `99908033` | rse_count | landscape=DHFR, measurement=rse_count, seed=0 | rse_fraction=0.1543, rse_pairs=50, rse_pairs_examined=324 | 5f27ea5 ⚠dirty |
| `ec71b308` | stack_topk_headroom | landscape=DHFR, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=28, additive_null_gain_fraction_b100=0.1573, additive_null_hit_rate_b100=0, global_optimum_fitness=1.396, stack_topk_gain_fraction=0.08648, stack_topk_hit_rate=0, stack_topk_oracle_calls=27, wild_type_fitness=-0.7256 | 5f27ea5 ⚠dirty |
| `8484a09f` | greedy_reachability | landscape=DHFR, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=0.7, greedy_hit_rate_restarts_20=0.2, greedy_hit_rate_restarts_5=0, greedy_optimum_hit_rate=0, greedy_oracle_calls=624.6, greedy_oracle_calls_restarts_1=213, greedy_oracle_calls_restarts_100=9163, greedy_oracle_calls_restarts_20=2179, greedy_oracle_calls_restarts_5=624.6, n_seeds=10, n_singles_available=27, path_accessibility=0.03472 | 5f27ea5 ⚠dirty |
| `d7ac5eda` | pairwise_fit | landscape=DHFR, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.2769, cv_r2_best=0.8248, cv_r2_order_1=0.2769, cv_r2_order_2=0.729, cv_r2_order_3=0.8248, max_order_fitted=3, pairwise_increment=0.4521, structured_nonadditive_fraction=0.5478 | 5f27ea5 ⚠dirty |
| `906f63ce` | additive_fit | landscape=DHFR, measurement=additive_fit, seed=0 | additive_r2_full=0.2771, additive_spearman_higher_order=0.02716, alphabet_size=4, frac_above_wild_type=0.5699, frac_dead=3.827e-06, frac_order_ge2=0.9999, n_alive=2.613e+05, n_genotypes=2.613e+05, n_sites=9, nonadditive_variance_fraction=0.7229, nonadditive_variance_fraction_alive=0.7229 | 5f27ea5 ⚠dirty |
| `310fe2e7` | rse_count | landscape=T7, measurement=rse_count, seed=0 | rse_fraction=0.09438, rse_pairs=99, rse_pairs_examined=1049 | 5f27ea5 ⚠dirty |
| `8820e35c` | stack_topk_headroom | landscape=T7, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=58, additive_null_gain_fraction_b100=0.6632, additive_null_hit_rate_b100=0, global_optimum_fitness=0.8512, stack_topk_gain_fraction=0.4916, stack_topk_hit_rate=0, stack_topk_oracle_calls=57, wild_type_fitness=-0.4528 | 5f27ea5 ⚠dirty |
| `c671cc7a` | greedy_reachability | landscape=T7, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=0.7, greedy_hit_rate_restarts_20=0.3, greedy_hit_rate_restarts_5=0, greedy_optimum_hit_rate=0, greedy_oracle_calls=471.4, greedy_oracle_calls_restarts_1=95, greedy_oracle_calls_restarts_100=4882, greedy_oracle_calls_restarts_20=1688, greedy_oracle_calls_restarts_5=471.4, n_seeds=10, n_singles_available=57, path_accessibility=0 | 5f27ea5 ⚠dirty |
| `92257b17` | pairwise_fit | landscape=T7, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.02343, cv_r2_best=0.02688, cv_r2_order_1=0.02343, cv_r2_order_2=0.02688, cv_r2_order_3=0.02685, hiconf_cv_r2_additive=0.039, hiconf_cv_r2_pairwise=0.04835, hiconf_pairwise_increment=0.009349, hiconf_read_threshold=11, max_order_fitted=3, n_hiconf=3499, pairwise_increment=0.003447, structured_nonadditive_fraction=0.003447 | 5f27ea5 ⚠dirty |
| `b939cbf5` | additive_fit | landscape=T7, measurement=additive_fit, seed=0 | additive_r2_full=0.04061, additive_spearman_higher_order=-0.03741, alphabet_size=20, frac_above_wild_type=0.3405, frac_dead=0.17, frac_order_ge2=0.9914, n_alive=5582, n_genotypes=6725, n_sites=3, noise_fraction=0.2656, noise_fraction_median=0.09471, nonadditive_variance_fraction=0.9594, nonadditive_variance_fraction_alive=0.9513, reliability_ceiling=0.7344 | 5f27ea5 ⚠dirty |
| `5c4b5977` | rse_count | landscape=GB1, measurement=rse_count, seed=0 | rse_fraction=0.04022, rse_pairs=87, rse_pairs_examined=2163 | 5f27ea5 ⚠dirty |
| `b84deb2f` | stack_topk_headroom | landscape=GB1, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=77, additive_null_gain_fraction_b100=0.3073, additive_null_hit_rate_b100=0, global_optimum_fitness=8.762, stack_topk_gain_fraction=0.06686, stack_topk_hit_rate=0, stack_topk_oracle_calls=76, wild_type_fitness=0.00389 | 5f27ea5 ⚠dirty |
| `55cf85a7` | greedy_reachability | landscape=GB1, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=0.7, greedy_optimum_hit_rate=0.7, greedy_oracle_calls=1353, greedy_oracle_calls_restarts_1=299, greedy_oracle_calls_restarts_100=1.664e+04, greedy_oracle_calls_restarts_20=4403, greedy_oracle_calls_restarts_5=1353, n_seeds=10, n_singles_available=76, path_accessibility=0.5833 | 5f27ea5 ⚠dirty |
| `bcb05bd7` | pairwise_fit | landscape=GB1, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.1933, cv_r2_best=0.8851, cv_r2_order_1=0.1933, cv_r2_order_2=0.6103, cv_r2_order_3=0.8851, hiconf_cv_r2_additive=0.2259, hiconf_cv_r2_pairwise=0.6465, hiconf_pairwise_increment=0.4206, hiconf_read_threshold=249, max_order_fitted=3, n_hiconf=7.478e+04, pairwise_increment=0.417, structured_nonadditive_fraction=0.6918 | 5f27ea5 ⚠dirty |
| `bd276210` | additive_fit | landscape=GB1, measurement=additive_fit, seed=0 | additive_r2_full=0.1944, additive_spearman_higher_order=0.476, alphabet_size=20, frac_above_wild_type=0.4518, frac_dead=0.9195, frac_order_ge2=0.9995, n_alive=1.202e+04, n_genotypes=1.494e+05, n_sites=4, nonadditive_variance_fraction=0.8056, nonadditive_variance_fraction_alive=0.6341 | 5f27ea5 ⚠dirty |
| `4e48f255` | rse_count | landscape=TEV, measurement=rse_count, seed=0 | rse_fraction=0.1717, rse_pairs=372, rse_pairs_examined=2166 | 5f27ea5 ⚠dirty |
| `056a6484` | stack_topk_headroom | landscape=TEV, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=77, additive_null_gain_fraction_b100=0.2035, additive_null_hit_rate_b100=0, global_optimum_fitness=1.404, stack_topk_gain_fraction=0.07928, stack_topk_hit_rate=0, stack_topk_oracle_calls=76, wild_type_fitness=-0.01623 | 5f27ea5 ⚠dirty |
| `632f9168` | greedy_reachability | landscape=TEV, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=0, greedy_hit_rate_restarts_100=0.6, greedy_hit_rate_restarts_20=0, greedy_hit_rate_restarts_5=0, greedy_optimum_hit_rate=0, greedy_oracle_calls=904.5, greedy_oracle_calls_restarts_1=134, greedy_oracle_calls_restarts_100=1.761e+04, greedy_oracle_calls_restarts_20=3993, greedy_oracle_calls_restarts_5=904.5, n_seeds=10, n_singles_available=76, path_accessibility=0.04167 | 5f27ea5 ⚠dirty |
| `60cfbf18` | pairwise_fit | landscape=TEV, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.04698, cv_r2_best=0.07747, cv_r2_order_1=0.04698, cv_r2_order_2=0.07669, cv_r2_order_3=0.07747, hiconf_cv_r2_additive=0.2349, hiconf_cv_r2_pairwise=0.492, hiconf_pairwise_increment=0.2571, hiconf_read_threshold=209, max_order_fitted=3, n_hiconf=7.963e+04, pairwise_increment=0.02971, structured_nonadditive_fraction=0.03049 | 5f27ea5 ⚠dirty |
| `4419aa2b` | additive_fit | landscape=TEV, measurement=additive_fit, seed=0 | additive_r2_full=0.04796, additive_spearman_higher_order=-0.004951, alphabet_size=20, frac_above_wild_type=0.5053, frac_dead=0.00257, frac_order_ge2=0.9995, n_alive=1.587e+05, n_genotypes=1.591e+05, n_sites=4, noise_fraction=0.3316, noise_fraction_median=0.03467, nonadditive_variance_fraction=0.952, nonadditive_variance_fraction_alive=0.9546, reliability_ceiling=0.6684 | 5f27ea5 ⚠dirty |
| `56228a3c` | rse_count | landscape=TrpB4, measurement=rse_count, seed=0 | rse_fraction=0.03093, rse_pairs=67, rse_pairs_examined=2166 | 5f27ea5 ⚠dirty |
| `9ddaf758` | stack_topk_headroom | landscape=TrpB4, measurement=stack_topk_headroom, seed=0 | additive_null_fitting_cost=77, additive_null_gain_fraction_b100=0.03996, additive_null_hit_rate_b100=0, global_optimum_fitness=1, stack_topk_gain_fraction=0.0301, stack_topk_hit_rate=0, stack_topk_oracle_calls=76, wild_type_fitness=0.009906 | 5f27ea5 ⚠dirty |
| `f0cc0f06` | greedy_reachability | landscape=TrpB4, measurement=greedy_reachability, seed=0 | greedy_hit_rate_restarts_1=1, greedy_hit_rate_restarts_100=1, greedy_hit_rate_restarts_20=1, greedy_hit_rate_restarts_5=1, greedy_optimum_hit_rate=1, greedy_oracle_calls=1346, greedy_oracle_calls_restarts_1=468, greedy_oracle_calls_restarts_100=1.734e+04, greedy_oracle_calls_restarts_20=4453, greedy_oracle_calls_restarts_5=1346, n_seeds=10, n_singles_available=76, path_accessibility=0.625 | 5f27ea5 ⚠dirty |
| `6441fb78` | pairwise_fit | landscape=TrpB4, measurement=pairwise_fit, seed=0 | cv_r2_additive=0.2562, cv_r2_best=0.7594, cv_r2_order_1=0.2562, cv_r2_order_2=0.6002, cv_r2_order_3=0.7594, max_order_fitted=3, pairwise_increment=0.344, structured_nonadditive_fraction=0.5032 | 5f27ea5 ⚠dirty |
| `246727a9` | additive_fit | landscape=TrpB4, measurement=additive_fit, seed=0 | additive_r2_full=0.2568, additive_spearman_higher_order=0.06958, alphabet_size=20, frac_above_wild_type=0.5676, frac_dead=2.514e-05, frac_order_ge2=0.9995, n_alive=1.591e+05, n_genotypes=1.591e+05, n_sites=4, nonadditive_variance_fraction=0.7432, nonadditive_variance_fraction_alive=0.7432 | 5f27ea5 ⚠dirty |

### 1.2 — D1: Structure invariance under point mutation · `complete`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `2ed33c8a` | substitution_stratified | model=facebook/esmfold_v1, strata=ddG band | median_ca_rmsd_mild=0.2137, median_ca_rmsd_moderate=0.3218, median_ca_rmsd_severe=0.5411, median_ca_rmsd_stabilising=0.2099, median_ca_rmsd_unmeasured=0.5666, median_tdi_hamming_mild=0.03479, median_tdi_hamming_moderate=0.06667, median_tdi_hamming_severe=0.08955, median_tdi_hamming_stabilising=0.02947, median_tdi_hamming_unmeasured=0.0433, n_mild=250, n_moderate=257, n_severe=243, n_stabilising=250, n_unmeasured=80 | eff049b ⚠dirty |
| `be20fa92` | struct_displacement | model=facebook/esmfold_v1, n_proteins=54 | folding_floor_ca_rmsd=3.351e-15, folding_floor_is_zero=0, folding_floor_tdi_hamming=0, folding_floor_tm_score=1, median_ca_rmsd=0.324, median_tdi_hamming=0.05172, median_tm_score=0.9838, n_mutants=1080, n_proteins=54, rmsd_signal_over_floor=9.667e+13 | eff049b ⚠dirty |
| `3a340545` | struct_displacement | model=facebook/esmfold_v1, n_proteins=54 | folding_floor_ca_rmsd=3.351e-15, folding_floor_is_zero=0, folding_floor_tdi_hamming=0, folding_floor_tm_score=1, median_ca_rmsd=0.324, median_ca_rmsd_mild=0.2137, median_ca_rmsd_moderate=0.3218, median_ca_rmsd_severe=0.5411, median_ca_rmsd_stabilising=0.2099, median_ca_rmsd_unmeasured=0.5666, median_tdi_hamming=0.05172, median_tdi_hamming_mild=0.03479, median_tdi_hamming_moderate=0.06667, median_tdi_hamming_severe=0.08955, median_tdi_hamming_stabilising=0.02947, median_tdi_hamming_unmeasured=0.0433, median_tm_score=0.9838, n_mild=250, n_moderate=257, n_mutants=1080, n_proteins=54, n_severe=243, n_stabilising=250, n_unmeasured=80, rmsd_signal_over_floor=9.667e+13 | — ⚠dirty |
| `a27f70f8` | noise_floor | backbone=westlake-repl/SaProt_650M_AF2, protein=GB1, seed=0 | frac_displacement_within_5_residues=0.3978, length=56, mutation_displacement_max=0.2483, mutation_displacement_median=0.1318, mutation_displacement_min=0.1102, n_mutants=20, noise_batch_position_nostruct=0.001358, noise_batch_size=0.001445, noise_floor=0.001445, noise_floor_below_float_resolution=0, noise_identical_call=0, signal_to_noise=91.24 | 3dd0286 ⚠dirty |
| `be391913` | noise_floor | backbone=westlake-repl/SaProt_650M_AF2, protein=ParD3, seed=0 | frac_displacement_within_5_residues=0.4434, length=85, mutation_displacement_max=0.182, mutation_displacement_median=0.1201, mutation_displacement_min=0.07402, n_mutants=20, noise_batch_position_nostruct=0.001397, noise_batch_size=0.001364, noise_floor=0.001397, noise_floor_below_float_resolution=0, noise_identical_call=0, signal_to_noise=85.98 | 3dd0286 ⚠dirty |
| `f858f4e0` | noise_floor | backbone=westlake-repl/SaProt_650M_AF2, protein=ParD2, seed=0 | frac_displacement_within_5_residues=0.4417, length=87, mutation_displacement_max=0.1412, mutation_displacement_median=0.1196, mutation_displacement_min=0.09157, n_mutants=20, noise_batch_position_nostruct=0.001375, noise_batch_size=0.001381, noise_floor=0.001381, noise_floor_below_float_resolution=0, noise_identical_call=0, signal_to_noise=86.62 | 3dd0286 ⚠dirty |
| `eaeb07e6` | noise_floor | backbone=westlake-repl/SaProt_650M_AF2, protein=TrpB, seed=0 | frac_displacement_within_5_residues=0.2589, length=389, mutation_displacement_max=0.06729, mutation_displacement_median=0.05043, mutation_displacement_min=0.03348, n_mutants=20, noise_batch_position_nostruct=0, noise_batch_size=0, noise_floor=0, noise_floor_below_float_resolution=1, noise_identical_call=0 | 3dd0286 ⚠dirty |
| `3c89b2e5` | noise_floor | backbone=westlake-repl/SaProt_650M_AF2, protein=TEV, seed=0 | frac_displacement_within_5_residues=0.3276, length=229, mutation_displacement_max=0.1162, mutation_displacement_median=0.0736, mutation_displacement_min=0.05149, n_mutants=20, noise_batch_position_nostruct=0, noise_batch_size=0, noise_floor=0, noise_floor_below_float_resolution=1, noise_identical_call=0 | 3dd0286 ⚠dirty |

### 1.3 — D2: Latent capacity and dimension · `complete`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `edb4c87f` | backbone_sweep | backbones=saprot,esm2, seed=0 | rho_at_pos_esm2=0.2651, rho_at_pos_saprot=0.1969 | eff049b ⚠dirty |
| `2a833d0d` | dim_sweep | backbone=facebook/esm2_t33_650M_UR50D, seed=0 | rho_d128=0.5024, rho_d256=0.5057, rho_d512=0.5115, rho_d64=0.503 | eff049b ⚠dirty |
| `05c6a4f0` | displacement_vs_ddg | backbone=facebook/esm2_t33_650M_UR50D, seed=0 | mean_length=52.94, n_pairs=1000, n_pairs_with_3di=1000, per_residue_advantage_rho=0.08387, rho_at_pos_vs_absddG=0.2651, rho_at_pos_vs_length=-0.004569, rho_d128=0.5024, rho_d256=0.5057, rho_d512=0.5115, rho_d64=0.503, rho_frobenius_vs_absddG=0.4452, rho_pooled_vs_absddG=0.3613, rho_pooled_vs_length=-0.3069, structure_aware=0 | eff049b ⚠dirty |
| `abf39a4d` | dim_sweep | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | rho_d128=0.3321, rho_d256=0.3376, rho_d512=0.3466, rho_d64=0.3279 | eff049b ⚠dirty |
| `4260b464` | displacement_vs_ddg | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | mean_length=52.94, n_pairs=1000, n_pairs_with_3di=1000, per_residue_advantage_rho=-0.006486, rho_at_pos_vs_absddG=0.1969, rho_at_pos_vs_length=-0.142, rho_d128=0.3321, rho_d256=0.3376, rho_d512=0.3466, rho_d64=0.3279, rho_frobenius_vs_absddG=0.3044, rho_pooled_vs_absddG=0.3109, rho_pooled_vs_length=-0.127, structure_aware=1 | eff049b ⚠dirty |
| `615b9ce9` | dim_sweep | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | rho_d128=0.3321, rho_d256=0.3376, rho_d512=0.3466, rho_d64=0.3279 | eff049b ⚠dirty |
| `f6deba4c` | displacement_vs_ddg | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | mean_length=52.94, n_pairs=1000, n_pairs_with_3di=1000, per_residue_advantage_rho=-0.006527, rho_at_pos_vs_absddG=0.1969, rho_at_pos_vs_length=-0.1421, rho_d128=0.3321, rho_d256=0.3376, rho_d512=0.3466, rho_d64=0.3279, rho_frobenius_vs_absddG=0.3044, rho_pooled_vs_absddG=0.3109, rho_pooled_vs_length=-0.1271, structure_aware=1 | eff049b ⚠dirty |
| `433ea5d2` | backbone_sweep | backbones=saprot,esm2, seed=0 | rho_at_pos_esm2=0.2649, rho_at_pos_saprot=0.1312 | — ⚠dirty |
| `e8e63b45` | dim_sweep | backbone=facebook/esm2_t33_650M_UR50D, seed=0 | rho_d128=0.5031, rho_d256=0.5054, rho_d512=0.5116, rho_d64=0.5027 | — ⚠dirty |
| `e2dd65b1` | displacement_vs_ddg | backbone=facebook/esm2_t33_650M_UR50D, seed=0 | mean_length=52.94, n_pairs=1000, per_residue_advantage_rho=0.08398, rho_at_pos_vs_absddG=0.2649, rho_at_pos_vs_length=-0.004409, rho_d128=0.5031, rho_d256=0.5054, rho_d512=0.5116, rho_d64=0.5027, rho_frobenius_vs_absddG=0.4454, rho_pooled_vs_absddG=0.3614, rho_pooled_vs_length=-0.3064 | — ⚠dirty |
| `bf38f99e` | dim_sweep | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | rho_d128=0.473, rho_d256=0.4931, rho_d512=0.511, rho_d64=0.4488 | — ⚠dirty |
| `1ce99ad2` | displacement_vs_ddg | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | mean_length=52.94, n_pairs=1000, per_residue_advantage_rho=0.04898, rho_at_pos_vs_absddG=0.1312, rho_at_pos_vs_length=-0.07481, rho_d128=0.473, rho_d256=0.4931, rho_d512=0.511, rho_d64=0.4488, rho_frobenius_vs_absddG=0.4591, rho_pooled_vs_absddG=0.4101, rho_pooled_vs_length=-0.1739 | — ⚠dirty |
| `12288455` | backbone_sweep | backbones=saprot,esm2, seed=0 | rho_at_pos_esm2=0.265, rho_at_pos_saprot=0.1311 | c53c39f ⚠dirty |
| `4ce0b641` | dim_sweep | backbone=facebook/esm2_t33_650M_UR50D, seed=0 | rho_d128=0.5024, rho_d256=0.5057, rho_d512=0.5115, rho_d64=0.503 | c53c39f ⚠dirty |
| `8ea5001b` | displacement_vs_ddg | backbone=facebook/esm2_t33_650M_UR50D, seed=0 | mean_length=52.94, n_pairs=1000, per_residue_advantage_rho=0.08384, rho_at_pos_vs_absddG=0.265, rho_at_pos_vs_length=-0.004534, rho_d128=0.5024, rho_d256=0.5057, rho_d512=0.5115, rho_d64=0.503, rho_frobenius_vs_absddG=0.4452, rho_pooled_vs_absddG=0.3613, rho_pooled_vs_length=-0.307 | c53c39f ⚠dirty |
| `f86520ab` | dim_sweep | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | rho_d128=0.4731, rho_d256=0.4934, rho_d512=0.5111, rho_d64=0.449 | c53c39f ⚠dirty |
| `e34b75be` | displacement_vs_ddg | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | mean_length=52.94, n_pairs=1000, per_residue_advantage_rho=0.04894, rho_at_pos_vs_absddG=0.1311, rho_at_pos_vs_length=-0.07478, rho_d128=0.4731, rho_d256=0.4934, rho_d512=0.5111, rho_d64=0.449, rho_frobenius_vs_absddG=0.4591, rho_pooled_vs_absddG=0.4101, rho_pooled_vs_length=-0.1741 | c53c39f ⚠dirty |
| `94cb3e7f` | backbone_sweep | backbones=saprot,esm2, seed=0 | rho_at_pos_esm2=0.4657, rho_at_pos_saprot=0.252 | c53c39f ⚠dirty |
| `d3162de7` | dim_sweep | backbone=facebook/esm2_t33_650M_UR50D, seed=0 | rho_d128=0.6732, rho_d256=0.6617, rho_d512=0.6567, rho_d64=0.6758 | c53c39f ⚠dirty |
| `b096eee4` | displacement_vs_ddg | backbone=facebook/esm2_t33_650M_UR50D, seed=0 | mean_length=39, n_pairs=120, per_residue_advantage_rho=0.05726, rho_at_pos_vs_absddG=0.4657, rho_at_pos_vs_length=-0.1198, rho_d128=0.6732, rho_d256=0.6617, rho_d512=0.6567, rho_d64=0.6758, rho_frobenius_vs_absddG=0.6658, rho_pooled_vs_absddG=0.6086, rho_pooled_vs_length=-0.001333 | c53c39f ⚠dirty |
| `d6d8ea8b` | dim_sweep | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | rho_d128=0.6385, rho_d256=0.6418, rho_d512=0.647, rho_d64=0.6256 | c53c39f ⚠dirty |
| `c01e19e8` | displacement_vs_ddg | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | mean_length=39, n_pairs=120, per_residue_advantage_rho=0.006109, rho_at_pos_vs_absddG=0.252, rho_at_pos_vs_length=0.2651, rho_d128=0.6385, rho_d256=0.6418, rho_d512=0.647, rho_d64=0.6256, rho_frobenius_vs_absddG=0.6511, rho_pooled_vs_absddG=0.645, rho_pooled_vs_length=0.04879 | c53c39f ⚠dirty |
| `c14df74b` | backbone_sweep | backbones=saprot,esm2, seed=0 | rho_at_pos_esm2=0.2651, rho_at_pos_saprot=0.1311 | c53c39f ⚠dirty |
| `c4937885` | dim_sweep | backbone=facebook/esm2_t33_650M_UR50D, seed=0 | rho_d128=0.06074, rho_d256=0.1038, rho_d512=0.1404, rho_d64=0.0174 | c53c39f ⚠dirty |
| `7f901149` | displacement_vs_ddg | backbone=facebook/esm2_t33_650M_UR50D, seed=0 | mean_length=52.94, n_pairs=1000, pooling_penalty_rho=-0.09619, rho_at_pos_vs_absddG=0.2651, rho_at_pos_vs_length=-0.004569, rho_d128=0.06074, rho_d256=0.1038, rho_d512=0.1404, rho_d64=0.0174, rho_frobenius_vs_absddG=0.4452, rho_pooled_vs_absddG=0.3613, rho_pooled_vs_length=-0.3069 | c53c39f ⚠dirty |
| `97087198` | dim_sweep | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | rho_d128=-0.02778, rho_d256=0.004412, rho_d512=0.03328, rho_d64=-0.05657 | c53c39f ⚠dirty |
| `f47ed864` | displacement_vs_ddg | backbone=westlake-repl/SaProt_650M_AF2, seed=0 | mean_length=52.94, n_pairs=1000, pooling_penalty_rho=-0.279, rho_at_pos_vs_absddG=0.1311, rho_at_pos_vs_length=-0.07478, rho_d128=-0.02778, rho_d256=0.004412, rho_d512=0.03328, rho_d64=-0.05657, rho_frobenius_vs_absddG=0.4591, rho_pooled_vs_absddG=0.4101, rho_pooled_vs_length=-0.1741 | c53c39f ⚠dirty |

### 1.4 — D4: Inverse-dynamics feasibility probe · `complete`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `95247862` | recovery_vs_length | backbone=westlake-repl/SaProt_650M_AF2, n_proteins=54, seed=0 | position_top1_L_0-50=0.9979, position_top1_L_100-inf=1, position_top1_L_50-60=1, position_top1_L_60-70=1, position_top1_L_70-100=1 | c53c39f ⚠dirty |
| `f106a417` | recovery_pooled_vs_residue | backbone=westlake-repl/SaProt_650M_AF2, n_proteins=54, seed=0 | aa_top1_per_residue=0.9991, aa_top1_pooled=0.9417, aa_top5_pooled=0.9833, median_shift_share_at_position=0.1063, pooled_penalty_top1=0.05741 | c53c39f ⚠dirty |
| `7784a874` | mutation_recovery | backbone=westlake-repl/SaProt_650M_AF2, n_proteins=54, seed=0 | aa_top1_chance=0.05, aa_top1_per_residue=0.9991, aa_top5_per_residue=1, median_rank_of_true_position=0, n_pairs=1080, position_top1=0.9991, position_top1_chance=0.01879, position_top1_over_chance=53.17, position_top5=1, position_top5_chance=0.09395 | c53c39f ⚠dirty |

### 1.5 — Phase 1 gate: consolidate and decide **[GATE]** · `complete`
- Verdict: **go** (2026-11-26T23:45:47+00:00) PROCEED to Phase 2. Three H4 landscapes (GB1 +0.421, TrpB4 +0.344, TEV +0.257) and two controls have verified wild types; controls are clean (path 1.000, zero traps, stack-top-k 1.00) against path 0.000-0.208 on the H4 set. Difficulty rises monotonically with depth: greedy 0.906 -> 0.242 and path accessibility 0.609 -> 0.095 over HIS3 dimensions 3-9. Inverse-dynamics precondition holds at 53x chance. Three stated justifications refuted (pooling attenuation, structure invariance, greedy solving 4/5) while all three decisions stand. Four conditions carried: ESM-2 becomes default backbone pending H1; reconcile B=100 with the registered greedy before 6.3; resolve ParD2/ParD3 variable positions; do not reopen TrpB3 without verified wild types.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `3d1cb20c` | consolidated_report | scope=steps 1.1-1.4 | amendments_logged=15, conditions_carried_to_phase2=4, control_path_accessibility=1, depth_greedy_d3=0.9055, depth_greedy_d9=0.242, depth_path_d3=0.6089, depth_path_d9=0.09542, greedy_hit_rate_min_verified=0, inverse_position_chance=0.01879, inverse_position_top1=0.9991, latent_dim_chosen=128, n_diagnostics_complete=4, n_h4_landscapes=3, n_landscapes_verified_wild_type=5, path_accessibility_min_verified=0, rho_ddg_esm2=0.4452, rho_ddg_saprot_with_3di=0.3044, structure_tdi_floor=0, structure_tdi_median=0.05172, structure_tm_median=0.9838, structured_epistasis_max_verified=0.4206 | 6960ad7 ⚠dirty |

## Phase 2 — Reward head

### 2.1 — Implement and train the reward head · `complete`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `a5ea4e81` | trainability_screen | model=gp_structure_kernel, role=H1 sensitivity, seed=0 | delta_from_exclusion=0.03851, n_assays_registered=11, n_assays_trainable=9, spearman_mean_registered_11=0.5741, spearman_mean_trainable_9=0.6127 | 22d451a |
| `e0b84289` | trainability_screen | model=gp_zeroshot_mean, role=H1 sensitivity, seed=0 | delta_from_exclusion=0.05103, n_assays_registered=11, n_assays_trainable=9, spearman_mean_registered_11=0.5247, spearman_mean_trainable_9=0.5757 | 22d451a |
| `6d98320a` | trainability_screen | assay=SPG1_STRSG_Wu_2016, seed=0 | n_train=300, oof_spearman=0.6804, train_score_sd=0.5587, trainable=1 | 22d451a |
| `bc7a3a3e` | trainability_screen | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0 | n_train=300, oof_spearman=-0.01181, train_score_sd=3218, trainable=0 | 22d451a |
| `3b4ce14b` | trainability_screen | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0 | n_train=300, oof_spearman=0.1309, train_score_sd=5682, trainable=1 | 22d451a |
| `717e38a8` | trainability_screen | assay=PHOT_CHLRE_Chen_2023, seed=0 | n_train=300, oof_spearman=0.5359, train_score_sd=0.3313, trainable=1 | 22d451a |
| `365f4988` | trainability_screen | assay=HIS7_YEAST_Pokusaeva_2019, seed=0 | n_train=300, oof_spearman=0.2686, train_score_sd=0.249, trainable=1 | 22d451a |
| `23c5cda6` | trainability_screen | assay=GFP_AEQVI_Sarkisyan_2016, seed=0 | n_train=300, oof_spearman=0.2867, train_score_sd=0.6687, trainable=1 | 22d451a |
| `3767d7af` | trainability_screen | assay=GCN4_YEAST_Staller_2018, seed=0 | n_train=88, oof_spearman=-0.1201, train_score_sd=0.3154, trainable=0 | 22d451a |
| `b12509ca` | trainability_screen | assay=F7YBW8_MESOW_Ding_2023, seed=0 | n_train=166, oof_spearman=0.6394, train_score_sd=0.2823, trainable=1 | 22d451a |
| `9f8c5ca8` | trainability_screen | assay=F7YBW8_MESOW_Aakre_2015, seed=0 | n_train=300, oof_spearman=0.8645, train_score_sd=0.3649, trainable=1 | 22d451a |
| `14e2c720` | trainability_screen | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0 | n_train=300, oof_spearman=0.1433, train_score_sd=1.198e+04, trainable=1 | 22d451a |
| `54ba2bd7` | trainability_screen | assay=CAPSD_AAV2S_Sinai_2021, seed=0 | n_train=300, oof_spearman=0.5483, train_score_sd=3.224, trainable=1 | 22d451a |
| `3b078aab` | fitness_training | backbone=westlake-repl/SaProt_650M_AF2, depth_aware=True, depth_transform=linear, equal_order_frac=0.0, instance=benchmark, seed=0, target=fitness | chance_spearman_max_abs=0.4948, chance_spearman_mean_abs=0.2913, depth_aware=1, depth_beta=0.6004, depth_beta_init=0.6931, epochs=300, equal_order_frac=0, final_loss=0.4437, frac_assays_positive=1, init_seed=0, n_assays=11, n_assays_above_chance=8, n_assays_beating_order_only=8, n_pairs_equal_order=3.531e+05, n_pairs_total=4.19e+05, n_test_variants=9.432e+05, n_train_rows=2954, order_only_spearman_max_abs=0.5046, order_only_spearman_mean_abs=0.3034, spearman_mean=0.3928, spearman_median=0.3927, spearman_min=0.00339, spearman_p10=0.1951, spearman_p90=0.5309, spearman_seq_only_mean=0.2765, within_order_mean=0.2129 | f38cf6c ⚠dirty |
| `9f59b99d` | fitness_training | backbone=westlake-repl/SaProt_650M_AF2, depth_aware=True, depth_transform=log, equal_order_frac=0.0, instance=planning, seed=0, target=fitness | chance_spearman_max_abs=0.4544, chance_spearman_mean_abs=0.3015, depth_aware=1, depth_beta=0.7141, epochs=300, equal_order_frac=0, final_loss=0.4377, frac_assays_positive=0.8571, init_seed=0, n_assays=7, n_assays_above_chance=5, n_assays_beating_order_only=4, n_pairs_equal_order=2.298e+05, n_pairs_total=2.716e+05, n_test_variants=2.851e+05, n_train_rows=1888, order_only_spearman_max_abs=0.4639, order_only_spearman_mean_abs=0.3119, spearman_mean=0.2951, spearman_median=0.3893, spearman_min=-0.01022, spearman_p10=-4.334e-05, spearman_p90=0.4783, spearman_seq_only_mean=0.2412, within_order_mean=0.1597 | f38cf6c ⚠dirty |
| `60107554` | fitness_training | backbone=westlake-repl/SaProt_650M_AF2, depth_aware=True, depth_transform=linear, equal_order_frac=0.0, instance=planning, seed=0, target=fitness | chance_spearman_max_abs=0.4544, chance_spearman_mean_abs=0.3015, depth_aware=1, depth_beta=0.6271, epochs=300, equal_order_frac=0, final_loss=0.4434, frac_assays_positive=1, init_seed=0, n_assays=7, n_assays_above_chance=5, n_assays_beating_order_only=5, n_pairs_equal_order=2.298e+05, n_pairs_total=2.716e+05, n_test_variants=2.851e+05, n_train_rows=1888, order_only_spearman_max_abs=0.4639, order_only_spearman_mean_abs=0.3119, spearman_mean=0.3836, spearman_median=0.4131, spearman_min=0.09878, spearman_p10=0.1481, spearman_p90=0.5889, spearman_seq_only_mean=0.2475, within_order_mean=0.161 | f38cf6c ⚠dirty |
| `6321d855` | fitness_training | backbone=westlake-repl/SaProt_650M_AF2, equal_order_frac=0.5, instance=planning, seed=0, target=fitness | chance_spearman_max_abs=0.2094, chance_spearman_mean_abs=0.09789, epochs=300, equal_order_frac=0.5, final_loss=0.4435, frac_assays_positive=0.8571, init_seed=0, n_assays=7, n_assays_above_chance=5, n_assays_beating_order_only=3, n_pairs_equal_order=2.298e+05, n_pairs_total=2.716e+05, n_test_variants=2.851e+05, n_train_rows=1888, order_only_spearman_max_abs=0.4639, order_only_spearman_mean_abs=0.3119, spearman_mean=0.2571, spearman_median=0.3897, spearman_min=-0.1018, spearman_p10=-0.02891, spearman_p90=0.4123 | 5ab456f ⚠dirty |
| `df9d73a3` | fitness_training | backbone=westlake-repl/SaProt_650M_AF2, equal_order_frac=1.0, instance=planning, seed=0, target=fitness | chance_spearman_max_abs=0.2094, chance_spearman_mean_abs=0.09789, epochs=300, equal_order_frac=1, final_loss=0.4481, frac_assays_positive=0.7143, init_seed=0, n_assays=7, n_assays_above_chance=5, n_assays_beating_order_only=3, n_pairs_equal_order=2.298e+05, n_pairs_total=2.716e+05, n_test_variants=2.851e+05, n_train_rows=1888, order_only_spearman_max_abs=0.4639, order_only_spearman_mean_abs=0.3119, spearman_mean=0.2276, spearman_median=0.3598, spearman_min=-0.1267, spearman_p10=-0.09223, spearman_p90=0.3937 | 5ab456f ⚠dirty |
| `2ff603ac` | fitness_training | backbone=westlake-repl/SaProt_650M_AF2, instance=benchmark, seed=0, target=fitness | chance_spearman_max_abs=0.2094, chance_spearman_mean_abs=0.1134, epochs=300, final_loss=0.4508, frac_assays_positive=0.9091, init_seed=0, n_assays=11, n_assays_above_chance=10, n_assays_beating_order_only=6, n_test_variants=9.432e+05, n_train_rows=2954, order_only_spearman_max_abs=0.5046, order_only_spearman_mean_abs=0.3034, spearman_mean=0.2897, spearman_median=0.3468, spearman_min=-0.313, spearman_p10=0.1814, spearman_p90=0.4143 | 5ab456f ⚠dirty |
| `95481768` | fitness_training | backbone=westlake-repl/SaProt_650M_AF2, instance=planning, seed=0, target=fitness | chance_spearman_max_abs=0.2094, chance_spearman_mean_abs=0.09789, epochs=300, final_loss=0.4421, frac_assays_positive=0.8571, n_assays=7, n_assays_above_chance=6, n_assays_beating_order_only=4, n_test_variants=2.851e+05, n_train_rows=1888, order_only_spearman_max_abs=0.4639, order_only_spearman_mean_abs=0.3119, spearman_mean=0.2502, spearman_median=0.3702, spearman_min=-0.1754, spearman_p10=-0.02117, spearman_p90=0.4034 | 5ab456f ⚠dirty |
| `0ac7ea2f` | fitness_training | backbone=westlake-repl/SaProt_650M_AF2, instance=benchmark, seed=0, target=fitness | epochs=300, final_loss=0.4455, frac_assays_positive=0.9091, n_assays=11, n_assays_beating_order_only=5, n_test_variants=9.432e+05, n_train_rows=2954, order_only_spearman_max_abs=0.5046, order_only_spearman_mean_abs=0.3034, spearman_mean=0.3015, spearman_median=0.3383, spearman_min=-0.1553, spearman_p10=0.1933, spearman_p90=0.4403, untrained_spearman_max_abs=0.517, untrained_spearman_mean_abs=0.1583 | 5ab456f ⚠dirty |
| `452c7a99` | fitness_training | backbone=westlake-repl/SaProt_650M_AF2, instance=planning, seed=0, target=fitness | epochs=300, final_loss=0.4476, frac_assays_positive=0.8571, n_assays=7, n_assays_beating_order_only=4, n_test_variants=2.851e+05, n_train_rows=1888, order_only_spearman_max_abs=0.4639, order_only_spearman_mean_abs=0.3119, spearman_mean=0.2474, spearman_median=0.3792, spearman_min=-0.2471, spearman_p10=-0.03633, spearman_p90=0.4089, untrained_spearman_max_abs=0.517, untrained_spearman_mean_abs=0.1438 | 5ab456f ⚠dirty |
| `b8a22668` | censoring_decision | fitness=ranking, drop both-censored pairs, stability=inverse-variance weighted SmoothL1 | max_floor_fraction=0.4086, max_modal_share=0.3187, n_assays=7, n_assays_with_detection_limit=3, stability_ci_median=0.1319, stability_frac_at_rails=4.684e-06, stability_frac_ci_over_1=0.09674 | 6960ad7 ⚠dirty |
| `33a109f9` | reward_training | backbone=saprot, seed=0, target=stability | epochs=60, folds=5, frac_proteins_above_0.3=0.9, frac_proteins_positive=1, n_mutants=1000, n_proteins=50, n_trainable_params=2.659e+05, spearman_per_protein_mean=0.6737, spearman_per_protein_median=0.7526, spearman_per_protein_p10=0.3114, spearman_per_protein_p90=0.8827, spearman_pooled=0.3373 | 6960ad7 ⚠dirty |
| `8d450783` | reward_training | backbone=esm2, seed=0, target=stability | epochs=60, folds=5, frac_proteins_above_0.3=0.8, frac_proteins_positive=0.92, n_mutants=1000, n_proteins=50, n_trainable_params=2.659e+05, spearman_per_protein_mean=0.5248, spearman_per_protein_median=0.5985, spearman_per_protein_p10=0.1725, spearman_per_protein_p90=0.8397, spearman_pooled=0.2092 | 6960ad7 ⚠dirty |

### 2.2 — H1: Benchmark against the literature and the null **[GATE]** · `blocked`
- Verdict: **rescope** (2026-12-01T03:31:39+00:00) H1 re-scoped, not passed or failed outright. Step 2.2's own runs benchmark the 266k reward head on the frozen mean-pooled SaProt vector and FAIL: spearman_mean 0.44 against a registered 0.55, frac_assays_beating_null 0.545 against 0.70 (first run read 0.409/0.636; the spread is split-seed, not training-seed). The Phase 2 gate reads the same four conditions on the COMPLETED reward model -- GP + MSA-based zero-shot prior + ProteinMPNN structure kernel -- and PASSES: 0.574 / 0.909 / +0.250 / +0.273, no threshold edited at any point and the measured assay-difficulty offset NOT applied (0.55 clears unadjusted). Both readings stand; they are different models.

What this project's own representation contributes is the number that decides the claim: the whole 266k depth-aware head buys +0.019 over RidgeCV(pooled_embedding ++ mutation_count) and LOSES to it on median, and 61% of its +0.409 was a mutation counter (within-order rho +0.161). What closed the gap was a published alignment-based prior worth +0.096, against +0.049 for the structure kernel and -0.002 for the structure mean term. So H1 is a pass for the completed pipeline and a fail for the hypothesis that a world-model-trained frozen pooled representation is competitive.

vs_literature is closed, not outstanding: Kermut-sequence reproduced at +0.631 against its published +0.614 on the literature's own five datasets and protocol, and the matched-list offset quantified (six published methods score 0.12-0.27 lower on these eleven than on the other 206). higher_order_extrapolation, vs_additive_null_run, vs_frozen_regression, vs_zeroshot and zeroshot_as_prior are all measured and recorded under other experiment ids; the tracker's 'declared but not yet run' flags on this step are labelling artifacts. Genuinely not run here: our own reruns of ProteinNPT (400 h), MULTI-evolve, Cerebra and ProSST/VenusREM -- the offset measurement is what makes their published numbers readable without them.
- ❌ `spearman_mean >= 0.55` → observed `0.44`
- ✅ `margin_over_additive_null > 0.05` → observed `0.0899`
- ❌ `frac_assays_beating_null >= 0.7` → observed `0.5455`
- ✅ `spearman_mean_vs_frozen_regression > 0` → observed `0.1229`
- Pending: `higher_order_extrapolation`, `vs_additive_null_run`, `vs_frozen_regression`, `vs_literature`, `vs_zeroshot`, `zeroshot_as_prior`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `9e654f76` | vs_additive_null | baseline=additive+frozen_ridge, instance=benchmark, seed=4, split_seed=4 | additive_null_mean=0.3501, frac_assays_beating_null=0.5455, frozen_regression_depth_mean=0.3789, frozen_regression_mean=0.3171, h1_pass=0, margin_over_additive_null=0.0899, n_assays=11, spearman_mean=0.44, spearman_mean_vs_frozen_regression=0.1229, spearman_median=0.4587 | 5cd7b60 |
| `80d2f2e4` | vs_additive_null | baseline=additive+frozen_ridge, instance=benchmark, seed=3, split_seed=3 | additive_null_mean=0.3249, frac_assays_beating_null=0.7273, frozen_regression_depth_mean=0.3966, frozen_regression_mean=0.3138, h1_pass=0, margin_over_additive_null=0.1014, n_assays=11, spearman_mean=0.4263, spearman_mean_vs_frozen_regression=0.1125, spearman_median=0.4431 | 5cd7b60 |
| `fed347b8` | vs_additive_null | baseline=additive+frozen_ridge, instance=benchmark, seed=2, split_seed=2 | additive_null_mean=0.3309, frac_assays_beating_null=0.6364, frozen_regression_depth_mean=0.394, frozen_regression_mean=0.2982, h1_pass=0, margin_over_additive_null=0.08469, n_assays=11, spearman_mean=0.4156, spearman_mean_vs_frozen_regression=0.1173, spearman_median=0.41 | 9f5757b ⚠dirty |
| `68cec852` | vs_additive_null | baseline=additive+frozen_ridge, instance=benchmark, seed=1, split_seed=1 | additive_null_mean=0.3125, frac_assays_beating_null=0.7273, frozen_regression_depth_mean=0.3577, frozen_regression_mean=0.3058, h1_pass=0, margin_over_additive_null=0.1138, n_assays=11, spearman_mean=0.4262, spearman_mean_vs_frozen_regression=0.1205, spearman_median=0.4222 | 9f5757b ⚠dirty |
| `34a363e6` | vs_additive_null | baseline=additive+frozen_ridge, instance=benchmark, seed=0, split_seed=0 | additive_null_mean=0.3239, frac_assays_beating_null=0.6364, frozen_regression_depth_mean=0.3898, frozen_regression_mean=0.3009, h1_pass=0, margin_over_additive_null=0.08326, n_assays=11, spearman_mean=0.4071, spearman_mean_vs_frozen_regression=0.1062, spearman_median=0.4043 | 9f5757b ⚠dirty |
| `66130a70` | vs_additive_null | instance=benchmark, model=gp_zeroshot_mean, rescored=True, seed=0 | frac_assays_beating_null=0.5455, margin_over_additive_null=0.1044, spearman_mean=0.4283, spearman_mean_vs_frozen_regression=0.1274 | 65aa298 ⚠dirty |
| `10f710b3` | positional_readout | best_readout=pooled+displacement, instance=benchmark, seed=0 | mean_displacement=0.4082, mean_mut_mean=0.4128, mean_pooled=0.4099, mean_pooled+displacement=0.4131 | 857f7ee ⚠dirty |
| `5ab65cf0` | vs_additive_null | baseline=additive+frozen_ridge, instance=benchmark, seed=0 | additive_null_mean=0.3239, frac_assays_beating_null=0.6364, frozen_regression_depth_mean=0.3898, frozen_regression_mean=0.3009, h1_pass=0, margin_over_additive_null=0.08469, n_assays=11, spearman_mean=0.4086, spearman_mean_vs_frozen_regression=0.1077, spearman_median=0.404 | d667a54 ⚠dirty |

### 2.3 — Uncertainty calibration · `blocked`
- Verdict: **no-go** (2026-12-02T02:23:52+00:00) UNCERTAINTY IS NOT USABLE FOR EXPLORATION HERE, and that is the step's whole question. The only property the policy needs is that predicted sd RANKS realised error, and none of the three estimators has it: independent ensemble -0.0530, shared-trunk ensemble +0.0343, GP +0.0147. All three are within noise of zero, and the independent ensemble is slightly ANTI-correlated -- its confident predictions are marginally more wrong. An estimate that does not rank error sends a planner to explore where the model is noisy rather than where it is ignorant, which the plan's own rationale calls worse than no estimate at all. THE SHARED-TRUNK QUESTION THE PLAN SINGLED OUT IS ANSWERED, and the answer is worse than the prediction: the cheap variant under-disperses by a factor of THIRTY, dispersion ratio 0.033 mean and 0.026 median across eleven assays, because members sharing a trunk cannot disagree about anything the trunk has already decided. It is not a cost-reduction option, it is a different and much more overconfident model. WHAT PARTLY WORKS: the GP's 90% predictive interval covers 82.6%, so its SCALE is roughly honest even though its ORDERING is uninformative. Scale without ordering is enough for a trust region and not enough for exploration, which is the distinction this step was built to draw. CONSISTENT WITH H3, independently: Step 6.2 measured spearman_calibration_vs_policy_rank at +0.2443 against a bar of 0.5 and failed the mechanism clause. That failure now has a cause rather than being a bare number -- the uncertainty those policies consumed does not rank error in the first place. Detail: data/processed/calibration.json.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `8b7296e5` | risk_coverage | instance=benchmark, seed=0 | — | 8f73c1d |
| `9617b0e2` | calibration_curves | instance=benchmark, seed=0 | — | 8f73c1d |
| `2448e8f8` | shared_vs_independent_trunk | instance=benchmark, members=5, seed=0 | ensemble_rho_independent=0.3039, ensemble_rho_shared=0.3051, ensemble_sd_ranks_error_independent=-0.05304, ensemble_sd_ranks_error_shared=0.03426, gp_interval_coverage_90=0.8263, gp_sd_ranks_error=0.01471, shared_over_independent_dispersion_mean=0.03258, shared_over_independent_dispersion_median=0.02622 | 51e8382 ⚠dirty |
| `ca60d52b` | shared_vs_independent_trunk | instance=benchmark, members=5, seed=0 | ensemble_rho_independent=0.3015, ensemble_rho_shared=0.2986, ensemble_sd_ranks_error_independent=-0.04825, ensemble_sd_ranks_error_shared=0.01937, gp_interval_coverage_90=0.8263, gp_sd_ranks_error=0.01471, shared_over_independent_dispersion_mean=0.0307, shared_over_independent_dispersion_median=0.02422 | 935a0bc ⚠dirty |
| `49e5df91` | shared_vs_independent_trunk | instance=benchmark, members=5, seed=0 | ensemble_rho_independent=0.3015, ensemble_rho_shared=0.2986, ensemble_sd_ranks_error_independent=-0.2044, ensemble_sd_ranks_error_shared=0.2483, gp_interval_coverage_90=0.8263, gp_sd_ranks_error=0.1865, shared_over_independent_dispersion_mean=0.0307, shared_over_independent_dispersion_median=0.02422 | 935a0bc ⚠dirty |

### 2.4 — The missing component -- a zero-shot prior, before any encoder work · `thresholds-failed`
- ❌ `zeroshot_feature_margin > 0.05` → observed `0.04272`
- ✅ `gp_margin_over_ridge > 0.05` → observed `0.05308`
- ❌ `spearman_mean_gp >= 0.55` → observed `0.4431`
- Pending: `mpnn_site_features`, `msa_zeroshot`, `predictor_class_control`, `zeroshot_ranker`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `171ce533` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=4, split_seed=4, structure_kernel=False, zeroshot_backbone=esm2 | gp_composite_kernel/mean=0.4901, gp_composite_kernel/median=0.5546, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4218, gp_constant_mean/mean=0.4024, gp_constant_mean/median=0.4094, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.3429, gp_margin_over_ridge=0.05308, gp_zeroshot_mean/mean=0.4431, gp_zeroshot_mean/median=0.4395, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.3691, gp_zeroshot_mean_order/mean=0.4463, gp_zeroshot_mean_order/median=0.4394, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.3666, spearman_mean_gp=0.4431 | 8756104 ⚠dirty |
| `10336dc4` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=3, split_seed=3, structure_kernel=False, zeroshot_backbone=esm2 | gp_composite_kernel/mean=0.4806, gp_composite_kernel/median=0.4985, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4197, gp_constant_mean/mean=0.3879, gp_constant_mean/median=0.34, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.3357, gp_margin_over_ridge=0.03472, gp_zeroshot_mean/mean=0.4247, gp_zeroshot_mean/median=0.3971, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.3594, gp_zeroshot_mean_order/mean=0.4284, gp_zeroshot_mean_order/median=0.3913, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.3588, spearman_mean_gp=0.4247 | 8756104 ⚠dirty |
| `92c94f16` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=2, split_seed=2, structure_kernel=False, zeroshot_backbone=esm2 | gp_composite_kernel/mean=0.4678, gp_composite_kernel/median=0.5188, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4005, gp_constant_mean/mean=0.3954, gp_constant_mean/median=0.4251, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.3378, gp_margin_over_ridge=0.03093, gp_zeroshot_mean/mean=0.4209, gp_zeroshot_mean/median=0.4235, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.3561, gp_zeroshot_mean_order/mean=0.4302, gp_zeroshot_mean_order/median=0.4187, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.36, spearman_mean_gp=0.4209 | 8756104 ⚠dirty |
| `0ac77679` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=1, split_seed=1, structure_kernel=False, zeroshot_backbone=esm2 | gp_composite_kernel/mean=0.4583, gp_composite_kernel/median=0.4807, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.3899, gp_constant_mean/mean=0.3983, gp_constant_mean/median=0.4281, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.3428, gp_margin_over_ridge=0.02132, gp_zeroshot_mean/mean=0.4113, gp_zeroshot_mean/median=0.4158, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.3452, gp_zeroshot_mean_order/mean=0.4156, gp_zeroshot_mean_order/median=0.4202, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.3464, spearman_mean_gp=0.4113 | 8756104 ⚠dirty |
| `9b6ad3ac` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, split_seed=0, structure_kernel=False, zeroshot_backbone=esm2 | gp_composite_kernel/mean=0.4895, gp_composite_kernel/median=0.4368, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4262, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.05369, gp_zeroshot_mean/mean=0.4437, gp_zeroshot_mean/median=0.39, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.3831, gp_zeroshot_mean_order/mean=0.4511, gp_zeroshot_mean_order/median=0.3856, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.3832, spearman_mean_gp=0.4437 | 8756104 ⚠dirty |
| `b1456696` | zeroshot_feature | instance=benchmark, rule=masked-marginals, seed=4, zeroshot=saprot | ridge_count_mean=0.3789, ridge_count_within_order_mean=0.2996, ridge_count_zeroshot_mean=0.4216, ridge_count_zeroshot_within_order_mean=0.3335, zeroshot_feature_margin=0.04272, zeroshot_feature_margin_excluding_top_two=0.005731, zeroshot_feature_margin_median=0.00292, zeroshot_feature_margin_wt_marginals_sensitivity=0.01185, zeroshot_mean/esm2/masked-marginals=0.2489, zeroshot_mean/esm2/wt-marginals=0.3405, zeroshot_mean/saprot/masked-marginals=0.204, zeroshot_mean/saprot/wt-marginals=0.3206 | 8756104 ⚠dirty |
| `4c846f50` | zeroshot_feature | instance=benchmark, rule=masked-marginals, seed=3, zeroshot=saprot | ridge_count_mean=0.3966, ridge_count_within_order_mean=0.2977, ridge_count_zeroshot_mean=0.4404, ridge_count_zeroshot_within_order_mean=0.3291, zeroshot_feature_margin=0.04379, zeroshot_feature_margin_excluding_top_two=-0.0006311, zeroshot_feature_margin_median=-0.003214, zeroshot_feature_margin_wt_marginals_sensitivity=0.03604, zeroshot_mean/esm2/masked-marginals=0.2489, zeroshot_mean/esm2/wt-marginals=0.3405, zeroshot_mean/saprot/masked-marginals=0.204, zeroshot_mean/saprot/wt-marginals=0.3206 | 8756104 ⚠dirty |
| `a31a13db` | zeroshot_feature | instance=benchmark, rule=masked-marginals, seed=2, zeroshot=saprot | ridge_count_mean=0.394, ridge_count_within_order_mean=0.2946, ridge_count_zeroshot_mean=0.4417, ridge_count_zeroshot_within_order_mean=0.3266, zeroshot_feature_margin=0.0477, zeroshot_feature_margin_excluding_top_two=0.009424, zeroshot_feature_margin_median=0.01036, zeroshot_feature_margin_wt_marginals_sensitivity=0.04989, zeroshot_mean/esm2/masked-marginals=0.2489, zeroshot_mean/esm2/wt-marginals=0.3405, zeroshot_mean/saprot/masked-marginals=0.204, zeroshot_mean/saprot/wt-marginals=0.3206 | 8756104 ⚠dirty |
| `3c231ecf` | zeroshot_feature | instance=benchmark, rule=masked-marginals, seed=1, zeroshot=saprot | ridge_count_mean=0.3577, ridge_count_within_order_mean=0.2915, ridge_count_zeroshot_mean=0.4004, ridge_count_zeroshot_within_order_mean=0.319, zeroshot_feature_margin=0.04275, zeroshot_feature_margin_excluding_top_two=0.0001121, zeroshot_feature_margin_median=0.0003007, zeroshot_feature_margin_wt_marginals_sensitivity=0.05031, zeroshot_mean/esm2/masked-marginals=0.2489, zeroshot_mean/esm2/wt-marginals=0.3405, zeroshot_mean/saprot/masked-marginals=0.204, zeroshot_mean/saprot/wt-marginals=0.3206 | 8756104 ⚠dirty |
| `1026056b` | zeroshot_feature | instance=benchmark, rule=masked-marginals, seed=0, zeroshot=saprot | ridge_count_mean=0.3898, ridge_count_within_order_mean=0.3001, ridge_count_zeroshot_mean=0.4444, ridge_count_zeroshot_within_order_mean=0.3515, zeroshot_feature_margin=0.05459, zeroshot_feature_margin_excluding_top_two=-0.0005857, zeroshot_feature_margin_median=0.001988, zeroshot_feature_margin_wt_marginals_sensitivity=0.05762, zeroshot_mean/esm2/masked-marginals=0.2489, zeroshot_mean/esm2/wt-marginals=0.3405, zeroshot_mean/saprot/masked-marginals=0.204, zeroshot_mean/saprot/wt-marginals=0.3206 | 8756104 ⚠dirty |
| `0fe1824b` | zeroshot_feature | instance=benchmark, rule=masked-marginals, seed=0, zeroshot=saprot | ridge_count_mean=0.3898, ridge_count_within_order_mean=0.3001, ridge_count_zeroshot_mean=0.4444, ridge_count_zeroshot_within_order_mean=0.3515, zeroshot_feature_margin=0.05459, zeroshot_feature_margin_excluding_top_two=-0.0005857, zeroshot_feature_margin_median=0.001988, zeroshot_feature_margin_wt_marginals_sensitivity=0.05762, zeroshot_mean/esm2/masked-marginals=0.2489, zeroshot_mean/esm2/wt-marginals=0.3405, zeroshot_mean/saprot/masked-marginals=0.204, zeroshot_mean/saprot/wt-marginals=0.3206 | 8756104 ⚠dirty |
| `3a273955` | h1_verdict_rescored | instance=benchmark, model=gp_zeroshot_mean, rescored=True, seed=4, split_seed=4 | frac_assays_beating_null=0.9091, margin_over_additive_null=0.2101, spearman_mean=0.534, spearman_mean_vs_frozen_regression=0.2331 | 8756104 ⚠dirty |
| `2bec603b` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=4, split_seed=4, structure_kernel=False, zeroshot_backbone=msa-transformer | gp_composite_kernel/mean=0.5735, gp_composite_kernel/median=0.645, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4882, gp_constant_mean/mean=0.4024, gp_constant_mean/median=0.4094, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.3429, gp_margin_over_ridge=0.144, gp_structure_kernel/mean=0.5944, gp_structure_kernel/median=0.6609, gp_structure_kernel/n_positive=11, gp_structure_kernel/within_order_mean=0.5175, gp_zeroshot_mean/mean=0.534, gp_zeroshot_mean/median=0.5896, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4439, gp_zeroshot_mean_order/mean=0.5323, gp_zeroshot_mean_order/median=0.5894, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.4428, spearman_mean_gp=0.534 | 8756104 ⚠dirty |
| `c8a2fe1b` | h1_verdict_rescored | instance=benchmark, model=gp_zeroshot_mean, rescored=True, seed=3, split_seed=3 | frac_assays_beating_null=0.8182, margin_over_additive_null=0.2, spearman_mean=0.5238, spearman_mean_vs_frozen_regression=0.2229 | 8756104 ⚠dirty |
| `d04d34a8` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=3, split_seed=3, structure_kernel=False, zeroshot_backbone=msa-transformer | gp_composite_kernel/mean=0.56, gp_composite_kernel/median=0.6286, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4764, gp_constant_mean/mean=0.3879, gp_constant_mean/median=0.34, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.3357, gp_margin_over_ridge=0.1338, gp_structure_kernel/mean=0.5844, gp_structure_kernel/median=0.6823, gp_structure_kernel/n_positive=11, gp_structure_kernel/within_order_mean=0.5082, gp_zeroshot_mean/mean=0.5238, gp_zeroshot_mean/median=0.5822, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4354, gp_zeroshot_mean_order/mean=0.5229, gp_zeroshot_mean_order/median=0.5817, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.4347, spearman_mean_gp=0.5238 | 8756104 ⚠dirty |
| `72d64ec6` | h1_verdict_rescored | instance=benchmark, model=gp_zeroshot_mean, rescored=True, seed=2, split_seed=2 | frac_assays_beating_null=0.7273, margin_over_additive_null=0.189, spearman_mean=0.5128, spearman_mean_vs_frozen_regression=0.2119 | 8756104 ⚠dirty |
| `6d2be81d` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=2, split_seed=2, structure_kernel=False, zeroshot_backbone=msa-transformer | gp_composite_kernel/mean=0.5496, gp_composite_kernel/median=0.6393, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4657, gp_constant_mean/mean=0.3954, gp_constant_mean/median=0.4251, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.3378, gp_margin_over_ridge=0.1228, gp_structure_kernel/mean=0.5667, gp_structure_kernel/median=0.6154, gp_structure_kernel/n_positive=11, gp_structure_kernel/within_order_mean=0.4857, gp_zeroshot_mean/mean=0.5128, gp_zeroshot_mean/median=0.5965, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4235, gp_zeroshot_mean_order/mean=0.5127, gp_zeroshot_mean_order/median=0.598, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.424, spearman_mean_gp=0.5128 | 8756104 ⚠dirty |
| `1b8cf670` | h1_verdict_rescored | instance=benchmark, model=gp_zeroshot_mean, rescored=True, seed=1, split_seed=1 | frac_assays_beating_null=0.8182, margin_over_additive_null=0.1998, spearman_mean=0.5237, spearman_mean_vs_frozen_regression=0.2228 | 8756104 ⚠dirty |
| `9df90fa0` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=1, split_seed=1, structure_kernel=False, zeroshot_backbone=msa-transformer | gp_composite_kernel/mean=0.5567, gp_composite_kernel/median=0.5994, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4705, gp_constant_mean/mean=0.3983, gp_constant_mean/median=0.4281, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.3428, gp_margin_over_ridge=0.1337, gp_structure_kernel/mean=0.5831, gp_structure_kernel/median=0.6639, gp_structure_kernel/n_positive=11, gp_structure_kernel/within_order_mean=0.5061, gp_zeroshot_mean/mean=0.5237, gp_zeroshot_mean/median=0.5933, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4365, gp_zeroshot_mean_order/mean=0.5225, gp_zeroshot_mean_order/median=0.5927, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.4358, spearman_mean_gp=0.5237 | 8756104 ⚠dirty |
| `173ec840` | h1_verdict_rescored | instance=benchmark, model=gp_zeroshot_mean, rescored=True, seed=0, split_seed=0 | frac_assays_beating_null=0.7273, margin_over_additive_null=0.2008, spearman_mean=0.5247, spearman_mean_vs_frozen_regression=0.2238 | 8756104 ⚠dirty |
| `d810698c` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=msa-transformer | gp_composite_kernel/mean=0.5586, gp_composite_kernel/median=0.6348, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4737, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.1347, gp_structure_kernel/mean=0.5741, gp_structure_kernel/median=0.6037, gp_structure_kernel/n_positive=11, gp_structure_kernel/within_order_mean=0.5003, gp_zeroshot_mean/mean=0.5247, gp_zeroshot_mean/median=0.5965, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4345, gp_zeroshot_mean_order/mean=0.5248, gp_zeroshot_mean_order/median=0.598, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.435, spearman_mean_gp=0.5247 | 8756104 ⚠dirty |
| `0ce0a091` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=msa-transformer | gp_composite_kernel/mean=0.5586, gp_composite_kernel/median=0.6348, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4737, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.1347, gp_structure_kernel/mean=0.5741, gp_structure_kernel/median=0.6037, gp_structure_kernel/n_positive=11, gp_structure_kernel/within_order_mean=0.5003, gp_zeroshot_mean/mean=0.5247, gp_zeroshot_mean/median=0.5965, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4345, gp_zeroshot_mean_order/mean=0.5248, gp_zeroshot_mean_order/median=0.598, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.435, spearman_mean_gp=0.5247 | 8756104 ⚠dirty |
| `2d2e164d` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=msa-transformer | gp_composite_kernel/mean=0.5585, gp_composite_kernel/median=0.6348, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4744, gp_constant_mean/mean=0.3872, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.133, gp_structure_kernel/mean=0.5723, gp_structure_kernel/median=0.5958, gp_structure_kernel/n_positive=11, gp_structure_kernel/within_order_mean=0.4993, gp_zeroshot_mean/mean=0.523, gp_zeroshot_mean/median=0.5965, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4358, gp_zeroshot_mean_order/mean=0.523, gp_zeroshot_mean_order/median=0.598, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.4367, spearman_mean_gp=0.523 | 8756104 ⚠dirty |
| `1ea69ee2` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=msa-transformer | gp_composite_kernel/mean=0.5586, gp_composite_kernel/median=0.6348, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4737, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.1347, gp_structure_kernel/mean=0.5741, gp_structure_kernel/median=0.6037, gp_structure_kernel/n_positive=11, gp_structure_kernel/within_order_mean=0.5003, gp_zeroshot_mean/mean=0.5247, gp_zeroshot_mean/median=0.5965, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4345, gp_zeroshot_mean_order/mean=0.5248, gp_zeroshot_mean_order/median=0.598, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.435, spearman_mean_gp=0.5247 | 8756104 ⚠dirty |
| `abbbe35f` | h1_verdict_rescored | instance=benchmark, model=gp_zeroshot_mean, rescored=True, seed=0 | frac_assays_beating_null=0.7273, margin_over_additive_null=0.2008, spearman_mean=0.5247, spearman_mean_vs_frozen_regression=0.2238 | 40dd639 ⚠dirty |
| `a5712e77` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=msa-transformer | gp_composite_kernel/mean=0.5586, gp_composite_kernel/median=0.6348, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4737, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.1347, gp_structure_kernel/mean=0.5741, gp_structure_kernel/median=0.6037, gp_structure_kernel/n_positive=11, gp_structure_kernel/within_order_mean=0.5003, gp_zeroshot_mean/mean=0.5247, gp_zeroshot_mean/median=0.5965, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4345, gp_zeroshot_mean_order/mean=0.5248, gp_zeroshot_mean_order/median=0.598, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.435, spearman_mean_gp=0.5247 | 40dd639 ⚠dirty |
| `a01ce116` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=eve | gp_composite_kernel/mean=0.5261, gp_composite_kernel/median=0.6046, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4425, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.09844, gp_zeroshot_mean/mean=0.4884, gp_zeroshot_mean/median=0.4598, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.3973, gp_zeroshot_mean_order/mean=0.4849, gp_zeroshot_mean_order/median=0.4582, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.3937, spearman_mean_gp=0.4884 | ecc6de0 ⚠dirty |
| `98f86b73` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=trancepteve | gp_composite_kernel/mean=0.5391, gp_composite_kernel/median=0.6024, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4514, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.116, gp_zeroshot_mean/mean=0.506, gp_zeroshot_mean/median=0.4666, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4131, gp_zeroshot_mean_order/mean=0.5038, gp_zeroshot_mean_order/median=0.4521, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.4106, spearman_mean_gp=0.506 | ecc6de0 ⚠dirty |
| `801789c2` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=msa-transformer | gp_composite_kernel/mean=0.5586, gp_composite_kernel/median=0.6348, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4737, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.1347, gp_zeroshot_mean/mean=0.5247, gp_zeroshot_mean/median=0.5965, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4345, gp_zeroshot_mean_order/mean=0.5248, gp_zeroshot_mean_order/median=0.598, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.435, spearman_mean_gp=0.5247 | ecc6de0 ⚠dirty |
| `6065fcfe` | gp_composite_kernel | embedding_backbone=saprot, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=gemme | gp_composite_kernel/mean=0.549, gp_composite_kernel/median=0.6165, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.464, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.124, gp_zeroshot_mean/mean=0.514, gp_zeroshot_mean/median=0.5661, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.4241, gp_zeroshot_mean_order/mean=0.5115, gp_zeroshot_mean_order/median=0.5655, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.4227, spearman_mean_gp=0.514 | ecc6de0 ⚠dirty |
| `893b2ba8` | matched_assay_literature | backbone=esm2, protocol=literature_random_split, seed=0, zs_backbone=esm2 | emb_aug/n128=0.61, emb_aug/n24=0.4382, emb_aug/n32=0.491, emb_aug/n48=0.5267, emb_aug/n512=0.6785, emb_ridge/n128=0.5448, emb_ridge/n24=0.3505, emb_ridge/n32=0.3492, emb_ridge/n48=0.4386, emb_ridge/n512=0.629, gp_constant/n128=0.6208, gp_constant/n24=0.3951, gp_constant/n32=0.4452, gp_constant/n48=0.5082, gp_constant/n512=0.7284, gp_minus_kermut_n128=0.04918, gp_zeroshot/n128=0.6632, gp_zeroshot/n24=0.5002, gp_zeroshot/n32=0.5391, gp_zeroshot/n48=0.5784, gp_zeroshot/n512=0.7433, ohe/n128=0.3869, ohe/n24=0.1908, ohe/n32=0.2061, ohe/n48=0.2405, ohe/n512=0.6248, ohe_aug/n128=0.561, ohe_aug/n24=0.4535, ohe_aug/n32=0.4501, ohe_aug/n48=0.4673, ohe_aug/n512=0.6978, ohe_control_gap_n128=-0.08614 | d238965 ⚠dirty |
| `9682cd81` | matched_assay_literature | backbone=esm2, protocol=literature_random_split, seed=0, zs_backbone=saprot | emb_aug/n128=0.5788, emb_aug/n24=0.3858, emb_aug/n32=0.431, emb_aug/n48=0.4685, emb_aug/n512=0.6645, emb_ridge/n128=0.5448, emb_ridge/n24=0.3505, emb_ridge/n32=0.3492, emb_ridge/n48=0.4386, emb_ridge/n512=0.629, gp_constant/n128=0.6208, gp_constant/n24=0.3951, gp_constant/n32=0.4452, gp_constant/n48=0.5082, gp_constant/n512=0.7284, gp_minus_kermut_n128=0.03602, gp_zeroshot/n128=0.65, gp_zeroshot/n24=0.4681, gp_zeroshot/n32=0.4956, gp_zeroshot/n48=0.5403, gp_zeroshot/n512=0.7395, ohe/n128=0.3869, ohe/n24=0.1908, ohe/n32=0.2061, ohe/n48=0.2405, ohe/n512=0.6248, ohe_aug/n128=0.5123, ohe_aug/n24=0.3819, ohe_aug/n32=0.3792, ohe_aug/n48=0.3915, ohe_aug/n512=0.6761, ohe_control_gap_n128=-0.08614 | d238965 ⚠dirty |
| `4a37a604` | matched_assay_literature | backbone=saprot, protocol=literature_random_split, seed=0, zs_backbone=esm2 | emb_aug/n128=0.598, emb_aug/n24=0.4293, emb_aug/n32=0.4835, emb_aug/n48=0.5154, emb_aug/n512=0.6743, emb_ridge/n128=0.5495, emb_ridge/n24=0.3943, emb_ridge/n32=0.4039, emb_ridge/n48=0.4543, emb_ridge/n512=0.6395, gp_constant/n128=0.6235, gp_constant/n24=0.453, gp_constant/n32=0.4726, gp_constant/n48=0.5225, gp_constant/n512=0.7278, gp_minus_kermut_n128=0.0371, gp_zeroshot/n128=0.6511, gp_zeroshot/n24=0.4851, gp_zeroshot/n32=0.5298, gp_zeroshot/n48=0.5572, gp_zeroshot/n512=0.744, ohe/n128=0.3869, ohe/n24=0.1908, ohe/n32=0.2061, ohe/n48=0.2405, ohe/n512=0.6248, ohe_aug/n128=0.561, ohe_aug/n24=0.4535, ohe_aug/n32=0.4501, ohe_aug/n48=0.4673, ohe_aug/n512=0.6978, ohe_control_gap_n128=-0.08614 | d238965 ⚠dirty |
| `81d1d517` | matched_assay_literature | backbone=saprot, protocol=literature_random_split, seed=0, zs_backbone=saprot | emb_aug/n128=0.5525, emb_aug/n24=0.3663, emb_aug/n32=0.4071, emb_aug/n48=0.4432, emb_aug/n512=0.6461, emb_ridge/n128=0.5495, emb_ridge/n24=0.3943, emb_ridge/n32=0.4039, emb_ridge/n48=0.4543, emb_ridge/n512=0.6395, gp_constant/n128=0.6235, gp_constant/n24=0.453, gp_constant/n32=0.4726, gp_constant/n48=0.5225, gp_constant/n512=0.7278, gp_minus_kermut_n128=0.01739, gp_zeroshot/n128=0.6314, gp_zeroshot/n24=0.4328, gp_zeroshot/n32=0.4684, gp_zeroshot/n48=0.506, gp_zeroshot/n512=0.7333, ohe/n128=0.3869, ohe/n24=0.1908, ohe/n32=0.2061, ohe/n48=0.2405, ohe/n512=0.6248, ohe_aug/n128=0.5123, ohe_aug/n24=0.3819, ohe_aug/n32=0.3792, ohe_aug/n48=0.3915, ohe_aug/n512=0.6761, ohe_control_gap_n128=-0.08614 | d238965 ⚠dirty |
| `d45cfdd2` | gp_composite_kernel | embedding_backbone=esm2, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=esm2 | gp_composite_kernel/mean=0.4844, gp_composite_kernel/median=0.4183, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4152, gp_constant_mean/mean=0.3064, gp_constant_mean/median=0.3053, gp_constant_mean/n_positive=10, gp_constant_mean/within_order_mean=0.2591, gp_margin_over_ridge=0.02949, gp_zeroshot_mean/mean=0.4195, gp_zeroshot_mean/median=0.3201, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.361, gp_zeroshot_mean_order/mean=0.4191, gp_zeroshot_mean_order/median=0.3261, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.3597, spearman_mean_gp=0.4195 | d238965 ⚠dirty |
| `0b586aa7` | gp_composite_kernel | embedding_backbone=esm2, instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=saprot | gp_composite_kernel/mean=0.4738, gp_composite_kernel/median=0.3987, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4032, gp_constant_mean/mean=0.3064, gp_constant_mean/median=0.3053, gp_constant_mean/n_positive=10, gp_constant_mean/within_order_mean=0.2591, gp_margin_over_ridge=0.01813, gp_zeroshot_mean/mean=0.4081, gp_zeroshot_mean/median=0.3109, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.348, gp_zeroshot_mean_order/mean=0.4083, gp_zeroshot_mean_order/median=0.3167, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.346, spearman_mean_gp=0.4081 | d238965 ⚠dirty |
| `32291673` | h1_verdict_rescored | instance=benchmark, model=gp_zeroshot_mean, rescored=True, seed=0 | frac_assays_beating_null=0.5455, margin_over_additive_null=0.1044, spearman_mean=0.4283, spearman_mean_vs_frozen_regression=0.1274 | 34d4015 ⚠dirty |
| `49c490ef` | matched_assay_literature | backbone=esm2, protocol=literature_random_split, seed=0 | emb_aug/n128=0.61, emb_aug/n24=0.4382, emb_aug/n32=0.491, emb_aug/n48=0.5267, emb_aug/n512=0.6785, emb_ridge/n128=0.5448, emb_ridge/n24=0.3505, emb_ridge/n32=0.3492, emb_ridge/n48=0.4386, emb_ridge/n512=0.629, gp_constant/n128=0.6208, gp_constant/n24=0.3951, gp_constant/n32=0.4452, gp_constant/n48=0.5082, gp_constant/n512=0.7284, gp_minus_kermut_n128=0.04918, gp_zeroshot/n128=0.6632, gp_zeroshot/n24=0.5002, gp_zeroshot/n32=0.5391, gp_zeroshot/n48=0.5784, gp_zeroshot/n512=0.7433, ohe/n128=0.3869, ohe/n24=0.1908, ohe/n32=0.2061, ohe/n48=0.2405, ohe/n512=0.6248, ohe_aug/n128=0.561, ohe_aug/n24=0.4535, ohe_aug/n32=0.4501, ohe_aug/n48=0.4673, ohe_aug/n512=0.6978, ohe_control_gap_n128=-0.08614 | e05bac2 ⚠dirty |
| `ef8cfc86` | matched_assay_literature | backbone=saprot, protocol=literature_random_split, seed=0 | emb_aug/n128=0.5525, emb_aug/n24=0.3663, emb_aug/n32=0.4071, emb_aug/n48=0.4432, emb_aug/n512=0.6461, emb_ridge/n128=0.5495, emb_ridge/n24=0.3943, emb_ridge/n32=0.4039, emb_ridge/n48=0.4543, emb_ridge/n512=0.6395, gp_constant/n128=0.6235, gp_constant/n24=0.453, gp_constant/n32=0.4726, gp_constant/n48=0.5225, gp_constant/n512=0.7278, gp_minus_kermut_n128=0.01739, gp_zeroshot/n128=0.6314, gp_zeroshot/n24=0.4328, gp_zeroshot/n32=0.4684, gp_zeroshot/n48=0.506, gp_zeroshot/n512=0.7333, ohe/n128=0.3869, ohe/n24=0.1908, ohe/n32=0.2061, ohe/n48=0.2405, ohe/n512=0.6248, ohe_aug/n128=0.5123, ohe_aug/n24=0.3819, ohe_aug/n32=0.3792, ohe_aug/n48=0.3915, ohe_aug/n512=0.6761, ohe_control_gap_n128=-0.08614 | d98895e ⚠dirty |
| `81afc340` | gp_composite_kernel | instance=planning, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=saprot | gp_composite_kernel/mean=0.4832, gp_composite_kernel/median=0.4156, gp_composite_kernel/n_positive=7, gp_composite_kernel/within_order_mean=0.4224, gp_constant_mean/mean=0.3598, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=7, gp_constant_mean/within_order_mean=0.3024, gp_zeroshot_mean/mean=0.4102, gp_zeroshot_mean/median=0.3353, gp_zeroshot_mean/n_positive=7, gp_zeroshot_mean/within_order_mean=0.3569, gp_zeroshot_mean_order/mean=0.4224, gp_zeroshot_mean_order/median=0.3433, gp_zeroshot_mean_order/n_positive=7, gp_zeroshot_mean_order/within_order_mean=0.3577, spearman_mean_gp=0.4102 | 8e5bd74 ⚠dirty |
| `d1b874bf` | gp_composite_kernel | instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=saprot | gp_composite_kernel/mean=0.4856, gp_composite_kernel/median=0.4993, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4153, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.04293, gp_zeroshot_mean/mean=0.4329, gp_zeroshot_mean/median=0.4075, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.3654, gp_zeroshot_mean_order/mean=0.438, gp_zeroshot_mean_order/median=0.4087, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.3639, spearman_mean_gp=0.4329 | 2023f24 ⚠dirty |
| `b95406cc` | gp_composite_kernel | instance=benchmark, kernel=rbf_sequence+composite, mean=affine_zeroshot, seed=0, structure_kernel=False, zeroshot_backbone=esm2 | gp_composite_kernel/mean=0.4895, gp_composite_kernel/median=0.4368, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.4262, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.0537, gp_zeroshot_mean/mean=0.4437, gp_zeroshot_mean/median=0.39, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.3831, gp_zeroshot_mean_order/mean=0.4511, gp_zeroshot_mean_order/median=0.3856, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.3832, spearman_mean_gp=0.4437 | 65aa298 ⚠dirty |
| `4996ff43` | gp_composite_kernel | instance=benchmark, kernel=rbf_sequence, mean=affine_zeroshot, seed=0, structure_kernel=False | gp_composite_kernel/mean=0.4788, gp_composite_kernel/median=0.4156, gp_composite_kernel/n_positive=11, gp_composite_kernel/within_order_mean=0.417, gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.03826, gp_zeroshot_mean/mean=0.4283, gp_zeroshot_mean/median=0.3548, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.3715, gp_zeroshot_mean_order/mean=0.4354, gp_zeroshot_mean_order/median=0.3505, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.3704, spearman_mean_gp=0.4283 | 4d41def ⚠dirty |
| `32d574f5` | gp_composite_kernel | instance=planning, kernel=rbf_sequence, mean=affine_zeroshot, seed=0, structure_kernel=False | gp_constant_mean/mean=0.3598, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=7, gp_constant_mean/within_order_mean=0.3024, gp_margin_over_ridge=0.02016, gp_zeroshot_mean/mean=0.4102, gp_zeroshot_mean/median=0.3353, gp_zeroshot_mean/n_positive=7, gp_zeroshot_mean/within_order_mean=0.3569, gp_zeroshot_mean_order/mean=0.4224, gp_zeroshot_mean_order/median=0.3433, gp_zeroshot_mean_order/n_positive=7, gp_zeroshot_mean_order/within_order_mean=0.3577, spearman_mean_gp=0.4102 | 115fe20 ⚠dirty |
| `b88407f3` | zeroshot_feature | instance=benchmark, rule=masked-marginals, seed=0, zeroshot=saprot | ridge_count_mean=0.3898, ridge_count_within_order_mean=0.3001, ridge_count_zeroshot_mean=0.4444, ridge_count_zeroshot_within_order_mean=0.3515, zeroshot_feature_margin=0.05459, zeroshot_feature_margin_excluding_top_two=-0.0005848, zeroshot_feature_margin_median=0.001988, zeroshot_feature_margin_wt_marginals_sensitivity=0.05762, zeroshot_mean/saprot/masked-marginals=0.204, zeroshot_mean/saprot/wt-marginals=0.3206 | 81b4631 ⚠dirty |
| `af251d95` | gp_composite_kernel | instance=benchmark, kernel=rbf_sequence, mean=affine_zeroshot, seed=0, structure_kernel=False | gp_constant_mean/mean=0.375, gp_constant_mean/median=0.3812, gp_constant_mean/n_positive=11, gp_constant_mean/within_order_mean=0.33, gp_margin_over_ridge=0.03826, gp_zeroshot_mean/mean=0.4283, gp_zeroshot_mean/median=0.3548, gp_zeroshot_mean/n_positive=11, gp_zeroshot_mean/within_order_mean=0.3715, gp_zeroshot_mean_order/mean=0.4354, gp_zeroshot_mean_order/median=0.3505, gp_zeroshot_mean_order/n_positive=11, gp_zeroshot_mean_order/within_order_mean=0.3704, spearman_mean_gp=0.4283 | 935a0bc ⚠dirty |
| `0b58077b` | zeroshot_feature | instance=benchmark, rule=masked-marginals, seed=0, zeroshot=saprot | ridge_count_mean=0.3898, ridge_count_zeroshot_mean=0.4444, zeroshot_feature_margin=0.05459, zeroshot_feature_margin_excluding_top_two=-0.0005848, zeroshot_feature_margin_median=0.001988, zeroshot_feature_margin_wt_marginals_sensitivity=0.05762, zeroshot_mean/esm2/masked-marginals=0.2489, zeroshot_mean/esm2/wt-marginals=0.3405, zeroshot_mean/saprot/masked-marginals=0.204, zeroshot_mean/saprot/wt-marginals=0.3206 | 935a0bc ⚠dirty |
| `2b910e8f` | zeroshot_feature | instance=benchmark, rule=masked-marginals, seed=0, zeroshot=saprot | ridge_count_mean=0.3898, ridge_count_zeroshot_mean=0.4444, zeroshot_feature_margin=0.05459, zeroshot_mean/saprot/masked-marginals=0.204, zeroshot_mean/saprot/wt-marginals=0.3206 | 89ca5f8 ⚠dirty |

### 2.5 — Finish the two Step 2.4 experiments that were registered and never run · `thresholds-failed`
- ✅ `msa_prior_margin_over_esm2 > 0.05` → observed `0.09506`
- ❌ `structure_kernel_margin > 0.05` → observed `0.02086`
- ✅ `spearman_mean_gp_complete >= 0.55` → observed `0.5805`
- Pending: `published_bar_check`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `5257b5d5` | msa_zeroshot | instance=benchmark, n_split_seeds=5 | msa_prior_margin_over_esm2=0.09506, msa_prior_margin_over_esm2_sd=0.01162, n_seeds=5, n_seeds_clearing=5 | 9f5757b |
| `b573c927` | h1_verdict_rescored_2 | instance=benchmark, n_split_seeds=5 | n_seeds=5, n_seeds_clearing=5, spearman_mean_gp_complete=0.5805, spearman_mean_gp_complete_sd=0.01057 | 9f5757b |
| `f119e23a` | mpnn_structure_kernel | instance=benchmark, n_split_seeds=5 | n_seeds=5, n_seeds_clearing=0, structure_kernel_margin=0.02086, structure_kernel_margin_sd=0.004635 | 9f5757b |

## Phase 3 — World model B (deterministic)

### 3.1 — Implement World Model B · `complete`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `6c99c0c6` | wm_b_training | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=30, state=residue | epochs=20, inverse_aa_top1=0.9961, inverse_position_top1=1, latent_effective_rank_ratio=0.2192, one_step_vs_identity=0.2118, rank_preserved_vs_input=0.9877, sigreg_stat=0.01574 | 7996831 |
| `c2aef8bc` | wm_b_training | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=10, state=residue | epochs=20, inverse_aa_top1=0.9922, inverse_position_top1=0.9961, latent_effective_rank_ratio=0.1428, one_step_vs_identity=0.1687, rank_preserved_vs_input=0.6435, sigreg_stat=0.03531 | 7996831 |
| `b83190b5` | wm_b_training | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=1, state=residue | epochs=20, inverse_aa_top1=1, inverse_position_top1=1, latent_effective_rank_ratio=0.0625, one_step_vs_identity=0.06892, rank_preserved_vs_input=0.2816, sigreg_stat=0.08064 | 7996831 |
| `9efd7d88` | wm_b_training | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=30, state=residue | epochs=20, inverse_aa_top1=0.9961, inverse_position_top1=0.9961, latent_effective_rank_ratio=0.2319, one_step_vs_identity=0.1909, rank_preserved_vs_input=1.103, sigreg_stat=0.01275 | 7996831 |
| `675525d4` | wm_b_training | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=10, state=residue | epochs=20, inverse_aa_top1=1, inverse_position_top1=1, latent_effective_rank_ratio=0.1656, one_step_vs_identity=0.1677, rank_preserved_vs_input=0.7877, sigreg_stat=0.02313 | 7996831 |
| `e04a9795` | wm_b_training | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=1, state=residue | epochs=20, inverse_aa_top1=1, inverse_position_top1=1, latent_effective_rank_ratio=0.07031, one_step_vs_identity=0.0575, rank_preserved_vs_input=0.3344, sigreg_stat=0.0618 | 7996831 |
| `b57f7a3f` | wm_b_training | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=30, state=residue | epochs=20, inverse_aa_top1=1, inverse_position_top1=1, latent_effective_rank_ratio=0.3259, one_step_vs_identity=0.03317, rank_preserved_vs_input=0.9254, sigreg_stat=0.01294 | 7996831 |
| `23a25d52` | wm_b_training | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=10, state=residue | epochs=20, inverse_aa_top1=1, inverse_position_top1=1, latent_effective_rank_ratio=0.2026, one_step_vs_identity=0.03436, rank_preserved_vs_input=0.5753, sigreg_stat=0.02591 | 7996831 |
| `2bdae4f6` | wm_b_training | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=1, state=residue | epochs=20, inverse_aa_top1=1, inverse_position_top1=1, latent_effective_rank_ratio=0.1538, one_step_vs_identity=0.03406, rank_preserved_vs_input=0.4368, sigreg_stat=0.03422 | 7996831 |
| `59665587` | wm_b_training | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=30, state=residue | epochs=20, inverse_aa_top1=0.9844, inverse_position_top1=1, latent_effective_rank_ratio=0.2093, one_step_vs_identity=0.1968, rank_preserved_vs_input=0.9139, sigreg_stat=0.02042 | 7996831 |
| `a212f991` | wm_b_training | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=10, state=residue | epochs=20, inverse_aa_top1=0.9883, inverse_position_top1=1, latent_effective_rank_ratio=0.1486, one_step_vs_identity=0.1477, rank_preserved_vs_input=0.6491, sigreg_stat=0.01984 | 7996831 |
| `fbae8056` | wm_b_training | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=1, state=residue | epochs=20, inverse_aa_top1=0.9961, inverse_position_top1=1, latent_effective_rank_ratio=0.06238, one_step_vs_identity=0.07164, rank_preserved_vs_input=0.2724, sigreg_stat=0.07475 | 7996831 |
| `20787054` | wm_b_training | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=30, state=residue | epochs=20, inverse_aa_top1=0.9922, inverse_position_top1=1, latent_effective_rank_ratio=0.1899, one_step_vs_identity=0.2144, rank_preserved_vs_input=0.807, sigreg_stat=0.0134 | 7996831 |
| `1be77748` | wm_b_training | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=10, state=residue | epochs=20, inverse_aa_top1=1, inverse_position_top1=1, latent_effective_rank_ratio=0.1585, one_step_vs_identity=0.1749, rank_preserved_vs_input=0.6734, sigreg_stat=0.021 | 7996831 |
| `51b768f4` | wm_b_training | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=1, state=residue | epochs=20, inverse_aa_top1=1, inverse_position_top1=1, latent_effective_rank_ratio=0.05811, one_step_vs_identity=0.06857, rank_preserved_vs_input=0.2469, sigreg_stat=0.06191 | 7996831 |
| `68bea8a5` | wm_b_training | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=30, state=residue | epochs=20, inverse_aa_top1=1, inverse_position_top1=0.9961, latent_effective_rank_ratio=0.6155, one_step_vs_identity=0.2291, rank_preserved_vs_input=2.373, sigreg_stat=0.003242 | 7996831 |
| `26f516d0` | wm_b_training | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=10, state=residue | epochs=20, inverse_aa_top1=0.9961, inverse_position_top1=1, latent_effective_rank_ratio=0.2257, one_step_vs_identity=0.2342, rank_preserved_vs_input=0.87, sigreg_stat=0.01305 | 7996831 |
| `73b10882` | wm_b_training | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=1, state=residue | epochs=20, inverse_aa_top1=0.9883, inverse_position_top1=1, latent_effective_rank_ratio=0.1173, one_step_vs_identity=0.2686, rank_preserved_vs_input=0.4521, sigreg_stat=0.04193 | 7996831 |

### 3.2 — Collapse monitoring **[GATE]** · `blocked`
- Verdict: **rescope** (2026-12-01T07:21:27+00:00) The SIGReg weight sweep (90 cells, 6 assays, 5 arms, 3 seeds, all on --latent-norm) answers Step 3.2, and the answer is neither of the two the project expected. CONTROL FIRST, as the plan required: lambda=1 at three seeds reads 0.3375 / 0.2419 / 0.0929 against the 2026-11-29 single-seed 0.354 / 0.279 / 0.089, so the curve is about lambda and nothing else moved. MECHANISM: SIGReg was OUTVOTED, not inert -- spearman(lambda, rank) = +1.000, rank moves 0.8746 across the sweep which is 244 seed sd, and SIGReg's own statistic falls monotonically (spearman -1.000). The registered weight of 1.0 was roughly 30x too small, so Phase 3's collapse was a HYPERPARAMETER failure, not an architectural one. MY PRE-REGISTERED PREDICTION WAS WRONG: the driver predicted the frontier would not pass through the corner where both clauses hold, and at lambda=30 all four registered clauses PASS 3/3 (rank mean 1.2121, rank min 0.7931, one_step mean 0.1801, one_step max 0.2551). WHY THIS IS NOT 'go' ANYWAY: rank_preserved_vs_input is latent effective rank over input effective rank, so 1.0 means the latent carries exactly what it was given. At lambda=30 the mean is 1.2121 and two assays exceed 1.0 -- CAPSD at 2.5668 and Q6WV12 at 1.1006. A latent cannot preserve 2.57x what it was given. Above 1.0 the clause is satisfied by overshoot rather than by preservation, so the pass does not certify what the gate was written to certify. RESEARCH_PLAN.md already records the same pathology from the other direction, where pooling inflated the ratio by collapsing its denominator. The honest reading is therefore: the gate is ANSWERABLE and the registered weight was wrong, and the metric that answers it stops meaning what it was written to mean exactly where it starts passing. Not no-go, because the frontier does pass through; not go, because a clause satisfied at 2.57x certifies nothing. SCOPE: this does not touch H2/H3/H4, which were measured on the GP surrogate and not on World Model B's latent, so results/claim.md's claim is unchanged. It does un-block Steps 3.3 and 3.4, which were never run because this gate failed -- new GPU work and a cost decision for the user. Detail: results/sigreg_sweep.md.
- ❌ `latent_effective_rank_ratio >= 0.5` → observed `0.005214`
- ❌ `rank_preserved_vs_input >= 0.7 [mean]` → observed `0.1049`
- ❌ `rank_preserved_vs_input >= 0.5 [min]` → observed `0.01506`
- ❌ `one_step_vs_identity <= 0.25 [mean]` → observed `1.352`
- ❌ `one_step_vs_identity <= 0.5 [max]` → observed `14.05`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `3960886d` | inverse_recovery_during_training | scope=6 planning assays x 3 seeds, 20 epochs, source=results/residue_gate, state=residue | aa_top1_final_mean=0.7537, aa_top1_final_min=0.07812, position_top1_final_mean=0.9484, position_top1_final_min=0.6914 | 0682251 |
| `fba03662` | sigreg_stat | scope=6 planning assays x 3 seeds, 20 epochs, source=results/residue_gate, state=residue | n_assays_sigreg_rising=5, n_assays_sigreg_rising_pooled=1, sigreg_delta_mean=0.1952, sigreg_delta_mean_pooled=-0.02335, sigreg_stat_final=0.3094, sigreg_stat_first=0.1141, spearman_sigreg_delta_vs_rank_delta=-0.9429 | 0682251 |
| `28c15d90` | inverse_recovery_during_training | scope=6 planning assays x 3 seeds, 20 epochs, source=results/residue_gate, state=residue | aa_top1_final_mean=0.7537, aa_top1_final_min=0.07812, position_top1_final_mean=0.9484, position_top1_final_min=0.6914 | 5f1e303 |
| `fa00de8e` | sigreg_stat | scope=6 planning assays x 3 seeds, 20 epochs, source=results/residue_gate, state=residue | n_assays_sigreg_rising=5, sigreg_delta_mean=0.1952, sigreg_stat_final=0.3094, sigreg_stat_first=0.1141, spearman_sigreg_delta_vs_rank_delta=-0.9429 | 5f1e303 |
| `19a6021f` | latent_rank | assay=Q8WTC7_9CNID_Somermeyer_2022, instance=planning, model=world_model_B, replication=step_7.2, seed=2, state=residue | con=0, dyn=7750, dynamics_weight=1, epoch=19, identity_baseline_mse=1.318e+07, input_effective_rank=56.84, inv=0.9508, inverse_aa_top1=0.2344, inverse_position_top1=1, latent_dim=256, latent_effective_rank=1.335, latent_effective_rank_ratio=0.005214, latent_std=233.6, one_step_mse=5.575e+06, one_step_normalised=0.2048, one_step_vs_identity=0.4229, rank_preserved_vs_input=0.02348, rec=0, rew=0.9872, sig=0.4867, sigreg_stat=0.4925, tok=0 | fe34378 |
| `bb0f112c` | latent_rank | assay=Q8WTC7_9CNID_Somermeyer_2022, instance=planning, model=world_model_B, replication=step_7.2, seed=1, state=residue | con=0, dyn=737.3, dynamics_weight=1, epoch=19, identity_baseline_mse=1.51e+07, input_effective_rank=56.81, inv=0.2718, inverse_aa_top1=0.6875, inverse_position_top1=1, latent_dim=256, latent_effective_rank=1.289, latent_effective_rank_ratio=0.005037, latent_std=205.6, one_step_mse=4.967e+05, one_step_normalised=0.01458, one_step_vs_identity=0.0329, rank_preserved_vs_input=0.0227, rec=0, rew=0.9861, sig=0.3931, sigreg_stat=0.4359, tok=0 | fe34378 |
| `323c16ec` | latent_rank | assay=Q8WTC7_9CNID_Somermeyer_2022, instance=planning, model=world_model_B, replication=step_7.2, seed=0, state=residue | con=0, dyn=2358, dynamics_weight=1, epoch=19, identity_baseline_mse=1.164e+06, input_effective_rank=56.81, inv=0.8484, inverse_aa_top1=0.6914, inverse_position_top1=0.9961, latent_dim=256, latent_effective_rank=1.885, latent_effective_rank_ratio=0.007363, latent_std=93.97, one_step_mse=1.366e+05, one_step_normalised=0.0556, one_step_vs_identity=0.1173, rank_preserved_vs_input=0.03318, rec=0, rew=0.9849, sig=0.4464, sigreg_stat=0.345, tok=0 | fe34378 |
| `0f1426a0` | latent_rank | assay=Q6WV12_9MAXI_Somermeyer_2022, instance=planning, model=world_model_B, replication=step_7.2, seed=2, state=residue | con=0, dyn=115.3, dynamics_weight=1, epoch=19, identity_baseline_mse=1.736e+06, input_effective_rank=54, inv=0.02765, inverse_aa_top1=0.9844, inverse_position_top1=1, latent_dim=256, latent_effective_rank=3.123, latent_effective_rank_ratio=0.0122, latent_std=73.5, one_step_mse=2.705e+04, one_step_normalised=0.007081, one_step_vs_identity=0.01559, rank_preserved_vs_input=0.05784, rec=0, rew=0.9988, sig=0.454, sigreg_stat=0.4118, tok=0 | fe34378 |
| `4a8f2e99` | latent_rank | assay=Q6WV12_9MAXI_Somermeyer_2022, instance=planning, model=world_model_B, replication=step_7.2, seed=1, state=residue | con=0, dyn=449.4, dynamics_weight=1, epoch=19, identity_baseline_mse=6.211e+05, input_effective_rank=53.86, inv=0.1623, inverse_aa_top1=0.9453, inverse_position_top1=1, latent_dim=256, latent_effective_rank=5.1, latent_effective_rank_ratio=0.01992, latent_std=43.16, one_step_mse=3.062e+04, one_step_normalised=0.02372, one_step_vs_identity=0.0493, rank_preserved_vs_input=0.09469, rec=0, rew=0.9983, sig=0.3089, sigreg_stat=0.2352, tok=0 | fe34378 |
| `9306a044` | latent_rank | assay=Q6WV12_9MAXI_Somermeyer_2022, instance=planning, model=world_model_B, replication=step_7.2, seed=0, state=residue | con=0, dyn=146.4, dynamics_weight=1, epoch=19, identity_baseline_mse=1.942e+06, input_effective_rank=53.83, inv=0.0259, inverse_aa_top1=0.9961, inverse_position_top1=1, latent_dim=256, latent_effective_rank=3.692, latent_effective_rank_ratio=0.01442, latent_std=38.41, one_step_mse=2.123e+05, one_step_normalised=0.05248, one_step_vs_identity=0.1093, rank_preserved_vs_input=0.0686, rec=0, rew=0.9943, sig=0.2763, sigreg_stat=0.2927, tok=0 | fe34378 |
| `b3f39256` | latent_rank | assay=PHOT_CHLRE_Chen_2023, instance=planning, model=world_model_B, replication=step_7.2, seed=2, state=residue | con=0, dyn=1064, dynamics_weight=1, epoch=19, identity_baseline_mse=6.806e+06, input_effective_rank=90.71, inv=0.029, inverse_aa_top1=0.9805, inverse_position_top1=1, latent_dim=256, latent_effective_rank=10.53, latent_effective_rank_ratio=0.04113, latent_std=181.7, one_step_mse=1.491e+05, one_step_normalised=0.005014, one_step_vs_identity=0.0219, rank_preserved_vs_input=0.1161, rec=0, rew=0.2646, sig=0.1047, sigreg_stat=0.09734, tok=0 | fe34378 |
| `54ad0bac` | latent_rank | assay=PHOT_CHLRE_Chen_2023, instance=planning, model=world_model_B, replication=step_7.2, seed=1, state=residue | con=0, dyn=821.7, dynamics_weight=1, epoch=19, identity_baseline_mse=6.502e+06, input_effective_rank=89.86, inv=0.01733, inverse_aa_top1=0.9844, inverse_position_top1=1, latent_dim=256, latent_effective_rank=14.93, latent_effective_rank_ratio=0.05832, latent_std=155.9, one_step_mse=9.97e+04, one_step_normalised=0.004072, one_step_vs_identity=0.01533, rank_preserved_vs_input=0.1661, rec=0, rew=0.2125, sig=0.08402, sigreg_stat=0.07604, tok=0 | fe34378 |
| `73737fe3` | latent_rank | assay=PHOT_CHLRE_Chen_2023, instance=planning, model=world_model_B, replication=step_7.2, seed=0, state=residue | con=0, dyn=525, dynamics_weight=1, epoch=19, identity_baseline_mse=4.149e+06, input_effective_rank=90.15, inv=0.02523, inverse_aa_top1=1, inverse_position_top1=1, latent_dim=256, latent_effective_rank=16.42, latent_effective_rank_ratio=0.06414, latent_std=124.9, one_step_mse=7.001e+04, one_step_normalised=0.004056, one_step_vs_identity=0.01688, rank_preserved_vs_input=0.1821, rec=0, rew=0.2802, sig=0.06895, sigreg_stat=0.06929, tok=0 | fe34378 |
| `e184d408` | latent_rank | assay=GFP_AEQVI_Sarkisyan_2016, instance=planning, model=world_model_B, replication=step_7.2, seed=2, state=residue | con=0, dyn=262.4, dynamics_weight=1, epoch=19, identity_baseline_mse=4.622e+06, input_effective_rank=58.7, inv=0.1112, inverse_aa_top1=0.9805, inverse_position_top1=1, latent_dim=256, latent_effective_rank=4.393, latent_effective_rank_ratio=0.01716, latent_std=100.3, one_step_mse=7.381e+04, one_step_normalised=0.007566, one_step_vs_identity=0.01597, rank_preserved_vs_input=0.07483, rec=0, rew=0.9436, sig=0.226, sigreg_stat=0.2809, tok=0 | fe34378 |
| `42908510` | latent_rank | assay=GFP_AEQVI_Sarkisyan_2016, instance=planning, model=world_model_B, replication=step_7.2, seed=1, state=residue | con=0, dyn=81.67, dynamics_weight=1, epoch=19, identity_baseline_mse=9.156e+05, input_effective_rank=58.9, inv=0.08118, inverse_aa_top1=0.9648, inverse_position_top1=1, latent_dim=256, latent_effective_rank=4.882, latent_effective_rank_ratio=0.01907, latent_std=51.32, one_step_mse=2.407e+04, one_step_normalised=0.01116, one_step_vs_identity=0.02629, rank_preserved_vs_input=0.08289, rec=0, rew=0.9518, sig=0.1984, sigreg_stat=0.2052, tok=0 | fe34378 |
| `a7829eb5` | latent_rank | assay=GFP_AEQVI_Sarkisyan_2016, instance=planning, model=world_model_B, replication=step_7.2, seed=0, state=residue | con=0, dyn=57.53, dynamics_weight=1, epoch=19, identity_baseline_mse=1.483e+06, input_effective_rank=58.62, inv=0.05311, inverse_aa_top1=0.9844, inverse_position_top1=1, latent_dim=256, latent_effective_rank=3.089, latent_effective_rank_ratio=0.01207, latent_std=64.2, one_step_mse=1.686e+04, one_step_normalised=0.005056, one_step_vs_identity=0.01137, rank_preserved_vs_input=0.0527, rec=0, rew=0.9463, sig=0.2845, sigreg_stat=0.2979, tok=0 | fe34378 |
| `63d1abdc` | latent_rank | assay=D7PM05_CLYGR_Somermeyer_2022, instance=planning, model=world_model_B, replication=step_7.2, seed=2, state=residue | con=0, dyn=49.41, dynamics_weight=1, epoch=19, identity_baseline_mse=6.251e+05, input_effective_rank=60.13, inv=0.1407, inverse_aa_top1=0.9414, inverse_position_top1=1, latent_dim=256, latent_effective_rank=2.513, latent_effective_rank_ratio=0.009816, latent_std=41.9, one_step_mse=1.228e+04, one_step_normalised=0.009739, one_step_vs_identity=0.01964, rank_preserved_vs_input=0.04179, rec=0, rew=0.9795, sig=0.3478, sigreg_stat=0.3282, tok=0 | fe34378 |
| `5335989c` | latent_rank | assay=D7PM05_CLYGR_Somermeyer_2022, instance=planning, model=world_model_B, replication=step_7.2, seed=1, state=residue | con=0, dyn=1.055, dynamics_weight=1, epoch=19, identity_baseline_mse=3.148e+04, input_effective_rank=60.12, inv=0.006405, inverse_aa_top1=1, inverse_position_top1=1, latent_dim=256, latent_effective_rank=8.001, latent_effective_rank_ratio=0.03125, latent_std=7.609, one_step_mse=248.9, one_step_normalised=0.00395, one_step_vs_identity=0.007907, rank_preserved_vs_input=0.1331, rec=0, rew=0.9749, sig=0.1515, sigreg_stat=0.1637, tok=0 | fe34378 |
| `0dfaff0b` | latent_rank | assay=D7PM05_CLYGR_Somermeyer_2022, instance=planning, model=world_model_B, replication=step_7.2, seed=0, state=residue | con=0, dyn=13.07, dynamics_weight=1, epoch=19, identity_baseline_mse=2.527e+05, input_effective_rank=60.24, inv=0.0577, inverse_aa_top1=0.957, inverse_position_top1=1, latent_dim=256, latent_effective_rank=2.141, latent_effective_rank_ratio=0.008363, latent_std=23.21, one_step_mse=7135, one_step_normalised=0.01328, one_step_vs_identity=0.02823, rank_preserved_vs_input=0.03554, rec=0, rew=0.978, sig=0.3338, sigreg_stat=0.4043, tok=0 | fe34378 |
| `15331480` | latent_rank | assay=CAPSD_AAV2S_Sinai_2021, instance=planning, model=world_model_B, replication=step_7.2, seed=2, state=residue | con=0, dyn=5.205e+10, dynamics_weight=1, epoch=19, identity_baseline_mse=4.19e+13, input_effective_rank=66.03, inv=9304, inverse_aa_top1=0.05469, inverse_position_top1=0.8281, latent_dim=256, latent_effective_rank=1.001, latent_effective_rank_ratio=0.003912, latent_std=3.298e+05, one_step_mse=4.19e+13, one_step_normalised=0.3018, one_step_vs_identity=1, rank_preserved_vs_input=0.01517, rec=0, rew=9108, sig=0.4935, sigreg_stat=0.4683, tok=0 | fe34378 |
| `e1b6c52a` | latent_rank | assay=CAPSD_AAV2S_Sinai_2021, instance=planning, model=world_model_B, replication=step_7.2, seed=1, state=residue | con=0, dyn=4.037e+10, dynamics_weight=1, epoch=19, identity_baseline_mse=3.021e+13, input_effective_rank=65.55, inv=1.158e+04, inverse_aa_top1=0.1133, inverse_position_top1=0.6406, latent_dim=256, latent_effective_rank=1.002, latent_effective_rank_ratio=0.003913, latent_std=2.971e+05, one_step_mse=3.021e+13, one_step_normalised=0.3496, one_step_vs_identity=1, rank_preserved_vs_input=0.01528, rec=0, rew=1.154, sig=0.5739, sigreg_stat=0.6204, tok=0 | fe34378 |
| `44143f65` | latent_rank | assay=CAPSD_AAV2S_Sinai_2021, instance=planning, model=world_model_B, replication=step_7.2, seed=0, state=residue | con=0, dyn=2.43e+10, dynamics_weight=1, epoch=19, identity_baseline_mse=1.781e+13, input_effective_rank=66.42, inv=132.2, inverse_aa_top1=0.06641, inverse_position_top1=0.6055, latent_dim=256, latent_effective_rank=1, latent_effective_rank_ratio=0.003907, latent_std=6.728e+05, one_step_mse=1.781e+13, one_step_normalised=0.2957, one_step_vs_identity=1, rank_preserved_vs_input=0.01506, rec=0, rew=1.025, sig=0.4346, sigreg_stat=0.3438, tok=0 | fe34378 |
| `f4ece9c8` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0, state=residue | input_effective_rank=57.57, inverse_aa_top1=0.6, inverse_position_top1=1, latent_effective_rank_ratio=0.14, max_one_step_vs_identity=9.456, min_rank_preserved_vs_input=0.1556, min_rank_ratio=0.14, one_step_normalised=3.642, one_step_vs_identity=9.456, rank_preserved_vs_input=0.1556, sigreg_stat=0.09934 | 31fb765 ⚠dirty |
| `483ab223` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0, state=residue | input_effective_rank=57.57, inverse_aa_top1=0.6, inverse_position_top1=1, latent_effective_rank_ratio=0.06629, max_one_step_vs_identity=3.11, min_rank_preserved_vs_input=0.07369, min_rank_ratio=0.06629, one_step_normalised=1.271, one_step_vs_identity=3.11, rank_preserved_vs_input=0.07369, sigreg_stat=0.1762 | 31fb765 ⚠dirty |
| `cc277357` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0, state=residue | input_effective_rank=57.57, inverse_aa_top1=0.6, inverse_position_top1=1, latent_effective_rank_ratio=0.153, max_one_step_vs_identity=0.2722, min_rank_preserved_vs_input=0.1701, min_rank_ratio=0.153, one_step_normalised=0.1069, one_step_vs_identity=0.2722, rank_preserved_vs_input=0.1701, sigreg_stat=0.09607 | 31fb765 ⚠dirty |
| `f18e538d` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0, state=residue | input_effective_rank=57.57, inverse_aa_top1=0.6, inverse_position_top1=1, latent_effective_rank_ratio=0.157, max_one_step_vs_identity=3.209, min_rank_preserved_vs_input=0.1746, min_rank_ratio=0.157, one_step_normalised=1.24, one_step_vs_identity=3.209, rank_preserved_vs_input=0.1746, sigreg_stat=0.1338 | 31fb765 ⚠dirty |
| `70e94c15` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0, state=residue | input_effective_rank=57.57, inverse_aa_top1=0.6, inverse_position_top1=0.9333, latent_effective_rank_ratio=0.07704, max_one_step_vs_identity=1.1, min_rank_preserved_vs_input=0.08564, min_rank_ratio=0.07704, one_step_normalised=0.4585, one_step_vs_identity=1.1, rank_preserved_vs_input=0.08564, sigreg_stat=0.2494 | 31fb765 ⚠dirty |
| `c2857be3` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0, state=residue | input_effective_rank=57.57, inverse_aa_top1=0.8, inverse_position_top1=1, latent_effective_rank_ratio=0.1365, max_one_step_vs_identity=0.2523, min_rank_preserved_vs_input=0.1517, min_rank_ratio=0.1365, one_step_normalised=0.04729, one_step_vs_identity=0.2523, rank_preserved_vs_input=0.1517, sigreg_stat=0.1378 | 31fb765 ⚠dirty |
| `93e03e4a` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0, state=residue | input_effective_rank=57.57, inverse_aa_top1=0.6, inverse_position_top1=1, latent_effective_rank_ratio=0.1306, max_one_step_vs_identity=14.05, min_rank_preserved_vs_input=0.1452, min_rank_ratio=0.1306, one_step_normalised=5.545, one_step_vs_identity=14.05, rank_preserved_vs_input=0.1452, sigreg_stat=0.1524 | 31fb765 ⚠dirty |
| `444c4f04` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0, state=residue | input_effective_rank=57.57, inverse_aa_top1=0.6, inverse_position_top1=1, latent_effective_rank_ratio=0.1304, max_one_step_vs_identity=1.831, min_rank_preserved_vs_input=0.145, min_rank_ratio=0.1304, one_step_normalised=0.7323, one_step_vs_identity=1.831, rank_preserved_vs_input=0.145, sigreg_stat=0.1503 | 31fb765 ⚠dirty |
| `d9209694` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0, state=residue | input_effective_rank=57.57, inverse_aa_top1=0.6, inverse_position_top1=1, latent_effective_rank_ratio=0.1314, max_one_step_vs_identity=1.401, min_rank_preserved_vs_input=0.146, min_rank_ratio=0.1314, one_step_normalised=0.5582, one_step_vs_identity=1.401, rank_preserved_vs_input=0.146, sigreg_stat=0.1479 | 31fb765 ⚠dirty |
| `25bcb6ac` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0, state=residue | input_effective_rank=57.57, inverse_aa_top1=0.6, inverse_position_top1=0.6667, latent_effective_rank_ratio=0.01509, min_rank_preserved_vs_input=0.06711, min_rank_ratio=0.01509, one_step_normalised=0.4241, one_step_vs_identity=1.655, rank_preserved_vs_input=0.06711, sigreg_stat=0.2429 | 76cd036 ⚠dirty |
| `f4b3cf3b` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0, state=residue | input_effective_rank=57.57, inverse_aa_top1=0.6, inverse_position_top1=0.6, latent_effective_rank_ratio=0.01096, min_rank_preserved_vs_input=0.04873, min_rank_ratio=0.01096, one_step_normalised=0.3451, one_step_vs_identity=1.387, rank_preserved_vs_input=0.04873, sigreg_stat=0.2992 | 4112264 ⚠dirty |
| `2d1584f2` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0 | input_effective_rank=14.38, inverse_aa_top1=0.8047, inverse_position_top1=0.6655, latent_effective_rank_ratio=0.02221, min_rank_ratio=0.0187, one_step_normalised=0.04885, one_step_vs_identity=0.1301, rank_preserved_vs_input=0.5531, sigreg_stat=0.1434 | a864949 ⚠dirty |
| `84000ca0` | latent_rank | ema=False, instance=planning, model=world_model_B, seed=0 | inverse_aa_top1=0.7934, inverse_position_top1=0.655, latent_effective_rank_ratio=0.02276, min_rank_ratio=0.0185, one_step_normalised=0.05629, one_step_vs_identity=0.1488, sigreg_stat=0.1478 | a864949 ⚠dirty |

### 3.3 — One-step accuracy · `complete`
- Verdict: **go** (2026-12-01T14:50:21+00:00) 18 cells (lambda in {1,10,30} x 6 planning assays, seed 0, --latent-norm, 20 epochs) answer Step 3.3 at every weight the Step 3.2 sweep put in play, not only at the lambda=1 the collapse gate has since shown to be ~30x too small. BOTH HALVES PASS AT ALL THREE WEIGHTS. Latent half: one_step_vs_identity mean 0.0913 / 0.1519 / 0.1783 at lambda 1 / 10 / 30, max 0.2517 / 0.2263 / 0.2242, against the registered clauses mean<=0.25 and max<=0.50. Reward half -- the half this step's own rationale calls what actually matters for planning, and which no previous run measured -- does NOT degrade: mean reward_corr_predicted_vs_true 0.9876 / 0.9859 / 0.9877, and mean reward_vs_identity IMPROVES with weight, 0.2843 / 0.3012 / 0.2448. PRE-REGISTERED PREDICTION P2 WAS WRONG: it predicted reward correlation would fall below the whole lambda=1 band on at least 4 of 6 assays at lambda=30; it fell on 1 (Q8WTC7, 0.9757 vs band floor 0.9808). P5 WAS ALSO WRONG, which was registered in advance as the better outcome: lambda=10 gives readable rank preservation (0.6852, every per-assay figure under 1.0, max 0.7515) AND reward accuracy indistinguishable from lambda=1. CONSEQUENCE FOR STEP 3.2: its rescope narrows to the single reason that survives -- rank_preserved_vs_input is unbounded above and so cannot certify ABSENCE of collapse. The second possible reason, that rank is bought at an unmeasured cost in rollout, is now measured and is not there. CONTROL: lambda=1 is an in-pass arm, not the 2026-11-28 figures, because two of those numbers drifted materially across rentals on identical settings. SCOPE: does not touch H2/H3/H4, measured on the GP surrogate. Detail: results/rollout_B.md.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `b886f50b` | reward_through_predicted | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=30 | reward_corr_predicted_vs_true=0.9757, reward_corr_vs_measured_through_predicted=0.3259, reward_corr_vs_measured_through_true=0.3311, reward_mae_through_predicted=0.01358, reward_vs_identity=0.2816 | ba4b637 |
| `7b943c92` | latent_one_step_error | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=30 | identity_latent_mse=876.3, latent_mse=178.1, latent_vs_identity=0.2033, n=2048 | ba4b637 |
| `fdffb5c8` | reward_through_predicted | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=10 | reward_corr_predicted_vs_true=0.9665, reward_corr_vs_measured_through_predicted=0.3996, reward_corr_vs_measured_through_true=0.4089, reward_mae_through_predicted=0.0056, reward_vs_identity=0.2852 | ba4b637 |
| `c38e59d9` | latent_one_step_error | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=10 | identity_latent_mse=1211, latent_mse=192.2, latent_vs_identity=0.1587, n=2048 | ba4b637 |
| `6e3db386` | reward_through_predicted | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=1 | reward_corr_predicted_vs_true=0.9808, reward_corr_vs_measured_through_predicted=0.6095, reward_corr_vs_measured_through_true=0.6074, reward_mae_through_predicted=0.06029, reward_vs_identity=0.3612 | ba4b637 |
| `731ae84c` | latent_one_step_error | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=1 | identity_latent_mse=2107, latent_mse=132.5, latent_vs_identity=0.06289, n=2048 | ba4b637 |
| `0c5aef04` | reward_through_predicted | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=30 | reward_corr_predicted_vs_true=0.9872, reward_corr_vs_measured_through_predicted=0.8484, reward_corr_vs_measured_through_true=0.8542, reward_mae_through_predicted=0.09618, reward_vs_identity=0.2886 | ba4b637 |
| `502e3ac9` | latent_one_step_error | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=30 | identity_latent_mse=866.9, latent_mse=170.9, latent_vs_identity=0.1972, n=2048 | ba4b637 |
| `a190a873` | reward_through_predicted | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=10 | reward_corr_predicted_vs_true=0.9862, reward_corr_vs_measured_through_predicted=0.882, reward_corr_vs_measured_through_true=0.8873, reward_mae_through_predicted=0.139, reward_vs_identity=0.415 | ba4b637 |
| `6dfbc112` | latent_one_step_error | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=10 | identity_latent_mse=614.4, latent_mse=102.3, latent_vs_identity=0.1666, n=2048 | ba4b637 |
| `24c88e40` | reward_through_predicted | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=1 | reward_corr_predicted_vs_true=0.9885, reward_corr_vs_measured_through_predicted=0.9006, reward_corr_vs_measured_through_true=0.9058, reward_mae_through_predicted=0.09618, reward_vs_identity=0.2807 | ba4b637 |
| `a6c442e3` | latent_one_step_error | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=1 | identity_latent_mse=1863, latent_mse=107.3, latent_vs_identity=0.0576, n=2048 | ba4b637 |
| `242d0039` | reward_through_predicted | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=30 | reward_corr_predicted_vs_true=0.9985, reward_corr_vs_measured_through_predicted=0.9625, reward_corr_vs_measured_through_true=0.9641, reward_mae_through_predicted=0.04408, reward_vs_identity=0.1142 | ba4b637 |
| `30ba10f8` | latent_one_step_error | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=30 | identity_latent_mse=810.6, latent_mse=27.09, latent_vs_identity=0.03342, n=4096 | ba4b637 |
| `e56a8cbb` | reward_through_predicted | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=10 | reward_corr_predicted_vs_true=0.9982, reward_corr_vs_measured_through_predicted=0.9612, reward_corr_vs_measured_through_true=0.964, reward_mae_through_predicted=0.0461, reward_vs_identity=0.1226 | ba4b637 |
| `e6fe6ec9` | latent_one_step_error | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=10 | identity_latent_mse=2583, latent_mse=85.69, latent_vs_identity=0.03318, n=4096 | ba4b637 |
| `c177eca8` | reward_through_predicted | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=1 | reward_corr_predicted_vs_true=0.9977, reward_corr_vs_measured_through_predicted=0.9602, reward_corr_vs_measured_through_true=0.9634, reward_mae_through_predicted=0.04999, reward_vs_identity=0.1346 | ba4b637 |
| `7b51495c` | latent_one_step_error | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=1 | identity_latent_mse=4001, latent_mse=139.8, latent_vs_identity=0.03493, n=4096 | ba4b637 |
| `b537db8f` | reward_through_predicted | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=30 | reward_corr_predicted_vs_true=0.9919, reward_corr_vs_measured_through_predicted=0.622, reward_corr_vs_measured_through_true=0.6262, reward_mae_through_predicted=0.02858, reward_vs_identity=0.252 | ba4b637 |
| `e7584a44` | latent_one_step_error | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=30 | identity_latent_mse=863.3, latent_mse=170.5, latent_vs_identity=0.1976, n=2048 | ba4b637 |
| `04a369e0` | reward_through_predicted | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=10 | reward_corr_predicted_vs_true=0.987, reward_corr_vs_measured_through_predicted=0.6439, reward_corr_vs_measured_through_true=0.6502, reward_mae_through_predicted=0.08314, reward_vs_identity=0.3302 | ba4b637 |
| `f2d5b238` | latent_one_step_error | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=10 | identity_latent_mse=664.5, latent_mse=101, latent_vs_identity=0.152, n=2048 | ba4b637 |
| `39e3d39d` | reward_through_predicted | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=1 | reward_corr_predicted_vs_true=0.9872, reward_corr_vs_measured_through_predicted=0.6804, reward_corr_vs_measured_through_true=0.6789, reward_mae_through_predicted=0.07593, reward_vs_identity=0.3203 | ba4b637 |
| `a8aaa744` | latent_one_step_error | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=1 | identity_latent_mse=1244, latent_mse=89.31, latent_vs_identity=0.0718, n=2048 | ba4b637 |
| `eaebe30a` | reward_through_predicted | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=30 | reward_corr_predicted_vs_true=0.9823, reward_corr_vs_measured_through_predicted=0.3016, reward_corr_vs_measured_through_true=0.295, reward_mae_through_predicted=0.02433, reward_vs_identity=0.2561 | ba4b637 |
| `b18b3253` | latent_one_step_error | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=30 | identity_latent_mse=344.8, latent_mse=73.94, latent_vs_identity=0.2143, n=2048 | ba4b637 |
| `bc885999` | reward_through_predicted | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=10 | reward_corr_predicted_vs_true=0.9863, reward_corr_vs_measured_through_predicted=0.3168, reward_corr_vs_measured_through_true=0.3201, reward_mae_through_predicted=0.004625, reward_vs_identity=0.3223 | ba4b637 |
| `20564283` | latent_one_step_error | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=10 | identity_latent_mse=448.9, latent_mse=78.52, latent_vs_identity=0.1749, n=2048 | ba4b637 |
| `226be1b9` | reward_through_predicted | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=1 | reward_corr_predicted_vs_true=0.9833, reward_corr_vs_measured_through_predicted=0.4193, reward_corr_vs_measured_through_true=0.4217, reward_mae_through_predicted=0.02061, reward_vs_identity=0.2396 | ba4b637 |
| `2d53beea` | latent_one_step_error | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=1 | identity_latent_mse=1050, latent_mse=71.99, latent_vs_identity=0.06858, n=2048 | ba4b637 |
| `ca27bd8a` | reward_through_predicted | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=30 | reward_corr_predicted_vs_true=0.9906, reward_corr_vs_measured_through_predicted=0.8973, reward_corr_vs_measured_through_true=0.8955, reward_mae_through_predicted=0.1061, reward_vs_identity=0.2763 | ba4b637 |
| `c7f5f2b8` | latent_one_step_error | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=30 | identity_latent_mse=404.9, latent_mse=90.6, latent_vs_identity=0.2242, n=384 | ba4b637 |
| `8365f5a9` | reward_through_predicted | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=10 | reward_corr_predicted_vs_true=0.9912, reward_corr_vs_measured_through_predicted=0.878, reward_corr_vs_measured_through_true=0.8759, reward_mae_through_predicted=0.1103, reward_vs_identity=0.3322 | ba4b637 |
| `7ace7c28` | latent_one_step_error | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=10 | identity_latent_mse=1641, latent_mse=372, latent_vs_identity=0.2263, n=384 | ba4b637 |
| `1ab57b5a` | reward_through_predicted | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=1 | reward_corr_predicted_vs_true=0.988, reward_corr_vs_measured_through_predicted=0.8747, reward_corr_vs_measured_through_true=0.8697, reward_mae_through_predicted=0.1307, reward_vs_identity=0.3693 | ba4b637 |
| `5d1a649d` | latent_one_step_error | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=1 | identity_latent_mse=3246, latent_mse=819, latent_vs_identity=0.2517, n=384 | ba4b637 |

### 3.4 — Multi-step rollout accuracy · `blocked`
- Verdict: **rescope** (2026-12-01T14:50:35+00:00) Recorded rescope, on two independent grounds, neither of which is 'it failed'. GROUND 1 -- THE REGISTERED EXPERIMENTS WERE NOT RUN AS WRITTEN. rollout_2step_gb1 and rollout_his3 have no runs and get none: GB1 is in splits/heldout.yaml, which excludes it from BOTH reward-head and dynamics training, and World Model B is per-protein so it cannot be rolled out on a protein it never saw. The substitute -- k=1..9 chains through each planning assay's own transition graph -- is registered in plan.yaml with its date and its cost: those graphs are SPARSE and their chains are sampled, so the curve is over a biased subset, where GB1 all-doubles and the HIS3 hypercubes are dense. The step is 2/4 and should read 2/4. GROUND 2 -- THE SUBSTITUTE ANSWERS THE QUESTION, AND THE ANSWER IS CONDITIONAL. Multi-step planning is viable shallow and on short proteins, and is NOT viable at k=9 on the longest. CAPSD (735 residues) loses reward correlation 0.9886 -> 0.7240 over nine steps; PHOT (118) holds, 0.9975 -> 0.9747. That is an order of magnitude, and it is NOT caused by the SIGReg weight: across lambda in {1,10,30} the CAPSD gap moves by at most 0.0077. It is also not memorisation, and in the direction that rules memorisation out -- CAPSD had 89% of its chain edges in training and collapses, PHOT had 5% and holds. SO: World Model B is not nine-step rollout-capable on the longest protein at ANY SIGReg weight, and that is a property of the model rather than of this knob. A METRIC DEFECT FOUND HERE, the same one Step 3.2 has: latent_vs_identity is normalised by an identity baseline that itself GROWS with k, so the ratio falling with depth cannot distinguish 'does not compound' from 'compounds more slowly than drift'. Read off the raw numerator instead, error grows 9.5x (CAPSD) and 6.6x (PHOT) over nine steps. Both numbers are now recorded beside the ratio, and latent_growth_raw rather than the ratio is the compounding measure. P3 was predicted correctly INCLUDING this reason; P4 is literally true and void as evidence, because it scores against a stale lambda=1 reference that the in-pass control moved by 0.11. SCOPE: does not touch H2/H3/H4, measured on the GP surrogate. Detail: results/rollout_B.md.
- Pending: `rollout_2step_gb1`, `rollout_his3`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `2fdbe813` | reward_error_growth | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=30 | max_k=2, reward_corr_k1=0.9844, reward_corr_kmax=0.9749, reward_corr_lost=0.009504, reward_vs_identity_kmax=0.2835 | ba4b637 |
| `e73c72f2` | rollout_planning_chains | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=30 | frac_edges_seen=0.8953, latent_growth_raw=1.504, latent_vs_identity_k1=0.1984, latent_vs_identity_kmax=0.174, max_k=2, n_chains=253 | ba4b637 |
| `00070088` | reward_error_growth | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=10 | max_k=2, reward_corr_k1=0.984, reward_corr_kmax=0.9819, reward_corr_lost=0.002054, reward_vs_identity_kmax=0.3207 | ba4b637 |
| `0ae2bb88` | rollout_planning_chains | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=10 | frac_edges_seen=0.9111, latent_growth_raw=1.552, latent_vs_identity_k1=0.1506, latent_vs_identity_kmax=0.1253, max_k=2, n_chains=253 | ba4b637 |
| `6efeb9eb` | reward_error_growth | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=1 | max_k=2, reward_corr_k1=0.9842, reward_corr_kmax=0.9684, reward_corr_lost=0.01586, reward_vs_identity_kmax=0.4414 | ba4b637 |
| `4a0db694` | rollout_planning_chains | assay=Q8WTC7_9CNID_Somermeyer_2022, seed=0, sigreg=1 | frac_edges_seen=0.9032, latent_growth_raw=1.482, latent_vs_identity_k1=0.05678, latent_vs_identity_kmax=0.04269, max_k=2, n_chains=253 | ba4b637 |
| `274c01a5` | reward_error_growth | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=30 | max_k=2, reward_corr_k1=0.9876, reward_corr_kmax=0.9833, reward_corr_lost=0.004283, reward_vs_identity_kmax=0.2657 | ba4b637 |
| `d2e2d115` | rollout_planning_chains | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=30 | frac_edges_seen=0.9097, latent_growth_raw=1.802, latent_vs_identity_k1=0.2009, latent_vs_identity_kmax=0.1844, max_k=2, n_chains=72 | ba4b637 |
| `2fe91e34` | reward_error_growth | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=10 | max_k=2, reward_corr_k1=0.9857, reward_corr_kmax=0.9841, reward_corr_lost=0.00162, reward_vs_identity_kmax=0.3855 | ba4b637 |
| `3ef3170a` | rollout_planning_chains | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=10 | frac_edges_seen=0.9306, latent_growth_raw=1.8, latent_vs_identity_k1=0.1701, latent_vs_identity_kmax=0.153, max_k=2, n_chains=72 | ba4b637 |
| `213cb49c` | reward_error_growth | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=1 | max_k=2, reward_corr_k1=0.9884, reward_corr_kmax=0.9862, reward_corr_lost=0.00216, reward_vs_identity_kmax=0.2289 | ba4b637 |
| `2b79a708` | rollout_planning_chains | assay=Q6WV12_9MAXI_Somermeyer_2022, seed=0, sigreg=1 | frac_edges_seen=0.9375, latent_growth_raw=1.813, latent_vs_identity_k1=0.05995, latent_vs_identity_kmax=0.0533, max_k=2, n_chains=72 | ba4b637 |
| `641f73f2` | reward_error_growth | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=30 | max_k=9, reward_corr_k1=0.9983, reward_corr_kmax=0.9835, reward_corr_lost=0.01478, reward_vs_identity_kmax=0.1423 | ba4b637 |
| `16444703` | rollout_planning_chains | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=30 | frac_edges_seen=0.04128, latent_growth_raw=6.629, latent_vs_identity_k1=0.0359, latent_vs_identity_kmax=0.0232, max_k=9, n_chains=2000 | ba4b637 |
| `a99ab58b` | reward_error_growth | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=10 | max_k=9, reward_corr_k1=0.9979, reward_corr_kmax=0.9848, reward_corr_lost=0.01309, reward_vs_identity_kmax=0.1016 | ba4b637 |
| `9458e849` | rollout_planning_chains | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=10 | frac_edges_seen=0.04022, latent_growth_raw=7.962, latent_vs_identity_k1=0.03622, latent_vs_identity_kmax=0.02977, max_k=9, n_chains=2000 | ba4b637 |
| `36c366f8` | reward_error_growth | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=1 | max_k=9, reward_corr_k1=0.9975, reward_corr_kmax=0.9747, reward_corr_lost=0.0228, reward_vs_identity_kmax=0.1691 | ba4b637 |
| `881164e3` | rollout_planning_chains | assay=PHOT_CHLRE_Chen_2023, seed=0, sigreg=1 | frac_edges_seen=0.03733, latent_growth_raw=6.585, latent_vs_identity_k1=0.0372, latent_vs_identity_kmax=0.026, max_k=9, n_chains=2000 | ba4b637 |
| `5db13dd9` | reward_error_growth | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=30 | max_k=2, reward_corr_k1=0.9881, reward_corr_kmax=0.9747, reward_corr_lost=0.01333, reward_vs_identity_kmax=0.2698 | ba4b637 |
| `e33288cf` | rollout_planning_chains | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=30 | frac_edges_seen=0.8843, latent_growth_raw=1.804, latent_vs_identity_k1=0.2032, latent_vs_identity_kmax=0.188, max_k=2, n_chains=134 | ba4b637 |
| `d8742d51` | reward_error_growth | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=10 | max_k=2, reward_corr_k1=0.9857, reward_corr_kmax=0.9794, reward_corr_lost=0.006277, reward_vs_identity_kmax=0.3711 | ba4b637 |
| `ef0c2d98` | rollout_planning_chains | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=10 | frac_edges_seen=0.8918, latent_growth_raw=1.784, latent_vs_identity_k1=0.1588, latent_vs_identity_kmax=0.144, max_k=2, n_chains=134 | ba4b637 |
| `1afadf7b` | reward_error_growth | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=1 | max_k=2, reward_corr_k1=0.9777, reward_corr_kmax=0.9676, reward_corr_lost=0.01005, reward_vs_identity_kmax=0.3256 | ba4b637 |
| `446d4cfb` | rollout_planning_chains | assay=GFP_AEQVI_Sarkisyan_2016, seed=0, sigreg=1 | frac_edges_seen=0.8806, latent_growth_raw=1.767, latent_vs_identity_k1=0.07557, latent_vs_identity_kmax=0.06672, max_k=2, n_chains=134 | ba4b637 |
| `d92d45cf` | reward_error_growth | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=30 | max_k=2, reward_corr_k1=0.984, reward_corr_kmax=0.9868, reward_corr_lost=-0.002862, reward_vs_identity_kmax=0.2547 | ba4b637 |
| `7de5b3b2` | rollout_planning_chains | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=30 | frac_edges_seen=0.8333, latent_growth_raw=1.578, latent_vs_identity_k1=0.2219, latent_vs_identity_kmax=0.2136, max_k=2, n_chains=54 | ba4b637 |
| `b5925b10` | reward_error_growth | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=10 | max_k=2, reward_corr_k1=0.9867, reward_corr_kmax=0.9862, reward_corr_lost=0.0004521, reward_vs_identity_kmax=0.4312 | ba4b637 |
| `846cbe6a` | rollout_planning_chains | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=10 | frac_edges_seen=0.8519, latent_growth_raw=1.595, latent_vs_identity_k1=0.1785, latent_vs_identity_kmax=0.1594, max_k=2, n_chains=54 | ba4b637 |
| `5b728052` | reward_error_growth | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=1 | max_k=2, reward_corr_k1=0.9834, reward_corr_kmax=0.9874, reward_corr_lost=-0.004052, reward_vs_identity_kmax=0.2093 | ba4b637 |
| `f81cb4f8` | rollout_planning_chains | assay=D7PM05_CLYGR_Somermeyer_2022, seed=0, sigreg=1 | frac_edges_seen=0.8333, latent_growth_raw=1.553, latent_vs_identity_k1=0.07001, latent_vs_identity_kmax=0.05514, max_k=2, n_chains=54 | ba4b637 |
| `81e2e5cb` | reward_error_growth | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=30 | max_k=9, reward_corr_k1=0.9907, reward_corr_kmax=0.7183, reward_corr_lost=0.2724, reward_vs_identity_kmax=0.2525 | ba4b637 |
| `3d176225` | rollout_planning_chains | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=30 | frac_edges_seen=0.9018, latent_growth_raw=8.332, latent_vs_identity_k1=0.3131, latent_vs_identity_kmax=0.3673, max_k=9, n_chains=2000 | ba4b637 |
| `d8c0657c` | reward_error_growth | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=10 | max_k=9, reward_corr_k1=0.9909, reward_corr_kmax=0.7331, reward_corr_lost=0.2578, reward_vs_identity_kmax=0.3369 | ba4b637 |
| `dfec68bd` | rollout_planning_chains | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=10 | frac_edges_seen=0.9011, latent_growth_raw=8.724, latent_vs_identity_k1=0.2982, latent_vs_identity_kmax=0.3233, max_k=9, n_chains=2000 | ba4b637 |
| `8ffe019b` | reward_error_growth | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=1 | max_k=9, reward_corr_k1=0.9886, reward_corr_kmax=0.724, reward_corr_lost=0.2647, reward_vs_identity_kmax=0.2408 | ba4b637 |
| `bb6c4ece` | rollout_planning_chains | assay=CAPSD_AAV2S_Sinai_2021, seed=0, sigreg=1 | frac_edges_seen=0.9011, latent_growth_raw=9.504, latent_vs_identity_k1=0.2995, latent_vs_identity_kmax=0.3272, max_k=9, n_chains=2000 | ba4b637 |

## Phase 4 — World model A (flow matching)

### 4.1 — Implement World Model A · `blocked`
- Verdict: **no-go** (2026-11-29T16:19:54+00:00) Step 4.1's few-step gate FAILS. The DDPM arm scores few_step_fidelity +0.0385 against a 0.95 bar, and ~0 at K=2 and K=16 alike, so more steps do not close it. Measured on the FIXED sampler: the first run's -0.0079 was read off a broken DDIM update (clipped x0, raw eps) and is void. The flow arm returns nan because it diverged on 3/3 seeds, and the registered repair diverged too. See results/h2_dynamics.md.
- ❌ `few_step_fidelity >= 0.95` → observed `0.03854`
- Pending: `flow_training`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `c8ae131f` | few_step_equivalence | arch=ddpm, assay=PHOT_CHLRE_Chen_2023, sampler=fixed-ddim, seeds=3 | few_step_fidelity=0.03854, few_step_fidelity_sd=0.01213, n_seeds=3 | 9f5757b |
| `d667fce8` | few_step_equivalence | arch=ddpm, assay=PHOT_CHLRE_Chen_2023, sampler=fixed-ddim | few_step_fidelity=0.03854 | e1fc44f ⚠dirty |

### 4.2 — H2: A versus B · `blocked`
- Verdict: **no-go** (2026-11-29T16:19:54+00:00) H2 FAILS. Registered outcome applies: report B as sufficient and simplify the architecture. B does not compound (slope -0.00096 +- 0.00020) so the slope ratio is NOT APPLICABLE rather than failing; the verdict rests on the co-primary reward_corr_vs_measured (B +0.9563 vs DDPM +0.6186 at k=5) and on the cost override (51.2x cost for negative accuracy gain, against a 5x bar). The flow arm is reported as NOT SUCCESSFULLY TRAINED in this project -- an implementation limitation, not evidence about generative dynamics. Five defects in this project's own code were found by this phase.
- ⬜ `error_growth_slope_ratio <= 0.75` → observed `—`
- ✅ `error_growth_gap_over_seed_sd >= 2` → observed `5.69`
- ❌ `candidate_diversity_ratio >= 1.1` → observed `1.031`
- ✅ `n_seeds >= 3 [min]` → observed `3`
- Pending: `uncertainty_quality`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `2a497d09` | sampling_cost | arms=b|ddpm, assay=PHOT_CHLRE_Chen_2023 | accuracy_gain_pct=-55.15, cost_ratio=51.18, sec_per_transition_b=1.183e-05, sec_per_transition_ddpm=0.0006054 | e1fc44f ⚠dirty |
| `82d50b7d` | candidate_diversity | arms=b|ddpm, assay=PHOT_CHLRE_Chen_2023, seeds=3 | candidate_diversity_b=1.01, candidate_diversity_ddpm=1.041, candidate_diversity_ratio=1.031, diversity_seed_noise_ratio=0.1957 | e1fc44f ⚠dirty |
| `11de0117` | error_compounding_3arm | arms=b|ddpm|flow, assay=PHOT_CHLRE_Chen_2023, seeds=3 | error_growth_gap_over_seed_sd=5.69, error_growth_slope_b=-0.0009558, error_growth_slope_ddpm=0.05064, mean_latent_vs_identity_b=0.02459, mean_latent_vs_identity_ddpm=1.381, n_seeds=3, reward_corr_vs_measured_b=0.9563, reward_corr_vs_measured_ddpm=0.6186 | e1fc44f ⚠dirty |

## Phase 5 — Planner validation on synthetic landscapes

### 5.1 — Stand up SLIP · `complete`
- Verdict: **go** (2026-11-29T16:43:29+00:00) The planner works. It crosses the reciprocal-sign-epistasis valley that traps greedy, and its optimum hit rate is monotone in budget -- overtaking greedy at B=400 (0.90 vs 0.83) and reaching 1.00 against greedy's saturated 0.83 at B=800. Two termination bugs and a SLIP loader with every convention wrong were found and fixed here, which is what Phase 5 is for. DEVIATION: Gaussian couplings rather than SLIP's alignment-fit ones; the parameter files need a download that was not made. See results/synthetic_planner.md.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `cfc9a1cf` | planner_correctness | d=10, epistasis=0.3, planner=mcts-uct | crosses_sign_epistasis_valley=1, greedy_hit_rate_at_B800=0.83, optimum_hit_rate_at_B100=0.18, optimum_hit_rate_at_B800=1 | 44caa95 ⚠dirty |
| `a28b2058` | slip_setup | alphabet=2, source=gaussian-couplings | max_enumerated=2e+06, slip_loader_tested_on_fixture=1 | 44caa95 ⚠dirty |

### 5.2 — Planning advantage versus ruggedness · `complete`
- Verdict: **go** (2026-11-29T16:43:30+00:00) Phase 5 complete, and it produces a registered prediction that H4 will FAIL. At the registered decisive B=100 on the real 4x20 assay shape, clearing both H4 margins needs a surrogate with Spearman ~0.70; this project's reward head measures +0.409 (Step 2.2) and +0.574 (H1), against a 0.55 gate. Derived under assumptions generous to the planner throughout: perfect search, uniform model error, and a shape where greedy is already crippled to one step. Separately: the hit-rate margin is the binding constraint (0.691 vs 0.233), and at B=1000 the best-fitness margin is unachievable by anything including a perfect model. Phase 6 should proceed, with effort on the reward model's accuracy rather than on planner design. Predictions scored 3 of 6, all three wrong ones favouring the planner.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `930e891c` | oracle_budget_pricing | shape=4x20, singles=76 | greedy_5restart_median_calls=1373, registered_budget_B=100, singles_scan_cost=76 | 44caa95 ⚠dirty |
| `160de529` | surrogate_accuracy | economy=surrogate, search=exact top-B, shape=4x20 | additive_r2_of_draws=0.523, project_reward_head_spearman_h1=0.574, project_reward_head_spearman_step22=0.409, spearman_needed_both_margins_B100=0.6906, spearman_needed_fitness_margin_B100=0.2327, spearman_needed_hit_margin_B100=0.6906 | 44caa95 ⚠dirty |
| `0a357300` | planner_tuning | cells=72, grid=c_puct x rollout_depth x max_mutations | best_gain=0.7757, chosen_c_puct=0.25, chosen_rollout_depth=0, greedy_reference=0.9668, grid_spread=0.2634 | 44caa95 ⚠dirty |
| `840826db` | horizon_sweep | budget=100, epistasis=0.3 | margin_at_d10=-0.1173, margin_at_d12=-0.1911, margin_at_d14=-0.3332, margin_at_d16=-0.3165, margin_at_d4=0, margin_at_d6=0, margin_at_d8=-0.001984 | 44caa95 ⚠dirty |
| `fccf3b3d` | ruggedness_sweep | budget=100, d=12, economy=oracle-cost | additive_null_gain_at_epistasis_0=1, additive_null_gain_at_epistasis_0.7=0.6682, greedy_gain_at_epistasis_0.7=0.9378, margin_at_epistasis_0=-0.2241, margin_at_epistasis_0.7=-0.2112 | 44caa95 ⚠dirty |

## Phase 6 — Policy and planning on real landscapes

### 6.1 — Trust region and model exploitation · `complete`
- Verdict: **go** (2026-11-30T08:13:15+00:00) Step 6.1 complete; calibration measured BEFORE the trust region per Phase 5's registered recommendation. Surrogate reaches +0.234 (GB1), +0.214 (TEV), +0.205 (TrpB4) against Phase 5's requirement of 0.690, and +0.601 on the near-additive negative control; 28x the label allocation buys +0.04. The ADDITIVE NULL MATCHES IT on every landscape (+0.246/+0.205/+0.196/+0.605) fitted on the same scan, so the reward model's H1 margin over the null does not transfer to complete four-site landscapes. The trust region is a net harm where it matters: on GB1 and TrpB4 every component rejects the GLOBAL OPTIMUM at every threshold short of the no-op, and it never improves the gain. Latent plausibility could not be built (no world model exists for a held-out landscape); f0 substitutes, declared. Posterior wildly overconfident: 1-sd coverage 0.05-0.28 against 0.683.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `83854705` | trust_region_ablation | budget=1000, landscape=TrpB4 | gain_trust_region_off=0.7171, gain_trust_region_on=0.397, predicted_fitness_inflation_off=-0.07528, predicted_fitness_inflation_on=1.53e-09 | 9d0fe2b ⚠dirty |
| `cab0af6a` | trust_region_ablation | budget=300, landscape=TrpB4 | gain_trust_region_off=0.5825, gain_trust_region_on=0.397, predicted_fitness_inflation_off=-0.07494, predicted_fitness_inflation_on=1.53e-09 | 9d0fe2b ⚠dirty |
| `41efa0cd` | trust_region_ablation | budget=100, landscape=TrpB4 | gain_trust_region_off=0.5533, gain_trust_region_on=0.397, predicted_fitness_inflation_off=-0.04373, predicted_fitness_inflation_on=-0.0102 | 9d0fe2b ⚠dirty |
| `5093dd71` | rejection_rates | landscape=TrpB4 | admissible_fraction=0.0004776, max_distance_to_training_set=3, optimum_distance_to_training_set=3 | 9d0fe2b ⚠dirty |
| `6991b9f5` | admissibility_calibration | landscape=TrpB4, prior=saprot | interval_coverage_1sd=0.1914, over_optimism_sd_top100=-0.6265, over_optimism_sd_top23=-0.5228, phase5_requirement=0.69, surrogate_spearman=0.2048, surrogate_spearman_order3plus=0.195, uncertainty_error_rho_top1000=-0.02381, z_sd=0.9356 | 9d0fe2b ⚠dirty |
| `4d60c977` | trust_region_ablation | budget=1000, landscape=TEV | gain_trust_region_off=1, gain_trust_region_on=1, predicted_fitness_inflation_off=0.1826, predicted_fitness_inflation_on=3.719e-09 | 9d0fe2b ⚠dirty |
| `baf89f12` | trust_region_ablation | budget=300, landscape=TEV | gain_trust_region_off=0.942, gain_trust_region_on=1, predicted_fitness_inflation_off=0.215, predicted_fitness_inflation_on=3.719e-09 | 9d0fe2b ⚠dirty |
| `21f86b86` | trust_region_ablation | budget=100, landscape=TEV | gain_trust_region_off=0.4353, gain_trust_region_on=1, predicted_fitness_inflation_off=0.2396, predicted_fitness_inflation_on=-0.01162 | 9d0fe2b ⚠dirty |
| `5a220866` | rejection_rates | landscape=TEV | admissible_fraction=0.0008539, max_distance_to_training_set=3, optimum_distance_to_training_set=0 | 9d0fe2b ⚠dirty |
| `6e814249` | admissibility_calibration | landscape=TEV, prior=saprot | interval_coverage_1sd=0.5477, over_optimism_sd_top100=1.968, over_optimism_sd_top23=1.95, phase5_requirement=0.69, surrogate_spearman=0.1929, surrogate_spearman_order3plus=0.1677, uncertainty_error_rho_top1000=0.4231, z_sd=1.207 | 9d0fe2b ⚠dirty |
| `2c65dbc9` | trust_region_ablation | budget=1000, landscape=ParD3 | gain_trust_region_off=1, gain_trust_region_on=1, predicted_fitness_inflation_off=0.4205, predicted_fitness_inflation_on=5.946e-09 | 9d0fe2b ⚠dirty |
| `7834a4f0` | trust_region_ablation | budget=300, landscape=ParD3 | gain_trust_region_off=1, gain_trust_region_on=1, predicted_fitness_inflation_off=0.4266, predicted_fitness_inflation_on=5.946e-09 | 9d0fe2b ⚠dirty |
| `e3b69e23` | trust_region_ablation | budget=100, landscape=ParD3 | gain_trust_region_off=1, gain_trust_region_on=1, predicted_fitness_inflation_off=0.5538, predicted_fitness_inflation_on=-2.077e-05 | 9d0fe2b ⚠dirty |
| `dbcd0856` | rejection_rates | landscape=ParD3 | admissible_fraction=0.007232, max_distance_to_training_set=2, optimum_distance_to_training_set=0 | 9d0fe2b ⚠dirty |
| `4fcc237d` | admissibility_calibration | landscape=ParD3, prior=saprot | interval_coverage_1sd=0.01421, over_optimism_sd_top100=127.3, over_optimism_sd_top23=553.1, phase5_requirement=0.69, surrogate_spearman=0.3036, surrogate_spearman_order3plus=0.2686, uncertainty_error_rho_top1000=-0.3794, z_sd=8.772e+06 | 9d0fe2b ⚠dirty |
| `6a828ec8` | trust_region_ablation | budget=1000, landscape=GB1 | gain_trust_region_off=0.6601, gain_trust_region_on=0.5668, predicted_fitness_inflation_off=0.03352, predicted_fitness_inflation_on=-0.4948 | 9d0fe2b ⚠dirty |
| `29ad95f3` | trust_region_ablation | budget=300, landscape=GB1 | gain_trust_region_off=0.6148, gain_trust_region_on=0.525, predicted_fitness_inflation_off=-0.1122, predicted_fitness_inflation_on=0.0175 | 9d0fe2b ⚠dirty |
| `1a2aa350` | trust_region_ablation | budget=100, landscape=GB1 | gain_trust_region_off=0.525, gain_trust_region_on=0.525, predicted_fitness_inflation_off=-0.7904, predicted_fitness_inflation_on=-0.2081 | 9d0fe2b ⚠dirty |
| `39fe6a10` | rejection_rates | landscape=GB1 | admissible_fraction=0.004713, max_distance_to_training_set=3, optimum_distance_to_training_set=3 | 9d0fe2b ⚠dirty |
| `00bbea5a` | admissibility_calibration | landscape=GB1, prior=MSA_Transformer_ensemble | interval_coverage_1sd=0.05989, over_optimism_sd_top100=-0.4379, over_optimism_sd_top23=-1.684, phase5_requirement=0.69, surrogate_spearman=0.2338, surrogate_spearman_order3plus=0.2208, uncertainty_error_rho_top1000=0.1795, z_sd=1.224 | 9d0fe2b ⚠dirty |

### 6.2 — H3: Policy comparison · `blocked`
- Verdict: **no-go** (2026-11-30T08:29:20+00:00) H3's headline is CONTRADICTED and its mechanism is NOT supported. A real policy difference exists on GB1: PPO+entropy 0.5674 against seven policies tied at exactly 0.5250, a gap of 0.042 at three times its own seed sd (the pooled-sd version reads 24.0 and is an artefact of seven deterministic policies; not quoted). On TrpB4 the gap is 0.000 and on TEV everything reaches 1.000 because its optimum is scan-reachable. Active Inference's epistemic term contributes +0.0000 on GB1 and TEV and +0.011 on TrpB4, so PPO with an entropy bonus beats it -- the registered expected outcome. The reason is Step 6.1's calibration result acting as a mechanism: the posterior is so overconfident (1-sd coverage 0.013-0.060 on GB1 against 0.683) that mean + eta*sd never reorders the top 23, so expected free energy collapses to greedy whatever eta is. spearman_calibration_vs_policy_rank is +0.244 against a 0.5 bar, so calibration does not explain the ranking. DECLARED DEVIATION: the correlation runs across a miscalibration sweep rather than across four landscapes, and is read on a FIXED eta=1 because max-over-eta is algebraically confounded with sd scaling.
- ✅ `policy_gap_over_seed_sd >= 2` → observed `3`
- ✅ `n_seeds >= 5 [min]` → observed `10`
- ❌ `spearman_calibration_vs_policy_rank >= 0.5` → observed `0.2443`
- ✅ `eta_zero_reported == 1` → observed `1`
- Pending: `gflownet`, `low_data_regime`, `mcts`, `ppo_entropy`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `028a671f` | policy_vs_calibration | read_on=epistemic_advantage_fixed_eta1, scope=global | eta_zero_reported=1, n_seeds=10, spearman_calibration_vs_policy_rank=0.2443 | 4f58040 ⚠dirty |
| `5dfe2c65` | active_inference | landscape=GB1, sd_scale=4.0 | epistemic_advantage_over_eta0=0, eta_zero_reported=1, interval_coverage_1sd=0.8321, n_seeds=10, policy_gap_over_seed_sd=3 | 4f58040 ⚠dirty |
| `27019839` | active_inference | landscape=GB1, sd_scale=2.0 | epistemic_advantage_over_eta0=0, eta_zero_reported=1, interval_coverage_1sd=0.1876, n_seeds=10, policy_gap_over_seed_sd=3 | 4f58040 ⚠dirty |
| `9e8d7439` | active_inference | landscape=GB1, sd_scale=1.0 | epistemic_advantage_over_eta0=0, eta_zero_reported=1, interval_coverage_1sd=0.05989, n_seeds=10, policy_gap_over_seed_sd=3 | 4f58040 ⚠dirty |
| `d3a65169` | active_inference | landscape=GB1, sd_scale=0.5 | epistemic_advantage_over_eta0=0, eta_zero_reported=1, interval_coverage_1sd=0.02685, n_seeds=10, policy_gap_over_seed_sd=3 | 4f58040 ⚠dirty |
| `dbf03bee` | active_inference | landscape=GB1, sd_scale=0.25 | epistemic_advantage_over_eta0=0, eta_zero_reported=1, interval_coverage_1sd=0.01306, n_seeds=10, policy_gap_over_seed_sd=3 | 4f58040 ⚠dirty |
| `83ab8a72` | active_inference | landscape=TrpB4, sd_scale=4.0 | epistemic_advantage_over_eta0=0.01118, eta_zero_reported=1, interval_coverage_1sd=0.9982, n_seeds=10, policy_gap_over_seed_sd=0 | 4f58040 ⚠dirty |
| `6d27dd82` | active_inference | landscape=TrpB4, sd_scale=2.0 | epistemic_advantage_over_eta0=0.01118, eta_zero_reported=1, interval_coverage_1sd=0.5299, n_seeds=10, policy_gap_over_seed_sd=0 | 4f58040 ⚠dirty |
| `ee3c252a` | active_inference | landscape=TrpB4, sd_scale=1.0 | epistemic_advantage_over_eta0=0.01118, eta_zero_reported=1, interval_coverage_1sd=0.1914, n_seeds=10, policy_gap_over_seed_sd=0 | 4f58040 ⚠dirty |
| `bab4d5d2` | active_inference | landscape=TrpB4, sd_scale=0.5 | epistemic_advantage_over_eta0=0.01118, eta_zero_reported=1, interval_coverage_1sd=0.08276, n_seeds=10, policy_gap_over_seed_sd=0 | 4f58040 ⚠dirty |
| `2e86ca38` | active_inference | landscape=TrpB4, sd_scale=0.25 | epistemic_advantage_over_eta0=0.01118, eta_zero_reported=1, interval_coverage_1sd=0.03946, n_seeds=10, policy_gap_over_seed_sd=0 | 4f58040 ⚠dirty |
| `d6b014d1` | active_inference | landscape=TEV, sd_scale=4.0 | epistemic_advantage_over_eta0=0, eta_zero_reported=1, interval_coverage_1sd=0.7214, n_seeds=10, policy_gap_over_seed_sd=0 | 4f58040 ⚠dirty |
| `c9ca5c46` | active_inference | landscape=TEV, sd_scale=2.0 | epistemic_advantage_over_eta0=0, eta_zero_reported=1, interval_coverage_1sd=0.4999, n_seeds=10, policy_gap_over_seed_sd=0 | 4f58040 ⚠dirty |
| `a60beb99` | active_inference | landscape=TEV, sd_scale=1.0 | epistemic_advantage_over_eta0=0, eta_zero_reported=1, interval_coverage_1sd=0.2814, n_seeds=10, policy_gap_over_seed_sd=0 | 4f58040 ⚠dirty |
| `d78be379` | active_inference | landscape=TEV, sd_scale=0.5 | epistemic_advantage_over_eta0=0, eta_zero_reported=1, interval_coverage_1sd=0.1469, n_seeds=10, policy_gap_over_seed_sd=0 | 4f58040 ⚠dirty |
| `0a61293a` | active_inference | landscape=TEV, sd_scale=0.25 | epistemic_advantage_over_eta0=0, eta_zero_reported=1, interval_coverage_1sd=0.07487, n_seeds=10, policy_gap_over_seed_sd=0 | 4f58040 ⚠dirty |

### 6.3 — H4: Multi-step planning **[GATE]** · `blocked`
- Verdict: **no-go** (2026-11-30T08:13:53+00:00) H4 NOT DECIDABLE AS REGISTERED on the primary, and FAILS wherever it is measurable. Depth-filtered TEV's optimum MDHS is a SINGLE MUTANT, so the mandatory single-mutant scan every method pays for finds it and both decisive margins are identically 0.00 for every method -- unmeasurable, not failed. ParD3 is degenerate the same way, so margin_on_negative_controls cannot fail either; its PASS is not evidence. Where measurable (TrpB4, GB1) the planner clears neither bar: across all 48 (landscape, budget, planner) cells the largest fitness margin is +0.0264 (TrpB4 B=300, half the 0.05 bar) and the largest optimum-hit-rate margin is EXACTLY 0.000. surrogate_exact -- the enumeration ceiling bounding any planner inside this surrogate -- clears neither either, so the search is not the constraint. correlation_with_additive maxes at +0.787 and PASSES, while the accuracy comparison shows the surrogate and the additive null are the same model (+0.234 vs +0.246 on GB1, and matching within 0.012 on all four), so H4 can pass its anti-additivity clause with the null underneath it. Greedy with 5 restarts is the strongest method on TrpB4 at every budget. Registered consequence: RESEARCH_PLAN Step 8.1's decision table.
- ❌ `optimum_hit_rate_margin_over_best_baseline > 0.1` → observed `0`
- ❌ `best_fitness_margin_over_best_baseline > 0.05` → observed `0`
- ✅ `correlation_with_additive <= 0.95 [max]` → observed `0.7868`
- ✅ `margin_on_negative_controls <= 0.05 [max]` → observed `0`
- ✅ `n_seeds >= 5 [min]` → observed `20`
- Pending: `h4_additive_correlation`, `h4_oracle_budget_reconciliation`, `h4_vs_greedy_same_reward`, `h4_vs_published`, `h4_vs_random`, `h4_vs_stack_topk`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `92572c5b` | h4_vs_additive_null | budget=1000, landscape=ParD3, role=negative_control | best_fitness_margin_over_best_baseline=0, correlation_with_additive=0.7236, margin_on_negative_controls=0, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.6006 | 9d0fe2b ⚠dirty |
| `f82c0bc9` | h4_vs_additive_null | budget=300, landscape=ParD3, role=negative_control | best_fitness_margin_over_best_baseline=0, correlation_with_additive=0.7236, margin_on_negative_controls=0, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.6006 | 9d0fe2b ⚠dirty |
| `2e4a3fad` | h4_vs_additive_null | budget=100, landscape=ParD3, role=negative_control | best_fitness_margin_over_best_baseline=0, correlation_with_additive=0.7236, margin_on_negative_controls=0, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.6006 | 9d0fe2b ⚠dirty |
| `f73f6c8a` | h4_vs_additive_null | budget=30, landscape=ParD3, role=negative_control | best_fitness_margin_over_best_baseline=0, correlation_with_additive=0.7236, margin_on_negative_controls=0, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.6006 | 9d0fe2b ⚠dirty |
| `882711e0` | h4_vs_additive_null | budget=1000, landscape=GB1, role=secondary | best_fitness_margin_over_best_baseline=-0.2341, correlation_with_additive=0.7195, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=-0.5, surrogate_spearman_vs_truth=0.2338 | 9d0fe2b ⚠dirty |
| `7289ba9c` | h4_vs_additive_null | budget=300, landscape=GB1, role=secondary | best_fitness_margin_over_best_baseline=-0.1877, correlation_with_additive=0.7195, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.2338 | 9d0fe2b ⚠dirty |
| `621b52bf` | h4_vs_additive_null | budget=100, landscape=GB1, role=secondary | best_fitness_margin_over_best_baseline=0, correlation_with_additive=0.7195, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.2338 | 9d0fe2b ⚠dirty |
| `c1401591` | h4_vs_additive_null | budget=30, landscape=GB1, role=secondary | best_fitness_margin_over_best_baseline=0, correlation_with_additive=0.7195, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.2338 | 9d0fe2b ⚠dirty |
| `b75730cb` | h4_vs_additive_null | budget=1000, landscape=TrpB4, role=secondary | best_fitness_margin_over_best_baseline=-0.1366, correlation_with_additive=0.6093, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=-0.35, surrogate_spearman_vs_truth=0.2048 | 9d0fe2b ⚠dirty |
| `6d6b2a52` | h4_vs_additive_null | budget=300, landscape=TrpB4, role=secondary | best_fitness_margin_over_best_baseline=0.02644, correlation_with_additive=0.6093, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.2048 | 9d0fe2b ⚠dirty |
| `132f7656` | h4_vs_additive_null | budget=100, landscape=TrpB4, role=secondary | best_fitness_margin_over_best_baseline=-0.0181, correlation_with_additive=0.6093, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.2048 | 9d0fe2b ⚠dirty |
| `5c5e6ca9` | h4_vs_additive_null | budget=30, landscape=TrpB4, role=secondary | best_fitness_margin_over_best_baseline=0, correlation_with_additive=0.6093, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.2048 | 9d0fe2b ⚠dirty |
| `37cccc49` | h4_vs_additive_null | budget=1000, landscape=TEV, role=primary | best_fitness_margin_over_best_baseline=0, correlation_with_additive=0.7868, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.2135 | 9d0fe2b ⚠dirty |
| `243189f4` | h4_vs_additive_null | budget=300, landscape=TEV, role=primary | best_fitness_margin_over_best_baseline=0, correlation_with_additive=0.7868, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.2135 | 9d0fe2b ⚠dirty |
| `a390901d` | h4_vs_additive_null | budget=100, landscape=TEV, role=primary | best_fitness_margin_over_best_baseline=0, correlation_with_additive=0.7868, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.2135 | 9d0fe2b ⚠dirty |
| `a87f8fc9` | h4_vs_additive_null | budget=30, landscape=TEV, role=primary | best_fitness_margin_over_best_baseline=0, correlation_with_additive=0.7868, n_seeds=20, optimum_hit_rate_margin_over_best_baseline=0, surrogate_spearman_vs_truth=0.2135 | 9d0fe2b ⚠dirty |

### 6.4 — Longer horizon · `complete`
- Verdict: **go** (2026-11-30T08:13:15+00:00) No advantage at any horizon from 4 to 9 sites: 0 of 24 (dimension, budget) cells clear either H4 bar; margins within -0.036..+0.028 fitness and -0.080..+0.042 hit. ORACLE-COST economy, labelled as such because HIS3 hypercube corners are not encoded. stack_topk is the one baseline degrading with dimension (0.256 at d=9 vs random's 0.834). Caveat: at these space sizes random is strong, so this shows the absence of an advantage far more credibly than it could show one.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `35d83011` | his3_dim5_8 | budget=256, dimension=9 | best_baseline_gain=0.8401, best_fitness_margin_over_best_baseline=0.001238, mcts_gain=0.8413, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0.01333 | 9d0fe2b ⚠dirty |
| `d47c22d6` | his3_dim5_8 | budget=128, dimension=9 | best_baseline_gain=0.716, best_fitness_margin_over_best_baseline=-0.0359, mcts_gain=0.6801, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=-0.08 | 9d0fe2b ⚠dirty |
| `f4d3b4f5` | his3_dim5_8 | budget=64, dimension=9 | best_baseline_gain=0.5909, best_fitness_margin_over_best_baseline=-0.02946, mcts_gain=0.5614, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=-0.06833 | 9d0fe2b ⚠dirty |
| `bf76145b` | his3_dim5_8 | budget=10, dimension=9 | best_baseline_gain=0.3136, best_fitness_margin_over_best_baseline=0, mcts_gain=0.3136, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0 | 9d0fe2b ⚠dirty |
| `39f3b847` | his3_dim5_8 | budget=128, dimension=8 | best_baseline_gain=0.8347, best_fitness_margin_over_best_baseline=0.002204, mcts_gain=0.8369, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0.035 | 9d0fe2b ⚠dirty |
| `c7d4ead3` | his3_dim5_8 | budget=64, dimension=8 | best_baseline_gain=0.7197, best_fitness_margin_over_best_baseline=0.009074, mcts_gain=0.7288, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0.001667 | 9d0fe2b ⚠dirty |
| `d6336f76` | his3_dim5_8 | budget=32, dimension=8 | best_baseline_gain=0.6063, best_fitness_margin_over_best_baseline=0.004318, mcts_gain=0.6107, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=-0.01667 | 9d0fe2b ⚠dirty |
| `8e45d415` | his3_dim5_8 | budget=9, dimension=8 | best_baseline_gain=0.4062, best_fitness_margin_over_best_baseline=0, mcts_gain=0.4062, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=-0.01167 | 9d0fe2b ⚠dirty |
| `584c9448` | his3_dim5_8 | budget=64, dimension=7 | best_baseline_gain=0.8188, best_fitness_margin_over_best_baseline=0.0277, mcts_gain=0.8465, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0.03 | 9d0fe2b ⚠dirty |
| `e4f8ed4d` | his3_dim5_8 | budget=32, dimension=7 | best_baseline_gain=0.6865, best_fitness_margin_over_best_baseline=0.01684, mcts_gain=0.7033, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=-0.03167 | 9d0fe2b ⚠dirty |
| `cb71ff55` | his3_dim5_8 | budget=16, dimension=7 | best_baseline_gain=0.5523, best_fitness_margin_over_best_baseline=-0.004167, mcts_gain=0.5481, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=-0.03 | 9d0fe2b ⚠dirty |
| `364d738d` | his3_dim5_8 | budget=8, dimension=7 | best_baseline_gain=0.4176, best_fitness_margin_over_best_baseline=0, mcts_gain=0.4176, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0 | 9d0fe2b ⚠dirty |
| `b3a5cede` | his3_dim5_8 | budget=32, dimension=6 | best_baseline_gain=0.8265, best_fitness_margin_over_best_baseline=0.01254, mcts_gain=0.8391, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0.03 | 9d0fe2b ⚠dirty |
| `837e94b2` | his3_dim5_8 | budget=16, dimension=6 | best_baseline_gain=0.6863, best_fitness_margin_over_best_baseline=0.005236, mcts_gain=0.6915, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=-0.03167 | 9d0fe2b ⚠dirty |
| `017130cd` | his3_dim5_8 | budget=8, dimension=6 | best_baseline_gain=0.5556, best_fitness_margin_over_best_baseline=-0.005527, mcts_gain=0.55, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=-0.01 | 9d0fe2b ⚠dirty |
| `b4f9576f` | his3_dim5_8 | budget=7, dimension=6 | best_baseline_gain=0.5327, best_fitness_margin_over_best_baseline=0, mcts_gain=0.5327, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0 | 9d0fe2b ⚠dirty |
| `aba4b8c3` | his3_dim5_8 | budget=16, dimension=5 | best_baseline_gain=0.8833, best_fitness_margin_over_best_baseline=0.001123, mcts_gain=0.8844, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0.02333 | 9d0fe2b ⚠dirty |
| `422354e9` | his3_dim5_8 | budget=8, dimension=5 | best_baseline_gain=0.7293, best_fitness_margin_over_best_baseline=0.01982, mcts_gain=0.7492, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0.04167 | 9d0fe2b ⚠dirty |
| `4035bd57` | his3_dim5_8 | budget=7, dimension=5 | best_baseline_gain=0.6957, best_fitness_margin_over_best_baseline=0.0102, mcts_gain=0.7059, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0.02667 | 9d0fe2b ⚠dirty |
| `24878673` | his3_dim5_8 | budget=6, dimension=5 | best_baseline_gain=0.6663, best_fitness_margin_over_best_baseline=0, mcts_gain=0.6663, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0 | 9d0fe2b ⚠dirty |
| `75d3d83f` | his3_dim5_8 | budget=8, dimension=4 | best_baseline_gain=0.844, best_fitness_margin_over_best_baseline=-0.002693, mcts_gain=0.8413, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=-0.008333 | 9d0fe2b ⚠dirty |
| `b038ade8` | his3_dim5_8 | budget=6, dimension=4 | best_baseline_gain=0.7459, best_fitness_margin_over_best_baseline=0.0131, mcts_gain=0.759, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0.03 | 9d0fe2b ⚠dirty |
| `60a46b2a` | his3_dim5_8 | budget=5, dimension=4 | best_baseline_gain=0.6952, best_fitness_margin_over_best_baseline=0, mcts_gain=0.6952, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=0 | 9d0fe2b ⚠dirty |
| `b4716c08` | his3_dim5_8 | budget=4, dimension=4 | best_baseline_gain=0.5568, best_fitness_margin_over_best_baseline=0.02138, mcts_gain=0.5782, n_hypercubes=120, optimum_hit_rate_margin_over_best_baseline=-0.001667 | 9d0fe2b ⚠dirty |

## Phase 7 — Ablations and robustness

### 7.1 — Required ablations · `complete`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `6781984d` | abl_pooling | against=registered_residue, arm=registered_pooled, assay=PHOT_CHLRE_Chen_2023 | delta_over_seed_sd=9.766, n_seeds=3, one_step_delta=-0.008213, one_step_vs_identity=0.02749, rank_preserved_delta=0.4317, rank_preserved_sd=0.02726, rank_preserved_vs_input=0.6671 | 9f5757b |
| `272c70fb` | abl_sigreg | against=registered, arm=sigreg_off, assay=D7PM05_CLYGR_Somermeyer_2022 | delta_over_seed_sd=0.2176, n_seeds=3, one_step_delta=-0.006756, one_step_vs_identity=0.00813, rank_preserved_delta=0.00683, rank_preserved_sd=0.01915, rank_preserved_vs_input=0.05918 | 9f5757b |
| `a8719e40` | abl_inverse_head | against=registered, arm=inverse_off, assay=D7PM05_CLYGR_Somermeyer_2022 | delta_over_seed_sd=42.3, n_seeds=3, one_step_delta=0.4593, one_step_vs_identity=0.4742, rank_preserved_delta=1.395, rank_preserved_sd=0.02165, rank_preserved_vs_input=1.447 | 9f5757b |
| `d5db5b73` | abl_ema | against=registered, arm=ema, assay=D7PM05_CLYGR_Somermeyer_2022 | delta_over_seed_sd=3.283, n_seeds=3, one_step_delta=0.01734, one_step_vs_identity=0.03222, rank_preserved_delta=0.08928, rank_preserved_sd=0.01102, rank_preserved_vs_input=0.1416 | 9f5757b |
| `1540987b` | abl_sigreg | against=registered, arm=contrastive, assay=D7PM05_CLYGR_Somermeyer_2022 | delta_over_seed_sd=-1.297, n_seeds=3, one_step_delta=0.9804, one_step_vs_identity=0.9953, rank_preserved_delta=-0.03228, rank_preserved_sd=0.001259, rank_preserved_vs_input=0.02007 | 9f5757b |
| `f809ee0c` | abl_trust_region | metric=realised gain fraction, and predicted-fitness inflation, status=harvested | arm_0=0.4353, arm_1=1, arm_2=0.5825, arm_3=0.397, arm_4=-0.7904, arm_5=-0.2081, arm_spread=1.79 | 9f5757b |
| `6a5f11eb` | abl_backbone | metric=spearman_mean over H1's 11 assays; positional rank in Step 1.3, status=harvested | arm_0=0.4437, arm_1=0.4195, arm_2=0.4102, arm_3=0.5247, arm_4=0.1969, arm_5=0.2651, arm_spread=0.3278 | 9f5757b |
| `35e5df0a` | abl_static_context | metric=spearman_mean over H1's 11 assays, status=harvested | arm_0=0.5741, arm_1=0.5586, arm_spread=0.01553 | 9f5757b |
| `250fcb30` | abl_eta | metric=epistemic_advantage_over_eta0 (best eta minus eta=0, fixed eta=1), status=harvested | arm_0=0, arm_1=0, arm_2=0.01118, arm_3=1, arm_spread=1 | 9f5757b |
| `87387bca` | abl_sampling_steps | metric=few_step_fidelity (K=4 against the many-step reference), status=harvested | arm_0=0.03854, arm_1=51.18, arm_2=-55.15, arm_spread=106.3 | 9f5757b |
| `31807579` | abl_dynamics | metric=error_growth_slope over a rollout; reward correlation at the end of it, status=harvested | arm_0=-0.0009558, arm_1=0.05064, arm_2=0.9563, arm_3=0.6186, arm_4=3, arm_spread=3.001 | 9f5757b |

### 7.2 — Seeds and variance **[GATE]** · `complete`
- Verdict: **go** (2026-11-30T23:13:37+00:00) min_seeds_on_headline = 3 against a registered floor of 3. Every one of the 32 registered headline numbers now rests on at least three seeds, closing the last five (Step 3.2's) with a 6-assay x 3-seed replication on the registered per-residue state. Two qualifications belong with this go and are in results/seeds_variance.md: the minimum EXCLUDES 4.2/error_growth_slope_ratio, which was never measured and would fail this gate if counted as zero; and the seeds behind steps 2.2 and 2.4 are split seeds, not training seeds. The step also produced a substantive negative result it was not required to produce: 2.4/zeroshot_feature_margin's recorded PASS (0.0546) does not survive re-seeding (0.0463 +/- 0.0051, 1/5 seeds clear, the clearing seed being the registered one), and that PASS is withdrawn in PREREGISTRATION.md's amendment table. Reproducibility: 709/709 epistasis values and 146/146 H1 values identical on re-run, 4 of 5 DATA_REGISTER hashes verified.
- ✅ `min_seeds_on_headline >= 3` → observed `3`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `15043e8a` | reproducibility_check | from_commit=83042ee, scope=all CPU producers behind the claim, steps=1.1,5.1,5.2,6.1-6.4 | correlation_with_additive_max=0.7868, files_byte_identical=4, greedy_optimum_hit_rate_min=0, keys_compared=4322, max_abs_diff_phase5_synthetic=3.331e-16, max_rel_diff_phase5_synthetic=1.129e-15, nonadditive_variance_fraction_max=0.9723, steps_reproduced=7, substantive_differences=0, surrogate_exact_trpb4_fitness_margin=-0.018 | 83042ee ⚠dirty |
| `e0e8b226` | reproducibility_check | from_commit=c9b2a15, scope=phase 6 end-to-end, steps=6.1-6.4 | correlation_with_additive_max=0.7868, files_byte_identical=4, keys_6_1_trust_region=507, keys_6_2_h3=706, keys_6_3_h4=887, keys_6_4_horizon=695, keys_compared=2795, keys_differing=0, steps_reproduced=4, surrogate_exact_trpb4_fitness_margin=-0.018, surrogate_exact_trpb4_hit_margin=0 | 83042ee |
| `dbc46132` | seed_replication | scope=every metric with a threshold in plan.yaml, supersedes=the census recorded before Step 3.2 was re-seeded | h1_n_split_seeds=5, h1_spearman_mean_over_seeds=0.5238, h1_spearman_sd_over_seeds=0.007492, min_seeds_on_headline=3, n_deterministic_verified=2, n_headline_numbers=32, n_not_measured=1 | fe34378 ⚠dirty |
| `f6e8fdfa` | reproducibility_check | git_sha=8756104e, target=manifest, tree_dirty=True | reproduced=0 | 9f5757b |
| `11fa9d63` | reproducibility_check | git_sha=8756104e, target=h1, tree_dirty=True | max_abs_diff=0, max_rel_diff=0, n_values_compared=146, reproduced=1 | 9f5757b |
| `dd329ac3` | reproducibility_check | git_sha=8756104e, target=epistasis, tree_dirty=True | max_abs_diff=0, max_rel_diff=0, n_values_compared=709, reproduced=1 | 9f5757b |
| `b55d9eab` | reproducibility_check | git_sha=8756104e, target=firewall, tree_dirty=True | reproduced=1 | 9f5757b |
| `1b809a07` | seed_replication | scope=every metric with a threshold in plan.yaml | h1_n_split_seeds=5, h1_spearman_mean_over_seeds=0.5238, h1_spearman_sd_over_seeds=0.007492, min_seeds_on_headline=0, n_deterministic_verified=2, n_headline_numbers=32, n_not_measured=4 | 9f5757b |

## Phase 8 — Paper

### 8.1 — Decide the claim from the outcomes · `not-started`
- Verdict: **go** (2026-12-01T07:24:59+00:00) Claim chosen and outline written: results/claim.md. The registered five-row decision table has NO row for the observed outcome set (H1 re-scoped, H2 fail, H3 fail, H4 not-decidable/fail, no-collapse re-scoped, headroom confirmed), and the nearest row -- 'H1 fails, do not write the paper' -- is wrong because the completed pipeline clears all four H1 clauses. So the table gains a sixth row rather than being bent; an amendment for an outcome it failed to anticipate, not a bar moved after a result missed it. THE CLAIM: on real combinatorial protein landscapes the planning advantage is bounded by SURROGATE FITNESS ACCURACY, not by search, and the standard planner-versus-baseline comparison cannot tell the two apart. It is bracketed from both sides and both halves reproduce byte-identically from committed code: the planner is not broken (Phase 5 crosses reciprocal sign epistasis on synthetic Potts landscapes) and the search is not the limit (6.3's surrogate_exact enumeration ceiling, which bounds ANY planner inside the learned surrogate, clears neither decisive H4 bar either). That moves the finding from 'our planner did not win' to 'nothing that searches this surrogate can win'. Contributions in order: the decomposition; the trajectory benchmark and its firewall (7 leaks, 3 unanticipated, 0 residual over 210 assays); 33 pre-registered thresholds reported in full including the one that proved unreadable; negative results with mechanisms; the open framework. The claim survived the SIGReg sweep unchanged -- the sweep moved one supporting bullet, from 'the latent collapse is architectural' to 'it was a hyperparameter 30x too small, here is the dose-response' -- because H2/H3/H4 were measured on the GP surrogate, not on World Model B's latent. Written and committed BEFORE the sweep's last 15 cells existed, with the addendum dated separately.

### 8.2 — Venue · `not-started`
- Verdict: **go** (2026-12-01T06:03:28+00:00) ICLR 2027 workshop track, suggested contribution deadline 1 Feb 2027, mandatory accepted-paper notification 26 Feb 2027 AoE, workshops 29-30 Apr 2027 (iclr.cc/Conferences/2027/CallForWorkshops, read 2026-12-01). Nine weeks out; matches the registered 'workshop first, fast feedback, low cost for a negative result'. MLCB 2027 queued as the archival home for the benchmark -- 8-page full-paper track with an opt-in PMLR section (MLCB2025 = PMLR v311); 2027 dates unpublished, 2026 closed 3/5 July for a 16-17 Nov meeting, so expect approx July 2027. REJECTED: ICML 2027 (abstract 14 Jan, paper 22 Jan 2027) -- 7 weeks and the wrong first venue for a pre-registered negative result; ICLR 2027 main track -- closed 25 Sep 2026; Nature-family -- out of reach as registered, now confirmed from outside, MULTI-evolve reached Science WITH wet-lab validation and this project has none. ONE OPEN ACTION WITH A DATE: ICLR 2027's accepted-workshop list publishes 7 Dec 2026; read it then and pick the workshop. If no biomolecular-design workshop is accepted, MLCB 2027 becomes primary. QUARTERLY LITERATURE RE-CHECK DISCHARGED, and it verified the pre-registration rather than undermining it: MULTI-evolve is now Science, 19 Feb 2026, DOI 10.1126/science.aea1820, and it succeeds by MEASURING pairwise epistasis rather than predicting it -- the same conclusion as this project's, from the opposite direction. Cerebra IS real and IS verified: Cerebra-Epistasis, bioRxiv 2026.09.24.753701, whose Results text reports the exact band PREREGISTRATION.md grounds H1's 0.55 bar on (0.65 itself vs Kermut 0.62, MULTI-evolve 0.61, ProteinNPT 0.56) on a Low-N higher-order extrapolation benchmark matching this project's registered protocol verbatim. So the bar H1 failed was grounded in a traceable band, and this project independently reproduced its nearest baseline (Kermut-sequence +0.631 vs published +0.614). The field also moved again: Cerebra-Epistasis reports 0.55 vs Kermut 0.35 and MULTI-evolve 0.19 on a held-out-2M epistasis benchmark. StructEvo remains a preprint only, arXiv 2609.39048. Detail: results/claim.md Part 3.

### 8.3 — Rescope options · `blocked`
- Verdict: **rescope** (2026-12-01T06:00:04+00:00) Option (a), benchmark + pre-registered negative result, is TAKEN -- but for a different reason than registered, and the difference is the result. (a) was registered as the honest paper 'if epistasis headroom is small'. Headroom is NOT small: nonadditive variance fraction reaches 0.9723 and greedy optimum hit rate falls to 0.00 (Step 1.1, go). The headroom is real and the surrogate cannot reach it. (b) the library/distribution formulation is NOT taken: it changes the objective while keeping the same learned surrogate, and Step 6.3's surrogate_exact enumeration ceiling already clears neither H4 bar inside that surrogate, so a distribution-valued objective hits the same wall after another full phase. (c) MolDreamer/CellDreamer is NOT taken as a rescope -- it shares no data, encoder, firewall or results, needs its own pre-registration, and taking it now would abandon a completed reportable result; recorded instead as the recommended next project. Full reasoning and evidence: results/claim.md Part 2.

### 8.4 — Reproducibility package · `complete`

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `70bde816` | repro_package | commit=68dd708, plan_sha=0c95b5b7dae2 | claim_citations_resolved=17, data_register_published=1, disclosures_recorded=6, gates_registered=9, model_card_rewritten=1, plan_steps=34, prereg_published=1, runs_against_older_plan=223, runs_from_dirty_tree=334, runs_in_ledger=382, scripts=93, test_files=26, tests_passing=461, tests_skipped=4, thresholds_registered=33 | 68dd708 ⚠dirty |
| `3a2717d0` | licence_clearance | compiled=2026-12-01, scope=release dependency path | blocks_contribution_4=0, components_cleared=7, components_excluded_on_licence=3, gpl3_dependencies=2, license_file_present=1, open_items=1, registered_risks_closed=2, third_party_files_redistributed=0 | 68dd708 ⚠dirty |

## Phase 9 — Evaluation methodology (added 2026-12-02)

### 9.1 — What accuracy does planning actually need? · `complete`
- Verdict: **go** (2026-12-02T02:11:08+00:00) Planning's accuracy requirement now has an axis and a number, which Step 8.1's 'bounded by surrogate accuracy' did not. AXIS: precision@k, not global Spearman. A surrogate whose top-100 holds 5-10 of the true top-100 beats both greedy and the additive null on GB1, TrpB4 and TEV, while global rho SATURATES -- at 0.99 the optimum is still found only 0-20% of the time. NUMBER: translating the dimension sweep's bar on the same surrogates and landscapes, rho 0.50 buys precision@100 ~0.11, rho 0.80 buys ~0.35, rho 0.95 buys ~0.67, and the mapping barely moves with size. So planning needs precision@100 ~ 0.35. The planner's own GP sits at 0.047 with two assays at exactly 0.000. ALSO RECORDED, because it changes which baseline matters: the additive null beats greedy under a fixed budget on every landscape (GB1 at B=100, 5.075 against 4.046), because greedy pays 76 oracle reads per step. Beating greedy is easy and means nothing. A first version of the second surrogate family was wrong and its numbers are discarded -- heteroscedastic noise vanishing toward the top inverts at low rho and returned sub-wild-type fitness; parameterising precision@B directly avoids it. Detail: results/surrogate_fidelity.md, results/precision_translation.md.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `26dca912` | precision_translation | n_sites=32, rho=0.95 | precision_at_100=0.7033 | a700050 |
| `78411126` | precision_translation | n_sites=32, rho=0.8 | precision_at_100=0.35 | a700050 |
| `75e83445` | precision_translation | n_sites=32, rho=0.5 | precision_at_100=0.11 | a700050 |
| `80c5195c` | precision_translation | n_sites=16, rho=0.95 | precision_at_100=0.6433 | a700050 |
| `b103b4ac` | precision_translation | n_sites=16, rho=0.8 | precision_at_100=0.3433 | a700050 |
| `e92e4785` | precision_translation | n_sites=16, rho=0.5 | precision_at_100=0.11 | a700050 |
| `49d2e0b7` | precision_translation | n_sites=8, rho=0.95 | precision_at_100=0.6667 | a700050 |
| `38d3f398` | precision_translation | n_sites=8, rho=0.8 | precision_at_100=0.38 | a700050 |
| `0246e94a` | precision_translation | n_sites=8, rho=0.5 | precision_at_100=0.1167 | a700050 |
| `f247f3f3` | precision_translation | n_sites=4, rho=0.95 | precision_at_100=0.67 | a700050 |
| `5b5de245` | precision_translation | n_sites=4, rho=0.8 | precision_at_100=0.39 | a700050 |
| `16e0f598` | precision_translation | n_sites=4, rho=0.5 | precision_at_100=0.1067 | a700050 |
| `0a599408` | fidelity_sweep | budget=300, family=topk, landscape=TEV, level=1.0 | additive_null=0.5373, best_found=1.404, greedy=0.5576, hit_rate=1, optimum=1.404 | a700050 |
| `529ba8ab` | fidelity_sweep | budget=300, family=topk, landscape=TEV, level=0.5 | additive_null=0.5373, best_found=1.361, greedy=0.5576, hit_rate=0.8, optimum=1.404 | a700050 |
| `124df537` | fidelity_sweep | budget=300, family=topk, landscape=TEV, level=0.2 | additive_null=0.5373, best_found=1.114, greedy=0.5576, hit_rate=0, optimum=1.404 | a700050 |
| `7d213421` | fidelity_sweep | budget=300, family=topk, landscape=TEV, level=0.1 | additive_null=0.5373, best_found=1.078, greedy=0.5576, hit_rate=0.2, optimum=1.404 | a700050 |
| `19491e91` | fidelity_sweep | budget=300, family=topk, landscape=TEV, level=0.05 | additive_null=0.5373, best_found=1.006, greedy=0.5576, hit_rate=0, optimum=1.404 | a700050 |
| `4eeb88eb` | fidelity_sweep | budget=300, family=topk, landscape=TEV, level=0.02 | additive_null=0.5373, best_found=0.6751, greedy=0.5576, hit_rate=0, optimum=1.404 | a700050 |
| `110c28ba` | fidelity_sweep | budget=300, family=topk, landscape=TEV, level=0.0 | additive_null=0.5373, best_found=0.4026, greedy=0.5576, hit_rate=0, optimum=1.404 | a700050 |
| `2dc4d41a` | fidelity_sweep | budget=300, family=uniform, landscape=TEV, level=0.99 | additive_null=0.5373, best_found=1.105, greedy=0.5576, hit_rate=0.2, optimum=1.404 | a700050 |
| `cfabb9e4` | fidelity_sweep | budget=300, family=uniform, landscape=TEV, level=0.95 | additive_null=0.5373, best_found=0.7951, greedy=0.5576, hit_rate=0, optimum=1.404 | a700050 |
| `17f01bd9` | fidelity_sweep | budget=300, family=uniform, landscape=TEV, level=0.9 | additive_null=0.5373, best_found=0.9739, greedy=0.5576, hit_rate=0, optimum=1.404 | a700050 |
| `027b5776` | fidelity_sweep | budget=300, family=uniform, landscape=TEV, level=0.8 | additive_null=0.5373, best_found=0.8941, greedy=0.5576, hit_rate=0, optimum=1.404 | a700050 |
| `4332ee6a` | fidelity_sweep | budget=300, family=uniform, landscape=TEV, level=0.7 | additive_null=0.5373, best_found=0.9644, greedy=0.5576, hit_rate=0, optimum=1.404 | a700050 |
| `fefdc23e` | fidelity_sweep | budget=300, family=uniform, landscape=TEV, level=0.6 | additive_null=0.5373, best_found=0.829, greedy=0.5576, hit_rate=0, optimum=1.404 | a700050 |
| `87a43f14` | fidelity_sweep | budget=300, family=uniform, landscape=TEV, level=0.5 | additive_null=0.5373, best_found=0.7765, greedy=0.5576, hit_rate=0, optimum=1.404 | a700050 |
| `c8cda6b8` | fidelity_sweep | budget=300, family=uniform, landscape=TEV, level=0.3 | additive_null=0.5373, best_found=0.7659, greedy=0.5576, hit_rate=0.2, optimum=1.404 | a700050 |
| `806f0c7d` | fidelity_sweep | budget=100, family=topk, landscape=TEV, level=1.0 | additive_null=0.5373, best_found=1.404, greedy=0.5373, hit_rate=1, optimum=1.404 | a700050 |
| `4bc6c4a6` | fidelity_sweep | budget=100, family=topk, landscape=TEV, level=0.5 | additive_null=0.5373, best_found=1.353, greedy=0.5373, hit_rate=0.8, optimum=1.404 | a700050 |
| `88428099` | fidelity_sweep | budget=100, family=topk, landscape=TEV, level=0.2 | additive_null=0.5373, best_found=1.179, greedy=0.5373, hit_rate=0.2, optimum=1.404 | a700050 |
| `32998a71` | fidelity_sweep | budget=100, family=topk, landscape=TEV, level=0.1 | additive_null=0.5373, best_found=1.143, greedy=0.5373, hit_rate=0.2, optimum=1.404 | a700050 |
| `adc661a2` | fidelity_sweep | budget=100, family=topk, landscape=TEV, level=0.05 | additive_null=0.5373, best_found=1.119, greedy=0.5373, hit_rate=0.2, optimum=1.404 | a700050 |
| `dabdcc70` | fidelity_sweep | budget=100, family=topk, landscape=TEV, level=0.02 | additive_null=0.5373, best_found=0.811, greedy=0.5373, hit_rate=0, optimum=1.404 | a700050 |
| `665e7d1b` | fidelity_sweep | budget=100, family=topk, landscape=TEV, level=0.0 | additive_null=0.5373, best_found=0.3514, greedy=0.5373, hit_rate=0, optimum=1.404 | a700050 |
| `7334ac67` | fidelity_sweep | budget=100, family=uniform, landscape=TEV, level=0.99 | additive_null=0.5373, best_found=0.9412, greedy=0.5373, hit_rate=0.2, optimum=1.404 | a700050 |
| `7d74d378` | fidelity_sweep | budget=100, family=uniform, landscape=TEV, level=0.95 | additive_null=0.5373, best_found=0.6948, greedy=0.5373, hit_rate=0, optimum=1.404 | a700050 |
| `f081512d` | fidelity_sweep | budget=100, family=uniform, landscape=TEV, level=0.9 | additive_null=0.5373, best_found=0.62, greedy=0.5373, hit_rate=0, optimum=1.404 | a700050 |
| `d0c9033d` | fidelity_sweep | budget=100, family=uniform, landscape=TEV, level=0.8 | additive_null=0.5373, best_found=0.8819, greedy=0.5373, hit_rate=0, optimum=1.404 | a700050 |
| `1b94fec2` | fidelity_sweep | budget=100, family=uniform, landscape=TEV, level=0.7 | additive_null=0.5373, best_found=0.9238, greedy=0.5373, hit_rate=0, optimum=1.404 | a700050 |
| `61ceaf5b` | fidelity_sweep | budget=100, family=uniform, landscape=TEV, level=0.6 | additive_null=0.5373, best_found=0.7613, greedy=0.5373, hit_rate=0, optimum=1.404 | a700050 |
| `3e01b6a6` | fidelity_sweep | budget=100, family=uniform, landscape=TEV, level=0.5 | additive_null=0.5373, best_found=0.6234, greedy=0.5373, hit_rate=0, optimum=1.404 | a700050 |
| `73faef62` | fidelity_sweep | budget=100, family=uniform, landscape=TEV, level=0.3 | additive_null=0.5373, best_found=0.5378, greedy=0.5373, hit_rate=0, optimum=1.404 | a700050 |
| `fa10b7c7` | fidelity_sweep | budget=300, family=topk, landscape=TrpB4, level=1.0 | additive_null=0.7529, best_found=1, greedy=0.7529, hit_rate=1, optimum=1 | a700050 |
| `f9b9bfa9` | fidelity_sweep | budget=300, family=topk, landscape=TrpB4, level=0.5 | additive_null=0.7529, best_found=0.943, greedy=0.7529, hit_rate=0.4, optimum=1 | a700050 |
| `29ae28c4` | fidelity_sweep | budget=300, family=topk, landscape=TrpB4, level=0.2 | additive_null=0.7529, best_found=0.9511, greedy=0.7529, hit_rate=0.6, optimum=1 | a700050 |
| `cd8ae7c5` | fidelity_sweep | budget=300, family=topk, landscape=TrpB4, level=0.1 | additive_null=0.7529, best_found=0.8313, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `6804f3cb` | fidelity_sweep | budget=300, family=topk, landscape=TrpB4, level=0.05 | additive_null=0.7529, best_found=0.7992, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `393ed427` | fidelity_sweep | budget=300, family=topk, landscape=TrpB4, level=0.02 | additive_null=0.7529, best_found=0.7935, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `21b303e5` | fidelity_sweep | budget=300, family=topk, landscape=TrpB4, level=0.0 | additive_null=0.7529, best_found=0.3762, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `0ff985dd` | fidelity_sweep | budget=300, family=uniform, landscape=TrpB4, level=0.99 | additive_null=0.7529, best_found=0.8872, greedy=0.7529, hit_rate=0.2, optimum=1 | a700050 |
| `a14f2db5` | fidelity_sweep | budget=300, family=uniform, landscape=TrpB4, level=0.95 | additive_null=0.7529, best_found=0.8751, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `bdcb0c4b` | fidelity_sweep | budget=300, family=uniform, landscape=TrpB4, level=0.9 | additive_null=0.7529, best_found=0.7758, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `71e10dcf` | fidelity_sweep | budget=300, family=uniform, landscape=TrpB4, level=0.8 | additive_null=0.7529, best_found=0.7463, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `a3b1124c` | fidelity_sweep | budget=300, family=uniform, landscape=TrpB4, level=0.7 | additive_null=0.7529, best_found=0.7088, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `3c48de0f` | fidelity_sweep | budget=300, family=uniform, landscape=TrpB4, level=0.6 | additive_null=0.7529, best_found=0.7251, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `0ea623ac` | fidelity_sweep | budget=300, family=uniform, landscape=TrpB4, level=0.5 | additive_null=0.7529, best_found=0.7092, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `5c2c25e7` | fidelity_sweep | budget=300, family=uniform, landscape=TrpB4, level=0.3 | additive_null=0.7529, best_found=0.6491, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `a9e75ca1` | fidelity_sweep | budget=100, family=topk, landscape=TrpB4, level=1.0 | additive_null=0.7491, best_found=1, greedy=0.7529, hit_rate=1, optimum=1 | a700050 |
| `2ea8d4eb` | fidelity_sweep | budget=100, family=topk, landscape=TrpB4, level=0.5 | additive_null=0.7491, best_found=0.9554, greedy=0.7529, hit_rate=0.4, optimum=1 | a700050 |
| `e3f3dfcf` | fidelity_sweep | budget=100, family=topk, landscape=TrpB4, level=0.2 | additive_null=0.7491, best_found=0.9573, greedy=0.7529, hit_rate=0.4, optimum=1 | a700050 |
| `8ea5d738` | fidelity_sweep | budget=100, family=topk, landscape=TrpB4, level=0.1 | additive_null=0.7491, best_found=0.8524, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `0153c553` | fidelity_sweep | budget=100, family=topk, landscape=TrpB4, level=0.05 | additive_null=0.7491, best_found=0.7946, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `90e034ad` | fidelity_sweep | budget=100, family=topk, landscape=TrpB4, level=0.02 | additive_null=0.7491, best_found=0.8148, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `9b8d06cf` | fidelity_sweep | budget=100, family=topk, landscape=TrpB4, level=0.0 | additive_null=0.7491, best_found=0.3953, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `0f4b47f7` | fidelity_sweep | budget=100, family=uniform, landscape=TrpB4, level=0.99 | additive_null=0.7491, best_found=0.8478, greedy=0.7529, hit_rate=0.2, optimum=1 | a700050 |
| `bb9dc9c2` | fidelity_sweep | budget=100, family=uniform, landscape=TrpB4, level=0.95 | additive_null=0.7491, best_found=0.8502, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `24803350` | fidelity_sweep | budget=100, family=uniform, landscape=TrpB4, level=0.9 | additive_null=0.7491, best_found=0.7367, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `94797be0` | fidelity_sweep | budget=100, family=uniform, landscape=TrpB4, level=0.8 | additive_null=0.7491, best_found=0.7182, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `33e2375a` | fidelity_sweep | budget=100, family=uniform, landscape=TrpB4, level=0.7 | additive_null=0.7491, best_found=0.6657, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `a429ae0e` | fidelity_sweep | budget=100, family=uniform, landscape=TrpB4, level=0.6 | additive_null=0.7491, best_found=0.6849, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `82daf9aa` | fidelity_sweep | budget=100, family=uniform, landscape=TrpB4, level=0.5 | additive_null=0.7491, best_found=0.65, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `61cac86a` | fidelity_sweep | budget=100, family=uniform, landscape=TrpB4, level=0.3 | additive_null=0.7491, best_found=0.5904, greedy=0.7529, hit_rate=0, optimum=1 | a700050 |
| `8e247f2d` | fidelity_sweep | budget=300, family=topk, landscape=GB1, level=1.0 | additive_null=7.229, best_found=8.762, greedy=5.772, hit_rate=1, optimum=8.762 | a700050 |
| `f434198d` | fidelity_sweep | budget=300, family=topk, landscape=GB1, level=0.5 | additive_null=7.229, best_found=8.332, greedy=5.772, hit_rate=0.4, optimum=8.762 | a700050 |
| `d9faabb2` | fidelity_sweep | budget=300, family=topk, landscape=GB1, level=0.2 | additive_null=7.229, best_found=7.955, greedy=5.772, hit_rate=0.2, optimum=8.762 | a700050 |
| `2ac2b42a` | fidelity_sweep | budget=300, family=topk, landscape=GB1, level=0.1 | additive_null=7.229, best_found=7.588, greedy=5.772, hit_rate=0, optimum=8.762 | a700050 |
| `58c8f03b` | fidelity_sweep | budget=300, family=topk, landscape=GB1, level=0.05 | additive_null=7.229, best_found=6.056, greedy=5.772, hit_rate=0, optimum=8.762 | a700050 |
| `b42ef909` | fidelity_sweep | budget=300, family=topk, landscape=GB1, level=0.02 | additive_null=7.229, best_found=5.421, greedy=5.772, hit_rate=0, optimum=8.762 | a700050 |
| `decb095b` | fidelity_sweep | budget=300, family=topk, landscape=GB1, level=0.0 | additive_null=7.229, best_found=2.9, greedy=5.772, hit_rate=0, optimum=8.762 | a700050 |
| `2a2a8c7f` | fidelity_sweep | budget=300, family=uniform, landscape=GB1, level=0.99 | additive_null=7.229, best_found=7.283, greedy=5.772, hit_rate=0.2, optimum=8.762 | a700050 |
| `311b554d` | fidelity_sweep | budget=300, family=uniform, landscape=GB1, level=0.95 | additive_null=7.229, best_found=6.808, greedy=5.772, hit_rate=0, optimum=8.762 | a700050 |
| `6dee91f1` | fidelity_sweep | budget=300, family=uniform, landscape=GB1, level=0.9 | additive_null=7.229, best_found=6.609, greedy=5.772, hit_rate=0, optimum=8.762 | a700050 |
| `2afe6dce` | fidelity_sweep | budget=300, family=uniform, landscape=GB1, level=0.8 | additive_null=7.229, best_found=5.733, greedy=5.772, hit_rate=0, optimum=8.762 | a700050 |
| `bfc3e0fa` | fidelity_sweep | budget=300, family=uniform, landscape=GB1, level=0.7 | additive_null=7.229, best_found=5.218, greedy=5.772, hit_rate=0, optimum=8.762 | a700050 |
| `d0e6ad7d` | fidelity_sweep | budget=300, family=uniform, landscape=GB1, level=0.6 | additive_null=7.229, best_found=5.779, greedy=5.772, hit_rate=0, optimum=8.762 | a700050 |
| `dedbd8f1` | fidelity_sweep | budget=300, family=uniform, landscape=GB1, level=0.5 | additive_null=7.229, best_found=5.383, greedy=5.772, hit_rate=0, optimum=8.762 | a700050 |
| `5b1ac543` | fidelity_sweep | budget=300, family=uniform, landscape=GB1, level=0.3 | additive_null=7.229, best_found=4.626, greedy=5.772, hit_rate=0, optimum=8.762 | a700050 |
| `1dad139e` | fidelity_sweep | budget=100, family=topk, landscape=GB1, level=1.0 | additive_null=5.075, best_found=8.762, greedy=4.046, hit_rate=1, optimum=8.762 | a700050 |
| `dce30e74` | fidelity_sweep | budget=100, family=topk, landscape=GB1, level=0.5 | additive_null=5.075, best_found=8.619, greedy=4.046, hit_rate=0.8, optimum=8.762 | a700050 |
| `9ddfea0c` | fidelity_sweep | budget=100, family=topk, landscape=GB1, level=0.2 | additive_null=5.075, best_found=7.935, greedy=4.046, hit_rate=0.4, optimum=8.762 | a700050 |
| `bde4d709` | fidelity_sweep | budget=100, family=topk, landscape=GB1, level=0.1 | additive_null=5.075, best_found=6.961, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |
| `d08abae2` | fidelity_sweep | budget=100, family=topk, landscape=GB1, level=0.05 | additive_null=5.075, best_found=6.746, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |
| `9d7eeea3` | fidelity_sweep | budget=100, family=topk, landscape=GB1, level=0.02 | additive_null=5.075, best_found=6.151, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |
| `9306df9b` | fidelity_sweep | budget=100, family=topk, landscape=GB1, level=0.0 | additive_null=5.075, best_found=2.965, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |
| `91da4e1f` | fidelity_sweep | budget=100, family=uniform, landscape=GB1, level=0.99 | additive_null=5.075, best_found=6.573, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |
| `6ce0cc80` | fidelity_sweep | budget=100, family=uniform, landscape=GB1, level=0.95 | additive_null=5.075, best_found=6.475, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |
| `6e243f2f` | fidelity_sweep | budget=100, family=uniform, landscape=GB1, level=0.9 | additive_null=5.075, best_found=4.986, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |
| `6e0e24ec` | fidelity_sweep | budget=100, family=uniform, landscape=GB1, level=0.8 | additive_null=5.075, best_found=5.038, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |
| `ba8a806a` | fidelity_sweep | budget=100, family=uniform, landscape=GB1, level=0.7 | additive_null=5.075, best_found=4.65, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |
| `9a959588` | fidelity_sweep | budget=100, family=uniform, landscape=GB1, level=0.6 | additive_null=5.075, best_found=4.165, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |
| `45227d01` | fidelity_sweep | budget=100, family=uniform, landscape=GB1, level=0.5 | additive_null=5.075, best_found=4.274, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |
| `706ad934` | fidelity_sweep | budget=100, family=uniform, landscape=GB1, level=0.3 | additive_null=5.075, best_found=3.999, greedy=4.046, hit_rate=0, optimum=8.762 | a700050 |

### 9.2 — Is the bar reachable, and does the metric pick the right model? · `complete`
- Verdict: **go** (2026-12-02T02:11:08+00:00) TWO RESULTS. The bar is reachable without a neural network: a pairwise one-hot ridge on ~2,076 measurements reaches precision@100 of 0.227 on GB1 and 0.177 on TrpB4, against the 0.10 that 9.1 finds sufficient, and 0.503 at 8,000 measurements. So the honest baseline for anything built next is the pairwise interaction model, roughly 5x stronger than the additive null Phase 6 compared against. AND THE METRIC THE PROJECT GATED ON SELECTS THE WRONG MODEL CLASS. On GB1 at N=2000 the additive model wins on global rho by 0.196 (0.495 against 0.299) and loses on precision@100 by 3x (0.077 against 0.227); same inversion on TrpB4. Across all 36 primary configurations the two metrics correlate +0.135, so this is NOT a general anti-correlation and within a model class more accuracy does help -- the failure is specifically in model SELECTION, which is what Step 2.2's gate did, and it is how H1 passes at 0.574 while surrogate_exact finds nothing. Top-weighting substitutes for capacity rather than adding to it (gamma=5 lifts additive 0.077 to 0.183 and moves pairwise 0.227 to 0.207), so it is dropped. A correction is recorded in the probe: a first version read landscapes from the raw CSV and missed the registered TEV depth filter, scoring full-depth TEV at 0.000 everywhere and concluding it was unlearnable; that was read noise, and every landscape now comes from load_campaign so registered data rules apply by construction. Detail: results/reward_precision.md.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `4795e337` | metric_inversion | landscape=TrpB4, n_extra=2000 | precision_additive=0.08333, precision_favours_pairwise_by=0.09333, precision_pairwise=0.1767, rho_additive=0.2566, rho_favours_additive_by=0.04991, rho_pairwise=0.2067 | a700050 |
| `3d8a4195` | metric_inversion | landscape=GB1, n_extra=2000 | precision_additive=0.07667, precision_favours_pairwise_by=0.15, precision_pairwise=0.2267, rho_additive=0.4946, rho_favours_additive_by=0.1956, rho_pairwise=0.299 | a700050 |
| `78d2fc97` | precision_probe | gamma=5.0, landscape=ParD3, model=pairwise, n_extra=2000 | n_train=2058, precision_at_100=0.55, spearman=0.9095 | a700050 |
| `d2177512` | precision_probe | gamma=2.0, landscape=ParD3, model=pairwise, n_extra=2000 | n_train=2058, precision_at_100=0.5533, spearman=0.9307 | a700050 |
| `7be1ae16` | precision_probe | gamma=0.0, landscape=ParD3, model=pairwise, n_extra=2000 | n_train=2058, precision_at_100=0.55, spearman=0.9381 | a700050 |
| `e61a2ece` | precision_probe | gamma=5.0, landscape=ParD3, model=additive, n_extra=2000 | n_train=2058, precision_at_100=0.6567, spearman=0.921 | a700050 |
| `fa840266` | precision_probe | gamma=2.0, landscape=ParD3, model=additive, n_extra=2000 | n_train=2058, precision_at_100=0.6133, spearman=0.9318 | a700050 |
| `ed55d000` | precision_probe | gamma=0.0, landscape=ParD3, model=additive, n_extra=2000 | n_train=2058, precision_at_100=0.5867, spearman=0.9332 | a700050 |
| `1dd61ac0` | precision_probe | gamma=5.0, landscape=ParD3, model=pairwise, n_extra=500 | n_train=558, precision_at_100=0.3967, spearman=0.886 | a700050 |
| `b9b4bf7f` | precision_probe | gamma=2.0, landscape=ParD3, model=pairwise, n_extra=500 | n_train=558, precision_at_100=0.41, spearman=0.9128 | a700050 |
| `d1263b3c` | precision_probe | gamma=0.0, landscape=ParD3, model=pairwise, n_extra=500 | n_train=558, precision_at_100=0.4167, spearman=0.9161 | a700050 |
| `3b7145dc` | precision_probe | gamma=5.0, landscape=ParD3, model=additive, n_extra=500 | n_train=558, precision_at_100=0.5267, spearman=0.8716 | a700050 |
| `bf7b2920` | precision_probe | gamma=2.0, landscape=ParD3, model=additive, n_extra=500 | n_train=558, precision_at_100=0.4933, spearman=0.9163 | a700050 |
| `b2cd4acd` | precision_probe | gamma=0.0, landscape=ParD3, model=additive, n_extra=500 | n_train=558, precision_at_100=0.4867, spearman=0.9197 | a700050 |
| `ef9e242e` | precision_probe | gamma=5.0, landscape=ParD3, model=pairwise, n_extra=0 | n_train=58, precision_at_100=0.12, spearman=0.5052 | a700050 |
| `004835b2` | precision_probe | gamma=2.0, landscape=ParD3, model=pairwise, n_extra=0 | n_train=58, precision_at_100=0.18, spearman=0.6071 | a700050 |
| `f6f56e57` | precision_probe | gamma=0.0, landscape=ParD3, model=pairwise, n_extra=0 | n_train=58, precision_at_100=0.21, spearman=0.6297 | a700050 |
| `f6578d30` | precision_probe | gamma=5.0, landscape=ParD3, model=additive, n_extra=0 | n_train=58, precision_at_100=0, spearman=0.4634 | a700050 |
| `bd4b3e92` | precision_probe | gamma=2.0, landscape=ParD3, model=additive, n_extra=0 | n_train=58, precision_at_100=0, spearman=0.5545 | a700050 |
| `ff199b7e` | precision_probe | gamma=0.0, landscape=ParD3, model=additive, n_extra=0 | n_train=58, precision_at_100=0, spearman=0.5273 | a700050 |
| `66117408` | precision_probe | gamma=5.0, landscape=TEV, model=pairwise, n_extra=2000 | n_train=2069, precision_at_100=0.1867, spearman=0.1469 | a700050 |
| `b3d74e8e` | precision_probe | gamma=2.0, landscape=TEV, model=pairwise, n_extra=2000 | n_train=2069, precision_at_100=0.23, spearman=0.1595 | a700050 |
| `75829b1b` | precision_probe | gamma=0.0, landscape=TEV, model=pairwise, n_extra=2000 | n_train=2069, precision_at_100=0.27, spearman=0.1694 | a700050 |
| `7b8f9bb7` | precision_probe | gamma=5.0, landscape=TEV, model=additive, n_extra=2000 | n_train=2069, precision_at_100=0.1733, spearman=0.1969 | a700050 |
| `d370091a` | precision_probe | gamma=2.0, landscape=TEV, model=additive, n_extra=2000 | n_train=2069, precision_at_100=0.2167, spearman=0.2107 | a700050 |
| `ef71d331` | precision_probe | gamma=0.0, landscape=TEV, model=additive, n_extra=2000 | n_train=2069, precision_at_100=0.23, spearman=0.2222 | a700050 |
| `df6d7e18` | precision_probe | gamma=5.0, landscape=TEV, model=pairwise, n_extra=500 | n_train=569, precision_at_100=0.13, spearman=0.1932 | a700050 |
| `7e4badf6` | precision_probe | gamma=2.0, landscape=TEV, model=pairwise, n_extra=500 | n_train=569, precision_at_100=0.1433, spearman=0.1897 | a700050 |
| `a3a110a9` | precision_probe | gamma=0.0, landscape=TEV, model=pairwise, n_extra=500 | n_train=569, precision_at_100=0.1333, spearman=0.1898 | a700050 |
| `49aecaf9` | precision_probe | gamma=5.0, landscape=TEV, model=additive, n_extra=500 | n_train=569, precision_at_100=0.1267, spearman=0.1972 | a700050 |
| `7cc9256b` | precision_probe | gamma=2.0, landscape=TEV, model=additive, n_extra=500 | n_train=569, precision_at_100=0.17, spearman=0.2084 | a700050 |
| `e7edd045` | precision_probe | gamma=0.0, landscape=TEV, model=additive, n_extra=500 | n_train=569, precision_at_100=0.1833, spearman=0.2114 | a700050 |
| `05f658c8` | precision_probe | gamma=5.0, landscape=TEV, model=pairwise, n_extra=0 | n_train=69, precision_at_100=0.1, spearman=0.1673 | a700050 |
| `1d49aacd` | precision_probe | gamma=2.0, landscape=TEV, model=pairwise, n_extra=0 | n_train=69, precision_at_100=0.12, spearman=0.1912 | a700050 |
| `28294a46` | precision_probe | gamma=0.0, landscape=TEV, model=pairwise, n_extra=0 | n_train=69, precision_at_100=0.13, spearman=0.1952 | a700050 |
| `05cc31b2` | precision_probe | gamma=5.0, landscape=TEV, model=additive, n_extra=0 | n_train=69, precision_at_100=0.08, spearman=0.1449 | a700050 |
| `90160698` | precision_probe | gamma=2.0, landscape=TEV, model=additive, n_extra=0 | n_train=69, precision_at_100=0.07, spearman=0.1806 | a700050 |
| `b1cc84ea` | precision_probe | gamma=0.0, landscape=TEV, model=additive, n_extra=0 | n_train=69, precision_at_100=0.07, spearman=0.1891 | a700050 |
| `059fe875` | precision_probe | gamma=5.0, landscape=TrpB4, model=pairwise, n_extra=2000 | n_train=2077, precision_at_100=0.1933, spearman=0.1674 | a700050 |
| `035e392f` | precision_probe | gamma=2.0, landscape=TrpB4, model=pairwise, n_extra=2000 | n_train=2077, precision_at_100=0.1767, spearman=0.1888 | a700050 |
| `30fd46d9` | precision_probe | gamma=0.0, landscape=TrpB4, model=pairwise, n_extra=2000 | n_train=2077, precision_at_100=0.1767, spearman=0.2067 | a700050 |
| `b5e14cf5` | precision_probe | gamma=5.0, landscape=TrpB4, model=additive, n_extra=2000 | n_train=2077, precision_at_100=0.1333, spearman=0.2163 | a700050 |
| `15b9e131` | precision_probe | gamma=2.0, landscape=TrpB4, model=additive, n_extra=2000 | n_train=2077, precision_at_100=0.07667, spearman=0.2306 | a700050 |
| `c8ae3fb7` | precision_probe | gamma=0.0, landscape=TrpB4, model=additive, n_extra=2000 | n_train=2077, precision_at_100=0.08333, spearman=0.2566 | a700050 |
| `54952ff6` | precision_probe | gamma=5.0, landscape=TrpB4, model=pairwise, n_extra=500 | n_train=577, precision_at_100=0.1367, spearman=0.1908 | a700050 |
| `40dc6e9c` | precision_probe | gamma=2.0, landscape=TrpB4, model=pairwise, n_extra=500 | n_train=577, precision_at_100=0.1333, spearman=0.2057 | a700050 |
| `65a71906` | precision_probe | gamma=0.0, landscape=TrpB4, model=pairwise, n_extra=500 | n_train=577, precision_at_100=0.1333, spearman=0.2169 | a700050 |
| `424bb630` | precision_probe | gamma=5.0, landscape=TrpB4, model=additive, n_extra=500 | n_train=577, precision_at_100=0.1267, spearman=0.204 | a700050 |
| `70ec9e54` | precision_probe | gamma=2.0, landscape=TrpB4, model=additive, n_extra=500 | n_train=577, precision_at_100=0.1167, spearman=0.2262 | a700050 |
| `7a676d15` | precision_probe | gamma=0.0, landscape=TrpB4, model=additive, n_extra=500 | n_train=577, precision_at_100=0.08667, spearman=0.241 | a700050 |
| `cc1a1b66` | precision_probe | gamma=5.0, landscape=TrpB4, model=pairwise, n_extra=0 | n_train=77, precision_at_100=0.11, spearman=0.1564 | a700050 |
| `0b782ee9` | precision_probe | gamma=2.0, landscape=TrpB4, model=pairwise, n_extra=0 | n_train=77, precision_at_100=0.11, spearman=0.1825 | a700050 |
| `b1b34e58` | precision_probe | gamma=0.0, landscape=TrpB4, model=pairwise, n_extra=0 | n_train=77, precision_at_100=0.11, spearman=0.1892 | a700050 |
| `18bf6c5d` | precision_probe | gamma=5.0, landscape=TrpB4, model=additive, n_extra=0 | n_train=77, precision_at_100=0.02, spearman=0.1342 | a700050 |
| `ff64a731` | precision_probe | gamma=2.0, landscape=TrpB4, model=additive, n_extra=0 | n_train=77, precision_at_100=0.04, spearman=0.1756 | a700050 |
| `56e8dea1` | precision_probe | gamma=0.0, landscape=TrpB4, model=additive, n_extra=0 | n_train=77, precision_at_100=0.04, spearman=0.1905 | a700050 |
| `1ba10cf3` | precision_probe | gamma=5.0, landscape=GB1, model=pairwise, n_extra=2000 | n_train=2077, precision_at_100=0.2067, spearman=0.2766 | a700050 |
| `7fd72a46` | precision_probe | gamma=2.0, landscape=GB1, model=pairwise, n_extra=2000 | n_train=2077, precision_at_100=0.22, spearman=0.2739 | a700050 |
| `76e633e9` | precision_probe | gamma=0.0, landscape=GB1, model=pairwise, n_extra=2000 | n_train=2077, precision_at_100=0.2267, spearman=0.299 | a700050 |
| `06d1eff1` | precision_probe | gamma=5.0, landscape=GB1, model=additive, n_extra=2000 | n_train=2077, precision_at_100=0.1833, spearman=0.4472 | a700050 |
| `5123368b` | precision_probe | gamma=2.0, landscape=GB1, model=additive, n_extra=2000 | n_train=2077, precision_at_100=0.1267, spearman=0.4731 | a700050 |
| `409c5536` | precision_probe | gamma=0.0, landscape=GB1, model=additive, n_extra=2000 | n_train=2077, precision_at_100=0.07667, spearman=0.4946 | a700050 |
| `215c2e6e` | precision_probe | gamma=5.0, landscape=GB1, model=pairwise, n_extra=500 | n_train=577, precision_at_100=0.1167, spearman=0.3565 | a700050 |
| `6ab0acef` | precision_probe | gamma=2.0, landscape=GB1, model=pairwise, n_extra=500 | n_train=577, precision_at_100=0.12, spearman=0.3546 | a700050 |
| `e1e02424` | precision_probe | gamma=0.0, landscape=GB1, model=pairwise, n_extra=500 | n_train=577, precision_at_100=0.13, spearman=0.3663 | a700050 |
| `34f1f2c2` | precision_probe | gamma=5.0, landscape=GB1, model=additive, n_extra=500 | n_train=577, precision_at_100=0.09, spearman=0.3479 | a700050 |
| `0ddd5538` | precision_probe | gamma=2.0, landscape=GB1, model=additive, n_extra=500 | n_train=577, precision_at_100=0.07, spearman=0.3854 | a700050 |
| `fa4af39c` | precision_probe | gamma=0.0, landscape=GB1, model=additive, n_extra=500 | n_train=577, precision_at_100=0.03, spearman=0.4156 | a700050 |
| `9ec2b461` | precision_probe | gamma=5.0, landscape=GB1, model=pairwise, n_extra=0 | n_train=77, precision_at_100=0.03, spearman=0.1893 | a700050 |
| `e2ec19e9` | precision_probe | gamma=2.0, landscape=GB1, model=pairwise, n_extra=0 | n_train=77, precision_at_100=0.03, spearman=0.2239 | a700050 |
| `6c48abd9` | precision_probe | gamma=0.0, landscape=GB1, model=pairwise, n_extra=0 | n_train=77, precision_at_100=0.03, spearman=0.2368 | a700050 |
| `07eb87ee` | precision_probe | gamma=5.0, landscape=GB1, model=additive, n_extra=0 | n_train=77, precision_at_100=0.04, spearman=0.1738 | a700050 |
| `74bbdf2c` | precision_probe | gamma=2.0, landscape=GB1, model=additive, n_extra=0 | n_train=77, precision_at_100=0.05, spearman=0.22 | a700050 |
| `bda8c289` | precision_probe | gamma=0.0, landscape=GB1, model=additive, n_extra=0 | n_train=77, precision_at_100=0.07, spearman=0.2452 | a700050 |

### 9.3 — Does the learned representation earn its place? · `blocked`
- Verdict: **rescope** (2026-12-02T02:11:08+00:00) The frozen representation does not carry the planning-relevant signal, and the honest verdict is rescope rather than no-go because what was tested is narrower than 'the encoder'. MEASURED: adding the 1280-d pooled SaProt embedding to pairwise one-hot moves precision@100 by EXACTLY ZERO (GB1 0.227 -> 0.227, TrpB4 0.177 -> 0.177); the embedding alone is worse than one-hot pairwise; the registered MSA-Transformer prior, worth +0.096 on H1 and the strongest single component Phase 2 found, scores 0.000 at the top of both landscapes. Transfer is worse: mean precision@100 0.002 across seven planning assays, six of seven at exactly 0.000, with NEGATIVE Spearman on three (PHOT -0.415 transferred against +0.893 locally, same rows). A REGISTERED PREDICTION WAS TESTED AND WRONG: epistasis should transfer where fitness does not, being invariant to the affine rescaling that makes assays incomparable. It does not -- transferred rho(eps) +0.028 against a within-protein ceiling of +0.414, with GB1 at +0.731 within and -0.180 across. A trained adapter over the per-residue latent -- the mechanism the proposal actually specifies -- reaches +0.052 against +0.040 for residue identities alone; on the five folds large enough to be stable it wins 5/5 by +0.017, about 4% of the ceiling. So there IS a real reproducible encoder contribution and it is tiny. SCOPE, which is why this is rescope: every negative here is a FROZEN pooled or per-residue state with a small head, one architecture, no hyperparameter search, and the pooled embedding is what the REWARD HEAD consumes rather than the per-residue latent the world model uses. What is established is that the reward head's input representation is not where the signal is. Detail: results/representation_precision.md, cross_protein_precision.md, proteingym_transfer.md, epistasis_transfer.md, epistasis_adapter.md.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `e1265d80` | epistasis_adapter | held_out=F7YBW8_MESOW_Aakre_2015 | learned=0.1294, n_doubles=499, onehot-only=0.1715 | a700050 |
| `d56525cd` | epistasis_adapter | held_out=SPG1_STRSG_Wu_2016 | learned=0.2497, n_doubles=2091, onehot-only=0.02676 | a700050 |
| `f536a9df` | epistasis_adapter | held_out=Q8WTC7_9CNID_Somermeyer_2022 | learned=0.01937, n_doubles=1.082e+04, onehot-only=0.008957 | a700050 |
| `b5f868bf` | epistasis_adapter | held_out=Q6WV12_9MAXI_Somermeyer_2022 | learned=0.02933, n_doubles=1.572e+04, onehot-only=-0.002702 | a700050 |
| `fcb25ff0` | epistasis_adapter | held_out=PHOT_CHLRE_Chen_2023 | learned=-0.05091, n_doubles=176, onehot-only=0.1176 | a700050 |
| `45801fd8` | epistasis_adapter | held_out=GFP_AEQVI_Sarkisyan_2016 | learned=0.0001027, n_doubles=1.195e+04, onehot-only=-0.004749 | a700050 |
| `cf539f81` | epistasis_adapter | held_out=D7PM05_CLYGR_Somermeyer_2022 | learned=0.04582, n_doubles=9517, onehot-only=0.01761 | a700050 |
| `0d2a4e58` | epistasis_adapter | held_out=CAPSD_AAV2S_Sinai_2021 | learned=-0.006684, n_doubles=1.083e+04, onehot-only=-0.01518 | a700050 |
| `dc8a2e31` | epistasis_transfer | held_out=F7YBW8_MESOW_Aakre_2015 | local_rho=0.6981, n_doubles=499, transfer_rho=0.2802 | a700050 |
| `2bb13eb0` | epistasis_transfer | held_out=SPG1_STRSG_Wu_2016 | local_rho=0.7309, n_doubles=2091, transfer_rho=-0.1804 | a700050 |
| `268dd755` | epistasis_transfer | held_out=Q8WTC7_9CNID_Somermeyer_2022 | local_rho=0.1502, n_doubles=1.082e+04, transfer_rho=0.04801 | a700050 |
| `52a285f1` | epistasis_transfer | held_out=Q6WV12_9MAXI_Somermeyer_2022 | local_rho=0.2066, n_doubles=1.572e+04, transfer_rho=0.0344 | a700050 |
| `aa6410af` | epistasis_transfer | held_out=PHOT_CHLRE_Chen_2023 | local_rho=0.8379, n_doubles=176, transfer_rho=-0.04536 | a700050 |
| `4e7f690a` | epistasis_transfer | held_out=GFP_AEQVI_Sarkisyan_2016 | local_rho=0.134, n_doubles=1.195e+04, transfer_rho=0.0098 | a700050 |
| `79d97fdc` | epistasis_transfer | held_out=D7PM05_CLYGR_Somermeyer_2022 | local_rho=0.2438, n_doubles=9517, transfer_rho=0.07711 | a700050 |
| `f4dff3ee` | epistasis_transfer | held_out=CAPSD_AAV2S_Sinai_2021 | local_rho=0.3115, n_doubles=1.083e+04, transfer_rho=-0.002192 | a700050 |
| `f5b4a394` | proteingym_transfer | arm=emb-local, held_out=Q8WTC7_9CNID_Somermeyer_2022, seed=2 | precision_at_100=0, spearman=0.2607 | a700050 |
| `b8606443` | proteingym_transfer | arm=emb-transfer, held_out=Q8WTC7_9CNID_Somermeyer_2022, seed=2 | precision_at_100=0, spearman=0.1448 | a700050 |
| `f5c9775b` | proteingym_transfer | arm=emb-local, held_out=Q8WTC7_9CNID_Somermeyer_2022, seed=1 | precision_at_100=0, spearman=0.2579 | a700050 |
| `4c978fa4` | proteingym_transfer | arm=emb-transfer, held_out=Q8WTC7_9CNID_Somermeyer_2022, seed=1 | precision_at_100=0, spearman=0.1453 | a700050 |
| `879b0400` | proteingym_transfer | arm=emb-local, held_out=Q8WTC7_9CNID_Somermeyer_2022, seed=0 | precision_at_100=0, spearman=0.2771 | a700050 |
| `75fd4202` | proteingym_transfer | arm=emb-transfer, held_out=Q8WTC7_9CNID_Somermeyer_2022, seed=0 | precision_at_100=0, spearman=0.1403 | a700050 |
| `dd627670` | proteingym_transfer | arm=emb-local, held_out=Q6WV12_9MAXI_Somermeyer_2022, seed=2 | precision_at_100=0, spearman=0.3938 | a700050 |
| `38ea384e` | proteingym_transfer | arm=emb-transfer, held_out=Q6WV12_9MAXI_Somermeyer_2022, seed=2 | precision_at_100=0, spearman=0.1026 | a700050 |
| `7120e101` | proteingym_transfer | arm=emb-local, held_out=Q6WV12_9MAXI_Somermeyer_2022, seed=1 | precision_at_100=0.04, spearman=0.4165 | a700050 |
| `a125815d` | proteingym_transfer | arm=emb-transfer, held_out=Q6WV12_9MAXI_Somermeyer_2022, seed=1 | precision_at_100=0, spearman=0.1028 | a700050 |
| `ed6859c6` | proteingym_transfer | arm=emb-local, held_out=Q6WV12_9MAXI_Somermeyer_2022, seed=0 | precision_at_100=0.01, spearman=0.3892 | a700050 |
| `ab1bdf1c` | proteingym_transfer | arm=emb-transfer, held_out=Q6WV12_9MAXI_Somermeyer_2022, seed=0 | precision_at_100=0, spearman=0.1026 | a700050 |
| `2fdf5d01` | proteingym_transfer | arm=emb-local, held_out=PHOT_CHLRE_Chen_2023, seed=2 | precision_at_100=0.04, spearman=0.892 | a700050 |
| `f63e1335` | proteingym_transfer | arm=emb-transfer, held_out=PHOT_CHLRE_Chen_2023, seed=2 | precision_at_100=0, spearman=-0.4214 | a700050 |
| `a3b4dc16` | proteingym_transfer | arm=emb-local, held_out=PHOT_CHLRE_Chen_2023, seed=1 | precision_at_100=0.05, spearman=0.894 | a700050 |
| `459d9711` | proteingym_transfer | arm=emb-transfer, held_out=PHOT_CHLRE_Chen_2023, seed=1 | precision_at_100=0, spearman=-0.4193 | a700050 |
| `f433871d` | proteingym_transfer | arm=emb-local, held_out=PHOT_CHLRE_Chen_2023, seed=0 | precision_at_100=0.05, spearman=0.8933 | a700050 |
| `c6b8ffee` | proteingym_transfer | arm=emb-transfer, held_out=PHOT_CHLRE_Chen_2023, seed=0 | precision_at_100=0, spearman=-0.4056 | a700050 |
| `3918006c` | proteingym_transfer | arm=emb-local, held_out=GFP_AEQVI_Sarkisyan_2016, seed=2 | precision_at_100=0, spearman=0.5562 | a700050 |
| `f912ad47` | proteingym_transfer | arm=emb-transfer, held_out=GFP_AEQVI_Sarkisyan_2016, seed=2 | precision_at_100=0, spearman=0.1486 | a700050 |
| `da035839` | proteingym_transfer | arm=emb-local, held_out=GFP_AEQVI_Sarkisyan_2016, seed=1 | precision_at_100=0, spearman=0.5674 | a700050 |
| `ff42ba4a` | proteingym_transfer | arm=emb-transfer, held_out=GFP_AEQVI_Sarkisyan_2016, seed=1 | precision_at_100=0, spearman=0.1566 | a700050 |
| `2dbf0c05` | proteingym_transfer | arm=emb-local, held_out=GFP_AEQVI_Sarkisyan_2016, seed=0 | precision_at_100=0.01, spearman=0.5607 | a700050 |
| `5babe50a` | proteingym_transfer | arm=emb-transfer, held_out=GFP_AEQVI_Sarkisyan_2016, seed=0 | precision_at_100=0, spearman=0.159 | a700050 |
| `1b385693` | proteingym_transfer | arm=emb-local, held_out=GCN4_YEAST_Staller_2018, seed=2 | precision_at_100=0.22, spearman=0.4907 | a700050 |
| `36ca1cab` | proteingym_transfer | arm=emb-transfer, held_out=GCN4_YEAST_Staller_2018, seed=2 | precision_at_100=0.02, spearman=-0.1236 | a700050 |
| `5adbe46c` | proteingym_transfer | arm=emb-local, held_out=GCN4_YEAST_Staller_2018, seed=1 | precision_at_100=0.15, spearman=0.5413 | a700050 |
| `2d1ed430` | proteingym_transfer | arm=emb-transfer, held_out=GCN4_YEAST_Staller_2018, seed=1 | precision_at_100=0.01, spearman=-0.1806 | a700050 |
| `342c9f6a` | proteingym_transfer | arm=emb-local, held_out=GCN4_YEAST_Staller_2018, seed=0 | precision_at_100=0.18, spearman=0.5373 | a700050 |
| `006fd598` | proteingym_transfer | arm=emb-transfer, held_out=GCN4_YEAST_Staller_2018, seed=0 | precision_at_100=0.01, spearman=-0.1785 | a700050 |
| `43ddc9be` | proteingym_transfer | arm=emb-local, held_out=D7PM05_CLYGR_Somermeyer_2022, seed=2 | precision_at_100=0.02, spearman=0.4754 | a700050 |
| `9d880312` | proteingym_transfer | arm=emb-transfer, held_out=D7PM05_CLYGR_Somermeyer_2022, seed=2 | precision_at_100=0, spearman=0.1085 | a700050 |
| `1aa1df64` | proteingym_transfer | arm=emb-local, held_out=D7PM05_CLYGR_Somermeyer_2022, seed=1 | precision_at_100=0.02, spearman=0.472 | a700050 |
| `6f1c479f` | proteingym_transfer | arm=emb-transfer, held_out=D7PM05_CLYGR_Somermeyer_2022, seed=1 | precision_at_100=0, spearman=0.09525 | a700050 |
| `1e806c4c` | proteingym_transfer | arm=emb-local, held_out=D7PM05_CLYGR_Somermeyer_2022, seed=0 | precision_at_100=0, spearman=0.4573 | a700050 |
| `69f759f7` | proteingym_transfer | arm=emb-transfer, held_out=D7PM05_CLYGR_Somermeyer_2022, seed=0 | precision_at_100=0, spearman=0.1023 | a700050 |
| `8475b5b6` | proteingym_transfer | arm=emb-local, held_out=CAPSD_AAV2S_Sinai_2021, seed=2 | precision_at_100=0, spearman=0.4767 | a700050 |
| `d20f1d78` | proteingym_transfer | arm=emb-transfer, held_out=CAPSD_AAV2S_Sinai_2021, seed=2 | precision_at_100=0, spearman=-0.1538 | a700050 |
| `67175d0b` | proteingym_transfer | arm=emb-local, held_out=CAPSD_AAV2S_Sinai_2021, seed=1 | precision_at_100=0, spearman=0.4834 | a700050 |
| `5981eb6c` | proteingym_transfer | arm=emb-transfer, held_out=CAPSD_AAV2S_Sinai_2021, seed=1 | precision_at_100=0, spearman=-0.1481 | a700050 |
| `2624626a` | proteingym_transfer | arm=emb-local, held_out=CAPSD_AAV2S_Sinai_2021, seed=0 | precision_at_100=0, spearman=0.5037 | a700050 |
| `bc8f1259` | proteingym_transfer | arm=emb-transfer, held_out=CAPSD_AAV2S_Sinai_2021, seed=0 | precision_at_100=0, spearman=-0.1783 | a700050 |
| `99cdc730` | cross_protein | arm=emb-xfer+prior, held_out=ParD3 | best_found=0.9894, precision_at_k=0.22, spearman=0.5854 | a700050 |
| `0fdc5f96` | cross_protein | arm=emb-local, held_out=ParD3 | best_found=1, precision_at_k=0.41, spearman=0.834 | a700050 |
| `0733ea40` | cross_protein | arm=pair-local, held_out=ParD3 | best_found=1, precision_at_k=0.55, spearman=0.9385 | a700050 |
| `95ce8b8b` | cross_protein | arm=emb-transfer, held_out=ParD3 | best_found=0.9782, precision_at_k=0.16, spearman=0.5196 | a700050 |
| `8eea2974` | cross_protein | arm=prior, held_out=ParD3 | best_found=0.9894, precision_at_k=0.15, spearman=0.4951 | a700050 |
| `55391071` | cross_protein | arm=emb-xfer+prior, held_out=ParD3 | best_found=0.9894, precision_at_k=0.22, spearman=0.5712 | a700050 |
| `b1224ee3` | cross_protein | arm=emb-local, held_out=ParD3 | best_found=1, precision_at_k=0.47, spearman=0.8178 | a700050 |
| `e1d82ea3` | cross_protein | arm=pair-local, held_out=ParD3 | best_found=1, precision_at_k=0.52, spearman=0.9389 | a700050 |
| `c76c8acc` | cross_protein | arm=emb-transfer, held_out=ParD3 | best_found=0.9752, precision_at_k=0.15, spearman=0.5123 | a700050 |
| `c9c6d7d1` | cross_protein | arm=prior, held_out=ParD3 | best_found=0.9894, precision_at_k=0.15, spearman=0.4815 | a700050 |
| `3da22086` | cross_protein | arm=emb-xfer+prior, held_out=ParD3 | best_found=0.9894, precision_at_k=0.21, spearman=0.5864 | a700050 |
| `ba0a1ade` | cross_protein | arm=emb-local, held_out=ParD3 | best_found=1, precision_at_k=0.43, spearman=0.8363 | a700050 |
| `a4c25de8` | cross_protein | arm=pair-local, held_out=ParD3 | best_found=1, precision_at_k=0.6, spearman=0.9371 | a700050 |
| `a4ca14a2` | cross_protein | arm=emb-transfer, held_out=ParD3 | best_found=0.9697, precision_at_k=0.12, spearman=0.5173 | a700050 |
| `49f32018` | cross_protein | arm=prior, held_out=ParD3 | best_found=1, precision_at_k=0.17, spearman=0.5026 | a700050 |
| `b0bd7b19` | cross_protein | arm=emb-xfer+prior, held_out=TEV | best_found=0.5149, precision_at_k=0.15, spearman=0.1723 | a700050 |
| `31bc71c2` | cross_protein | arm=emb-local, held_out=TEV | best_found=0.4939, precision_at_k=0.14, spearman=0.201 | a700050 |
| `5155ddf6` | cross_protein | arm=pair-local, held_out=TEV | best_found=0.5171, precision_at_k=0.29, spearman=0.1714 | a700050 |
| `bb2889a0` | cross_protein | arm=emb-transfer, held_out=TEV | best_found=0.4252, precision_at_k=0, spearman=0.08748 | a700050 |
| `78867f88` | cross_protein | arm=prior, held_out=TEV | best_found=0.4939, precision_at_k=0.1, spearman=0.1893 | a700050 |
| `f65bf35f` | cross_protein | arm=emb-xfer+prior, held_out=TEV | best_found=0.5149, precision_at_k=0.14, spearman=0.1734 | a700050 |
| `af95b98f` | cross_protein | arm=emb-local, held_out=TEV | best_found=0.4939, precision_at_k=0.13, spearman=0.2039 | a700050 |
| `afa4a6c3` | cross_protein | arm=pair-local, held_out=TEV | best_found=0.515, precision_at_k=0.33, spearman=0.1609 | a700050 |
| `a5d7b2f0` | cross_protein | arm=emb-transfer, held_out=TEV | best_found=0.2668, precision_at_k=0, spearman=0.08913 | a700050 |
| `7565f82d` | cross_protein | arm=prior, held_out=TEV | best_found=0.4939, precision_at_k=0.1, spearman=0.1905 | a700050 |
| `e5571cf5` | cross_protein | arm=emb-xfer+prior, held_out=TEV | best_found=0.5149, precision_at_k=0.13, spearman=0.1723 | a700050 |
| `5617d7e0` | cross_protein | arm=emb-local, held_out=TEV | best_found=0.4939, precision_at_k=0.13, spearman=0.2002 | a700050 |
| `61386fd8` | cross_protein | arm=pair-local, held_out=TEV | best_found=0.4934, precision_at_k=0.19, spearman=0.1748 | a700050 |
| `10333bde` | cross_protein | arm=emb-transfer, held_out=TEV | best_found=0.4252, precision_at_k=0, spearman=0.08782 | a700050 |
| `59f0517e` | cross_protein | arm=prior, held_out=TEV | best_found=0.4939, precision_at_k=0.1, spearman=0.1905 | a700050 |
| `2bc736ac` | cross_protein | arm=emb-xfer+prior, held_out=TrpB4 | best_found=0.4796, precision_at_k=0, spearman=0.1659 | a700050 |
| `baa8f983` | cross_protein | arm=emb-local, held_out=TrpB4 | best_found=0.8326, precision_at_k=0.08, spearman=0.1808 | a700050 |
| `281c9efa` | cross_protein | arm=pair-local, held_out=TrpB4 | best_found=0.9226, precision_at_k=0.16, spearman=0.209 | a700050 |
| `851067e6` | cross_protein | arm=emb-transfer, held_out=TrpB4 | best_found=0.05732, precision_at_k=0, spearman=0.04937 | a700050 |
| `cd4660e3` | cross_protein | arm=prior, held_out=TrpB4 | best_found=0.627, precision_at_k=0, spearman=0.2121 | a700050 |
| `cd984266` | cross_protein | arm=emb-xfer+prior, held_out=TrpB4 | best_found=0.4796, precision_at_k=0, spearman=0.1676 | a700050 |
| `1e7b5df0` | cross_protein | arm=emb-local, held_out=TrpB4 | best_found=0.8326, precision_at_k=0.1, spearman=0.1823 | a700050 |
| `f12bbd99` | cross_protein | arm=pair-local, held_out=TrpB4 | best_found=0.8005, precision_at_k=0.17, spearman=0.2172 | a700050 |
| `9cf1a8ea` | cross_protein | arm=emb-transfer, held_out=TrpB4 | best_found=0.05732, precision_at_k=0, spearman=0.05361 | a700050 |
| `c6e2ac0b` | cross_protein | arm=prior, held_out=TrpB4 | best_found=0.6204, precision_at_k=0, spearman=0.2119 | a700050 |
| `440b1b46` | cross_protein | arm=emb-xfer+prior, held_out=TrpB4 | best_found=0.4796, precision_at_k=0, spearman=0.1621 | a700050 |
| `674ff316` | cross_protein | arm=emb-local, held_out=TrpB4 | best_found=0.8326, precision_at_k=0.07, spearman=0.189 | a700050 |
| `96d81012` | cross_protein | arm=pair-local, held_out=TrpB4 | best_found=0.9226, precision_at_k=0.2, spearman=0.196 | a700050 |
| `0c75830c` | cross_protein | arm=emb-transfer, held_out=TrpB4 | best_found=0.05732, precision_at_k=0, spearman=0.04021 | a700050 |
| `5b1d0d1c` | cross_protein | arm=prior, held_out=TrpB4 | best_found=0.627, precision_at_k=0, spearman=0.2119 | a700050 |
| `9e44be97` | cross_protein | arm=emb-xfer+prior, held_out=GB1 | best_found=6.201, precision_at_k=0.03, spearman=0.1417 | a700050 |
| `aa285012` | cross_protein | arm=emb-local, held_out=GB1 | best_found=6.008, precision_at_k=0.14, spearman=0.4691 | a700050 |
| `26a1d846` | cross_protein | arm=pair-local, held_out=GB1 | best_found=7.282, precision_at_k=0.29, spearman=0.2957 | a700050 |
| `edeaf50e` | cross_protein | arm=emb-transfer, held_out=GB1 | best_found=5.869, precision_at_k=0.04, spearman=0.08759 | a700050 |
| `0a3f4840` | cross_protein | arm=prior, held_out=GB1 | best_found=4.158, precision_at_k=0, spearman=0.1705 | a700050 |
| `3cd470fe` | cross_protein | arm=emb-xfer+prior, held_out=GB1 | best_found=5.496, precision_at_k=0.05, spearman=0.1748 | a700050 |
| `541c4c06` | cross_protein | arm=emb-local, held_out=GB1 | best_found=5.891, precision_at_k=0.12, spearman=0.469 | a700050 |
| `f383ce39` | cross_protein | arm=pair-local, held_out=GB1 | best_found=7.282, precision_at_k=0.14, spearman=0.2927 | a700050 |
| `a816bc1e` | cross_protein | arm=emb-transfer, held_out=GB1 | best_found=5.869, precision_at_k=0.04, spearman=0.1365 | a700050 |
| `bc226428` | cross_protein | arm=prior, held_out=GB1 | best_found=4.158, precision_at_k=0, spearman=0.1704 | a700050 |
| `3b9d2903` | cross_protein | arm=emb-xfer+prior, held_out=GB1 | best_found=6.201, precision_at_k=0.05, spearman=0.1758 | a700050 |
| `fc3bbdae` | cross_protein | arm=emb-local, held_out=GB1 | best_found=7.555, precision_at_k=0.2, spearman=0.4838 | a700050 |
| `e1e426f8` | cross_protein | arm=pair-local, held_out=GB1 | best_found=7.555, precision_at_k=0.25, spearman=0.3084 | a700050 |
| `01ed3354` | cross_protein | arm=emb-transfer, held_out=GB1 | best_found=5.869, precision_at_k=0.05, spearman=0.1431 | a700050 |
| `bc674b68` | cross_protein | arm=prior, held_out=GB1 | best_found=4.158, precision_at_k=0, spearman=0.17 | a700050 |
| `6ff3b104` | feature_sets | kind=prior+pair, landscape=ParD3, n_extra=2000 | best_found=1, precision_at_k=0.5633, spearman=0.9384 | a700050 |
| `4fe55514` | feature_sets | kind=prior, landscape=ParD3, n_extra=2000 | best_found=0.9929, precision_at_k=0.1567, spearman=0.4931 | a700050 |
| `24d8d82b` | feature_sets | kind=emb+pair, landscape=ParD3, n_extra=2000 | best_found=1, precision_at_k=0.5567, spearman=0.9387 | a700050 |
| `c70ae738` | feature_sets | kind=emb, landscape=ParD3, n_extra=2000 | best_found=1, precision_at_k=0.4367, spearman=0.8294 | a700050 |
| `dcc37f34` | feature_sets | kind=pair, landscape=ParD3, n_extra=2000 | best_found=1, precision_at_k=0.5567, spearman=0.9382 | a700050 |
| `c6ec45b4` | feature_sets | kind=onehot, landscape=ParD3, n_extra=2000 | best_found=1, precision_at_k=0.5933, spearman=0.933 | a700050 |
| `d71443a6` | feature_sets | kind=prior+pair, landscape=ParD3, n_extra=500 | best_found=1, precision_at_k=0.4733, spearman=0.9156 | a700050 |
| `3046a69d` | feature_sets | kind=prior, landscape=ParD3, n_extra=500 | best_found=0.9894, precision_at_k=0.1367, spearman=0.4888 | a700050 |
| `087a71cb` | feature_sets | kind=emb+pair, landscape=ParD3, n_extra=500 | best_found=1, precision_at_k=0.4367, spearman=0.9185 | a700050 |
| `89099ac3` | feature_sets | kind=emb, landscape=ParD3, n_extra=500 | best_found=1, precision_at_k=0.3733, spearman=0.7163 | a700050 |
| `c6cad5f2` | feature_sets | kind=pair, landscape=ParD3, n_extra=500 | best_found=1, precision_at_k=0.42, spearman=0.9164 | a700050 |
| `af4d700d` | feature_sets | kind=onehot, landscape=ParD3, n_extra=500 | best_found=1, precision_at_k=0.4933, spearman=0.9194 | a700050 |
| `4f04039b` | feature_sets | kind=prior+pair, landscape=TEV, n_extra=2000 | best_found=0.5085, precision_at_k=0.2633, spearman=0.1704 | a700050 |
| `98764378` | feature_sets | kind=prior, landscape=TEV, n_extra=2000 | best_found=0.4939, precision_at_k=0.1, spearman=0.1901 | a700050 |
| `bb0017a1` | feature_sets | kind=emb+pair, landscape=TEV, n_extra=2000 | best_found=0.5085, precision_at_k=0.2633, spearman=0.1691 | a700050 |
| `b4a4af13` | feature_sets | kind=emb, landscape=TEV, n_extra=2000 | best_found=0.4939, precision_at_k=0.1333, spearman=0.2017 | a700050 |
| `41da7381` | feature_sets | kind=pair, landscape=TEV, n_extra=2000 | best_found=0.5085, precision_at_k=0.27, spearman=0.169 | a700050 |
| `bae5a65d` | feature_sets | kind=onehot, landscape=TEV, n_extra=2000 | best_found=0.5149, precision_at_k=0.23, spearman=0.2225 | a700050 |
| `7f381ccb` | feature_sets | kind=prior+pair, landscape=TEV, n_extra=500 | best_found=0.4846, precision_at_k=0.14, spearman=0.202 | a700050 |
| `a0fd1901` | feature_sets | kind=prior, landscape=TEV, n_extra=500 | best_found=0.4939, precision_at_k=0.1033, spearman=0.1902 | a700050 |
| `541f0d8d` | feature_sets | kind=emb+pair, landscape=TEV, n_extra=500 | best_found=0.489, precision_at_k=0.14, spearman=0.1887 | a700050 |
| `af890b3c` | feature_sets | kind=emb, landscape=TEV, n_extra=500 | best_found=0.4939, precision_at_k=0.1233, spearman=0.1835 | a700050 |
| `956def58` | feature_sets | kind=pair, landscape=TEV, n_extra=500 | best_found=0.489, precision_at_k=0.1367, spearman=0.1883 | a700050 |
| `129f2be5` | feature_sets | kind=onehot, landscape=TEV, n_extra=500 | best_found=0.5079, precision_at_k=0.18, spearman=0.2116 | a700050 |
| `23c3d3cc` | feature_sets | kind=prior+pair, landscape=TrpB4, n_extra=2000 | best_found=0.8819, precision_at_k=0.1733, spearman=0.2092 | a700050 |
| `b9f1371f` | feature_sets | kind=prior, landscape=TrpB4, n_extra=2000 | best_found=0.6248, precision_at_k=0, spearman=0.212 | a700050 |
| `dd433345` | feature_sets | kind=emb+pair, landscape=TrpB4, n_extra=2000 | best_found=0.8819, precision_at_k=0.1767, spearman=0.2075 | a700050 |
| `127adaec` | feature_sets | kind=emb, landscape=TrpB4, n_extra=2000 | best_found=0.8326, precision_at_k=0.08333, spearman=0.184 | a700050 |
| `0e682e57` | feature_sets | kind=pair, landscape=TrpB4, n_extra=2000 | best_found=0.8819, precision_at_k=0.1767, spearman=0.2074 | a700050 |
| `be931b4e` | feature_sets | kind=onehot, landscape=TrpB4, n_extra=2000 | best_found=0.7662, precision_at_k=0.08, spearman=0.2569 | a700050 |
| `d4348f16` | feature_sets | kind=prior+pair, landscape=TrpB4, n_extra=500 | best_found=0.754, precision_at_k=0.14, spearman=0.2278 | a700050 |
| `5113363c` | feature_sets | kind=prior, landscape=TrpB4, n_extra=500 | best_found=0.627, precision_at_k=0, spearman=0.212 | a700050 |
| `8ed52344` | feature_sets | kind=emb+pair, landscape=TrpB4, n_extra=500 | best_found=0.768, precision_at_k=0.1467, spearman=0.2205 | a700050 |
| `82ce918d` | feature_sets | kind=emb, landscape=TrpB4, n_extra=500 | best_found=0.7951, precision_at_k=0.05, spearman=0.1595 | a700050 |
| `70c82147` | feature_sets | kind=pair, landscape=TrpB4, n_extra=500 | best_found=0.754, precision_at_k=0.1433, spearman=0.2202 | a700050 |
| `3f86d3fb` | feature_sets | kind=onehot, landscape=TrpB4, n_extra=500 | best_found=0.7417, precision_at_k=0.08, spearman=0.2409 | a700050 |
| `e61e0441` | feature_sets | kind=prior+pair, landscape=GB1, n_extra=2000 | best_found=7.373, precision_at_k=0.2267, spearman=0.2997 | a700050 |
| `9b21a02b` | feature_sets | kind=prior, landscape=GB1, n_extra=2000 | best_found=4.158, precision_at_k=0, spearman=0.1703 | a700050 |
| `cf09fec9` | feature_sets | kind=emb+pair, landscape=GB1, n_extra=2000 | best_found=7.373, precision_at_k=0.2267, spearman=0.2991 | a700050 |
| `dbfcc789` | feature_sets | kind=emb, landscape=GB1, n_extra=2000 | best_found=6.484, precision_at_k=0.1533, spearman=0.474 | a700050 |
| `e14233e5` | feature_sets | kind=pair, landscape=GB1, n_extra=2000 | best_found=7.373, precision_at_k=0.2267, spearman=0.2989 | a700050 |
| `7a594356` | feature_sets | kind=onehot, landscape=GB1, n_extra=2000 | best_found=7.275, precision_at_k=0.07667, spearman=0.4946 | a700050 |
| `a3ec7d1e` | feature_sets | kind=prior+pair, landscape=GB1, n_extra=500 | best_found=7.628, precision_at_k=0.1267, spearman=0.369 | a700050 |
| `511f7392` | feature_sets | kind=prior, landscape=GB1, n_extra=500 | best_found=4.158, precision_at_k=0, spearman=0.1703 | a700050 |
| `27bf5a89` | feature_sets | kind=emb+pair, landscape=GB1, n_extra=500 | best_found=7.628, precision_at_k=0.13, spearman=0.3677 | a700050 |
| `4b14f601` | feature_sets | kind=emb, landscape=GB1, n_extra=500 | best_found=4.794, precision_at_k=0.02667, spearman=0.349 | a700050 |
| `78c9e880` | feature_sets | kind=pair, landscape=GB1, n_extra=500 | best_found=7.628, precision_at_k=0.13, spearman=0.3666 | a700050 |
| `d0753fdf` | feature_sets | kind=onehot, landscape=GB1, n_extra=500 | best_found=5.123, precision_at_k=0.03, spearman=0.4155 | a700050 |

### 9.4 — Where does planning start to pay, and can the surrogate get there? · `blocked`
- Verdict: **rescope** (2026-12-02T02:11:35+00:00) THE PROJECT'S BENCHMARKS CANNOT TEST WHAT IT CLAIMS TO TEST, and that is a finding rather than a failure. Planning only pays once the variable region is large: a greedy step costs n_sites x 19 oracle reads, so a 2,000-read budget buys 26 steps at four sites and ONE at sixty-four. On Potts landscapes the ordering flips at about 8 sites given a surrogate at rho >= 0.80, and the planner IMPROVES with size (+5.813 -> +13.466 at rho 0.95) while greedy decays (+7.302 -> +0.867). Every combinatorially complete landscape this project holds varies at most FOUR protein positions -- GB1 4, TrpB4 4, TEV 4, ParD3 3, DHFR 3 codons once translated -- which is the regime where brute force is affordable and planning has nothing to sell. TEV's and ParD3's optima are SINGLE MUTANTS, so every method ties at the optimum and the landscape cannot discriminate; that reproduces Step 6.3's 'H4 not decidable as registered' independently and extends it to ParD3. CAN THE SURROGATE GET THERE? At 8 sites yes, for ~8,000 measurements (pairwise reaches 0.925); at 16 sites not yet at 8,000 (0.761). But those are CEILINGS, since a Potts landscape IS pairwise and the learner is perfectly specified. At realistic scale the answer changes: on HIS3's 171 positions every model class -- additive, factorised, and an MLP that can represent ANY order -- reaches rho ~0.83 and identifies the top 100 at about three times chance (0.005). THE LIMIT IS COMBINATORIAL COVERAGE, not architecture: HIS3's top-100 carry 5-9 simultaneous mutations and there are 7.5e11 order-7 position combinations against 32,000 draws. That also explains the four-site successes rather than contradicting them -- GB1 has 2,400 pairwise terms against 8,000 samples, so its interaction space is fully observable. THREE CORRECTIONS OF MINE ARE RECORDED IN THE RESULT FILES: planning-loses-to-greedy (unspent budgets), DHFR-is-a-9-position-protein (nine nucleotides; DATA_REGISTER.md already said so), and low-rank-factorisation-is-refuted (Potts-specific; the gap vanishes on real proteins). Detail: results/path_constrained.md, dimension_sweep.md, surrogate_scaling.md, real_landscape_factorisation.md, his3_scale.md, his3_mlp.md.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `e826a950` | his3_scale | budget=32000, model=mlp, seed=2 | n_params=1.883e+06, precision_at_k=0, rho=0.8205 | f82ad67 |
| `4e98045e` | his3_scale | budget=8000, model=mlp, seed=2 | n_params=1.883e+06, precision_at_k=0.01, rho=0.8052 | f82ad67 |
| `f421a23c` | his3_scale | budget=2000, model=mlp, seed=2 | n_params=1.883e+06, precision_at_k=0, rho=0.7596 | f82ad67 |
| `99ddad48` | his3_scale | budget=32000, model=mlp, seed=1 | n_params=1.883e+06, precision_at_k=0.03, rho=0.8289 | f82ad67 |
| `062885fe` | his3_scale | budget=8000, model=mlp, seed=1 | n_params=1.883e+06, precision_at_k=0.05, rho=0.7954 | f82ad67 |
| `2cbc6a57` | his3_scale | budget=2000, model=mlp, seed=1 | n_params=1.883e+06, precision_at_k=0, rho=0.7696 | f82ad67 |
| `5ef6177b` | his3_scale | budget=32000, model=mlp, seed=0 | n_params=1.883e+06, precision_at_k=0.02, rho=0.8318 | f82ad67 |
| `b04effb6` | his3_scale | budget=8000, model=mlp, seed=0 | n_params=1.883e+06, precision_at_k=0.01, rho=0.8044 | f82ad67 |
| `ca38c95d` | his3_scale | budget=2000, model=mlp, seed=0 | n_params=1.883e+06, precision_at_k=0, rho=0.7673 | f82ad67 |
| `f27f40ec` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=factorised-r32, n_sites=9, seed=2 | n_params=1188, precision_at_k=0.23, rho=0.2556 | f82ad67 |
| `9f3f731f` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=factorised-r8, n_sites=9, seed=2 | n_params=324, precision_at_k=0.21, rho=0.2592 | f82ad67 |
| `52e85089` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=pairwise, n_sites=9, seed=2 | n_params=612, precision_at_k=0.23, rho=0.2556 | f82ad67 |
| `d03e00b0` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=additive, n_sites=9, seed=2 | n_params=36, precision_at_k=0.17, rho=0.2248 | f82ad67 |
| `674336f9` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=factorised-r32, n_sites=9, seed=2 | n_params=1188, precision_at_k=0.2, rho=0.2434 | f82ad67 |
| `24e9b053` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=factorised-r8, n_sites=9, seed=2 | n_params=324, precision_at_k=0.22, rho=0.2461 | f82ad67 |
| `c5c769d5` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=pairwise, n_sites=9, seed=2 | n_params=612, precision_at_k=0.2, rho=0.2427 | f82ad67 |
| `6f648c7b` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=additive, n_sites=9, seed=2 | n_params=36, precision_at_k=0.25, rho=0.2134 | f82ad67 |
| `bea653fc` | real_landscape_factorisation | budget=500, landscape=DHFR, model=factorised-r32, n_sites=9, seed=2 | n_params=1188, precision_at_k=0.13, rho=0.2081 | f82ad67 |
| `595b1788` | real_landscape_factorisation | budget=500, landscape=DHFR, model=factorised-r8, n_sites=9, seed=2 | n_params=324, precision_at_k=0.19, rho=0.2119 | f82ad67 |
| `af7c61a6` | real_landscape_factorisation | budget=500, landscape=DHFR, model=pairwise, n_sites=9, seed=2 | n_params=612, precision_at_k=0.11, rho=0.2172 | f82ad67 |
| `4ff4b2a4` | real_landscape_factorisation | budget=500, landscape=DHFR, model=additive, n_sites=9, seed=2 | n_params=36, precision_at_k=0.09, rho=0.2025 | f82ad67 |
| `6a693c43` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=factorised-r32, n_sites=9, seed=1 | n_params=1188, precision_at_k=0.23, rho=0.2628 | f82ad67 |
| `1d042d8b` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=factorised-r8, n_sites=9, seed=1 | n_params=324, precision_at_k=0.24, rho=0.2596 | f82ad67 |
| `204a467e` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=pairwise, n_sites=9, seed=1 | n_params=612, precision_at_k=0.23, rho=0.2629 | f82ad67 |
| `1b03de8b` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=additive, n_sites=9, seed=1 | n_params=36, precision_at_k=0.12, rho=0.2145 | f82ad67 |
| `d1d02244` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=factorised-r32, n_sites=9, seed=1 | n_params=1188, precision_at_k=0.31, rho=0.2275 | f82ad67 |
| `8b995658` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=factorised-r8, n_sites=9, seed=1 | n_params=324, precision_at_k=0.3, rho=0.2327 | f82ad67 |
| `7b143161` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=pairwise, n_sites=9, seed=1 | n_params=612, precision_at_k=0.31, rho=0.2294 | f82ad67 |
| `db20aaca` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=additive, n_sites=9, seed=1 | n_params=36, precision_at_k=0.13, rho=0.2037 | f82ad67 |
| `b83d329f` | real_landscape_factorisation | budget=500, landscape=DHFR, model=factorised-r32, n_sites=9, seed=1 | n_params=1188, precision_at_k=0.13, rho=0.1824 | f82ad67 |
| `15135a7d` | real_landscape_factorisation | budget=500, landscape=DHFR, model=factorised-r8, n_sites=9, seed=1 | n_params=324, precision_at_k=0.2, rho=0.1932 | f82ad67 |
| `30ad5676` | real_landscape_factorisation | budget=500, landscape=DHFR, model=pairwise, n_sites=9, seed=1 | n_params=612, precision_at_k=0.13, rho=0.185 | f82ad67 |
| `5b3e108a` | real_landscape_factorisation | budget=500, landscape=DHFR, model=additive, n_sites=9, seed=1 | n_params=36, precision_at_k=0.1, rho=0.1922 | f82ad67 |
| `18ddd581` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=factorised-r32, n_sites=9, seed=0 | n_params=1188, precision_at_k=0.3, rho=0.2557 | f82ad67 |
| `3a559261` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=factorised-r8, n_sites=9, seed=0 | n_params=324, precision_at_k=0.3, rho=0.254 | f82ad67 |
| `b8499309` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=pairwise, n_sites=9, seed=0 | n_params=612, precision_at_k=0.31, rho=0.2557 | f82ad67 |
| `b39813a0` | real_landscape_factorisation | budget=8000, landscape=DHFR, model=additive, n_sites=9, seed=0 | n_params=36, precision_at_k=0.21, rho=0.2082 | f82ad67 |
| `506db0cc` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=factorised-r32, n_sites=9, seed=0 | n_params=1188, precision_at_k=0.27, rho=0.2392 | f82ad67 |
| `e2b8acdc` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=factorised-r8, n_sites=9, seed=0 | n_params=324, precision_at_k=0.24, rho=0.2411 | f82ad67 |
| `689d9c5a` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=pairwise, n_sites=9, seed=0 | n_params=612, precision_at_k=0.27, rho=0.2395 | f82ad67 |
| `c4c30db5` | real_landscape_factorisation | budget=2000, landscape=DHFR, model=additive, n_sites=9, seed=0 | n_params=36, precision_at_k=0.17, rho=0.2088 | f82ad67 |
| `e3a93824` | real_landscape_factorisation | budget=500, landscape=DHFR, model=factorised-r32, n_sites=9, seed=0 | n_params=1188, precision_at_k=0.15, rho=0.1916 | f82ad67 |
| `313b2978` | real_landscape_factorisation | budget=500, landscape=DHFR, model=factorised-r8, n_sites=9, seed=0 | n_params=324, precision_at_k=0.18, rho=0.2096 | f82ad67 |
| `e8aea3db` | real_landscape_factorisation | budget=500, landscape=DHFR, model=pairwise, n_sites=9, seed=0 | n_params=612, precision_at_k=0.14, rho=0.1977 | f82ad67 |
| `55913573` | real_landscape_factorisation | budget=500, landscape=DHFR, model=additive, n_sites=9, seed=0 | n_params=36, precision_at_k=0.13, rho=0.2109 | f82ad67 |
| `e6468288` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=factorised-r32, n_sites=4, seed=2 | n_params=2640, precision_at_k=0.57, rho=0.2508 | f82ad67 |
| `30afee4d` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=factorised-r8, n_sites=4, seed=2 | n_params=720, precision_at_k=0.59, rho=0.267 | f82ad67 |
| `35ca1ae5` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=pairwise, n_sites=4, seed=2 | n_params=2480, precision_at_k=0.57, rho=0.254 | f82ad67 |
| `1a62682f` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=additive, n_sites=4, seed=2 | n_params=80, precision_at_k=0.27, rho=0.261 | f82ad67 |
| `4f83b771` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=factorised-r32, n_sites=4, seed=2 | n_params=2640, precision_at_k=0.37, rho=0.1389 | f82ad67 |
| `505041b1` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=factorised-r8, n_sites=4, seed=2 | n_params=720, precision_at_k=0.35, rho=0.2219 | f82ad67 |
| `59904338` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=pairwise, n_sites=4, seed=2 | n_params=2480, precision_at_k=0.42, rho=0.2224 | f82ad67 |
| `4111e849` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=additive, n_sites=4, seed=2 | n_params=80, precision_at_k=0.28, rho=0.2443 | f82ad67 |
| `d5e453ba` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=factorised-r32, n_sites=4, seed=2 | n_params=2640, precision_at_k=0.29, rho=0.2105 | f82ad67 |
| `46c8c98e` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=factorised-r8, n_sites=4, seed=2 | n_params=720, precision_at_k=0.27, rho=0.1835 | f82ad67 |
| `94e57fa4` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=pairwise, n_sites=4, seed=2 | n_params=2480, precision_at_k=0.26, rho=0.2404 | f82ad67 |
| `eb913e2b` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=additive, n_sites=4, seed=2 | n_params=80, precision_at_k=0.3, rho=0.233 | f82ad67 |
| `531beaec` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=factorised-r32, n_sites=4, seed=1 | n_params=2640, precision_at_k=0.48, rho=0.2451 | f82ad67 |
| `f9029a0c` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=factorised-r8, n_sites=4, seed=1 | n_params=720, precision_at_k=0.49, rho=0.2621 | f82ad67 |
| `591d8e3c` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=pairwise, n_sites=4, seed=1 | n_params=2480, precision_at_k=0.5, rho=0.2481 | f82ad67 |
| `730b7978` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=additive, n_sites=4, seed=1 | n_params=80, precision_at_k=0.31, rho=0.2678 | f82ad67 |
| `7f74a697` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=factorised-r32, n_sites=4, seed=1 | n_params=2640, precision_at_k=0.41, rho=0.1325 | f82ad67 |
| `0375f1a0` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=factorised-r8, n_sites=4, seed=1 | n_params=720, precision_at_k=0.38, rho=0.1976 | f82ad67 |
| `78171da2` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=pairwise, n_sites=4, seed=1 | n_params=2480, precision_at_k=0.4, rho=0.2104 | f82ad67 |
| `db7f0aa5` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=additive, n_sites=4, seed=1 | n_params=80, precision_at_k=0.27, rho=0.2616 | f82ad67 |
| `bb182e2d` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=factorised-r32, n_sites=4, seed=1 | n_params=2640, precision_at_k=0.18, rho=0.1911 | f82ad67 |
| `ce9eb151` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=factorised-r8, n_sites=4, seed=1 | n_params=720, precision_at_k=0.16, rho=0.1472 | f82ad67 |
| `acb5bd04` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=pairwise, n_sites=4, seed=1 | n_params=2480, precision_at_k=0.18, rho=0.2411 | f82ad67 |
| `98284339` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=additive, n_sites=4, seed=1 | n_params=80, precision_at_k=0.17, rho=0.246 | f82ad67 |
| `5e18211b` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=factorised-r32, n_sites=4, seed=0 | n_params=2640, precision_at_k=0.51, rho=0.2553 | f82ad67 |
| `e724d9e5` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=factorised-r8, n_sites=4, seed=0 | n_params=720, precision_at_k=0.53, rho=0.2636 | f82ad67 |
| `506897a6` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=pairwise, n_sites=4, seed=0 | n_params=2480, precision_at_k=0.5, rho=0.258 | f82ad67 |
| `796e39da` | real_landscape_factorisation | budget=8000, landscape=TrpB4, model=additive, n_sites=4, seed=0 | n_params=80, precision_at_k=0.24, rho=0.2664 | f82ad67 |
| `33b7d632` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=factorised-r32, n_sites=4, seed=0 | n_params=2640, precision_at_k=0.38, rho=0.1467 | f82ad67 |
| `0f206d27` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=factorised-r8, n_sites=4, seed=0 | n_params=720, precision_at_k=0.28, rho=0.2007 | f82ad67 |
| `51c94cdd` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=pairwise, n_sites=4, seed=0 | n_params=2480, precision_at_k=0.47, rho=0.2265 | f82ad67 |
| `ed33a433` | real_landscape_factorisation | budget=2000, landscape=TrpB4, model=additive, n_sites=4, seed=0 | n_params=80, precision_at_k=0.27, rho=0.2774 | f82ad67 |
| `4a250de5` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=factorised-r32, n_sites=4, seed=0 | n_params=2640, precision_at_k=0.26, rho=0.1759 | f82ad67 |
| `c060bae2` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=factorised-r8, n_sites=4, seed=0 | n_params=720, precision_at_k=0.28, rho=0.1632 | f82ad67 |
| `bfb02749` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=pairwise, n_sites=4, seed=0 | n_params=2480, precision_at_k=0.27, rho=0.2336 | f82ad67 |
| `7e22dc85` | real_landscape_factorisation | budget=500, landscape=TrpB4, model=additive, n_sites=4, seed=0 | n_params=80, precision_at_k=0.27, rho=0.2394 | f82ad67 |
| `5e4f8b97` | real_landscape_factorisation | budget=8000, landscape=GB1, model=factorised-r32, n_sites=4, seed=2 | n_params=2640, precision_at_k=0.56, rho=0.3234 | f82ad67 |
| `f12152c0` | real_landscape_factorisation | budget=8000, landscape=GB1, model=factorised-r8, n_sites=4, seed=2 | n_params=720, precision_at_k=0.57, rho=0.3475 | f82ad67 |
| `8473b67f` | real_landscape_factorisation | budget=8000, landscape=GB1, model=pairwise, n_sites=4, seed=2 | n_params=2480, precision_at_k=0.57, rho=0.3351 | f82ad67 |
| `126a0db7` | real_landscape_factorisation | budget=8000, landscape=GB1, model=additive, n_sites=4, seed=2 | n_params=80, precision_at_k=0.21, rho=0.4869 | f82ad67 |
| `371572d5` | real_landscape_factorisation | budget=2000, landscape=GB1, model=factorised-r32, n_sites=4, seed=2 | n_params=2640, precision_at_k=0.25, rho=0.1181 | f82ad67 |
| `f707d37e` | real_landscape_factorisation | budget=2000, landscape=GB1, model=factorised-r8, n_sites=4, seed=2 | n_params=720, precision_at_k=0.32, rho=0.2345 | f82ad67 |
| `9b5f5f87` | real_landscape_factorisation | budget=2000, landscape=GB1, model=pairwise, n_sites=4, seed=2 | n_params=2480, precision_at_k=0.41, rho=0.2827 | f82ad67 |
| `a3b5a2f4` | real_landscape_factorisation | budget=2000, landscape=GB1, model=additive, n_sites=4, seed=2 | n_params=80, precision_at_k=0.2, rho=0.4442 | f82ad67 |
| `1c266a9a` | real_landscape_factorisation | budget=500, landscape=GB1, model=factorised-r32, n_sites=4, seed=2 | n_params=2640, precision_at_k=0.12, rho=0.2909 | f82ad67 |
| `c86ebdb9` | real_landscape_factorisation | budget=500, landscape=GB1, model=factorised-r8, n_sites=4, seed=2 | n_params=720, precision_at_k=0.14, rho=0.2787 | f82ad67 |
| `c2b7d7a6` | real_landscape_factorisation | budget=500, landscape=GB1, model=pairwise, n_sites=4, seed=2 | n_params=2480, precision_at_k=0.12, rho=0.3718 | f82ad67 |
| `fa1e3935` | real_landscape_factorisation | budget=500, landscape=GB1, model=additive, n_sites=4, seed=2 | n_params=80, precision_at_k=0.15, rho=0.3674 | f82ad67 |
| `1f7de9c3` | real_landscape_factorisation | budget=8000, landscape=GB1, model=factorised-r32, n_sites=4, seed=1 | n_params=2640, precision_at_k=0.43, rho=0.3145 | f82ad67 |
| `ef18beee` | real_landscape_factorisation | budget=8000, landscape=GB1, model=factorised-r8, n_sites=4, seed=1 | n_params=720, precision_at_k=0.42, rho=0.3321 | f82ad67 |
| `7c3b17a4` | real_landscape_factorisation | budget=8000, landscape=GB1, model=pairwise, n_sites=4, seed=1 | n_params=2480, precision_at_k=0.44, rho=0.3284 | f82ad67 |
| `13cd0262` | real_landscape_factorisation | budget=8000, landscape=GB1, model=additive, n_sites=4, seed=1 | n_params=80, precision_at_k=0.24, rho=0.4945 | f82ad67 |
| `792f7653` | real_landscape_factorisation | budget=2000, landscape=GB1, model=factorised-r32, n_sites=4, seed=1 | n_params=2640, precision_at_k=0.21, rho=0.1545 | f82ad67 |
| `3322902d` | real_landscape_factorisation | budget=2000, landscape=GB1, model=factorised-r8, n_sites=4, seed=1 | n_params=720, precision_at_k=0.28, rho=0.2449 | f82ad67 |
| `31075c52` | real_landscape_factorisation | budget=2000, landscape=GB1, model=pairwise, n_sites=4, seed=1 | n_params=2480, precision_at_k=0.24, rho=0.3113 | f82ad67 |
| `d8b14d65` | real_landscape_factorisation | budget=2000, landscape=GB1, model=additive, n_sites=4, seed=1 | n_params=80, precision_at_k=0.1, rho=0.4587 | f82ad67 |
| `f3d2bd37` | real_landscape_factorisation | budget=500, landscape=GB1, model=factorised-r32, n_sites=4, seed=1 | n_params=2640, precision_at_k=0.15, rho=0.2351 | f82ad67 |
| `28e6314c` | real_landscape_factorisation | budget=500, landscape=GB1, model=factorised-r8, n_sites=4, seed=1 | n_params=720, precision_at_k=0.18, rho=0.2266 | f82ad67 |
| `747b6fcc` | real_landscape_factorisation | budget=500, landscape=GB1, model=pairwise, n_sites=4, seed=1 | n_params=2480, precision_at_k=0.13, rho=0.4155 | f82ad67 |
| `7c5f4a15` | real_landscape_factorisation | budget=500, landscape=GB1, model=additive, n_sites=4, seed=1 | n_params=80, precision_at_k=0.13, rho=0.4369 | f82ad67 |
| `e66582ae` | real_landscape_factorisation | budget=8000, landscape=GB1, model=factorised-r32, n_sites=4, seed=0 | n_params=2640, precision_at_k=0.51, rho=0.3306 | f82ad67 |
| `37c98bbd` | real_landscape_factorisation | budget=8000, landscape=GB1, model=factorised-r8, n_sites=4, seed=0 | n_params=720, precision_at_k=0.51, rho=0.3508 | f82ad67 |
| `d48f933b` | real_landscape_factorisation | budget=8000, landscape=GB1, model=pairwise, n_sites=4, seed=0 | n_params=2480, precision_at_k=0.5, rho=0.3416 | f82ad67 |
| `a81baf7c` | real_landscape_factorisation | budget=8000, landscape=GB1, model=additive, n_sites=4, seed=0 | n_params=80, precision_at_k=0.12, rho=0.5313 | f82ad67 |
| `ad2b3610` | real_landscape_factorisation | budget=2000, landscape=GB1, model=factorised-r32, n_sites=4, seed=0 | n_params=2640, precision_at_k=0.32, rho=0.1485 | f82ad67 |
| `43caefaa` | real_landscape_factorisation | budget=2000, landscape=GB1, model=factorised-r8, n_sites=4, seed=0 | n_params=720, precision_at_k=0.35, rho=0.2545 | f82ad67 |
| `8b6c6a16` | real_landscape_factorisation | budget=2000, landscape=GB1, model=pairwise, n_sites=4, seed=0 | n_params=2480, precision_at_k=0.41, rho=0.3181 | f82ad67 |
| `eccc8e14` | real_landscape_factorisation | budget=2000, landscape=GB1, model=additive, n_sites=4, seed=0 | n_params=80, precision_at_k=0.2, rho=0.5326 | f82ad67 |
| `a36de651` | real_landscape_factorisation | budget=500, landscape=GB1, model=factorised-r32, n_sites=4, seed=0 | n_params=2640, precision_at_k=0.27, rho=0.2295 | f82ad67 |
| `3555fec9` | real_landscape_factorisation | budget=500, landscape=GB1, model=factorised-r8, n_sites=4, seed=0 | n_params=720, precision_at_k=0.3, rho=0.1921 | f82ad67 |
| `c8e566ea` | real_landscape_factorisation | budget=500, landscape=GB1, model=pairwise, n_sites=4, seed=0 | n_params=2480, precision_at_k=0.28, rho=0.4265 | f82ad67 |
| `f02965f7` | real_landscape_factorisation | budget=500, landscape=GB1, model=additive, n_sites=4, seed=0 | n_params=80, precision_at_k=0.24, rho=0.4799 | f82ad67 |
| `625a7168` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=32, seed=2 | n_params=2.112e+04, rho=0.3757 | f82ad67 |
| `798d61ce` | surrogate_scaling | budget=2000, model=pairwise, n_sites=32, seed=2 | n_params=1.99e+05, rho=0.5833 | f82ad67 |
| `0dc7a025` | surrogate_scaling | budget=2000, model=additive, n_sites=32, seed=2 | n_params=640, rho=0.596 | f82ad67 |
| `5df08849` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=32, seed=1 | n_params=2.112e+04, rho=0.3409 | f82ad67 |
| `1d6ce5ba` | surrogate_scaling | budget=2000, model=pairwise, n_sites=32, seed=1 | n_params=1.99e+05, rho=0.5884 | f82ad67 |
| `f1805341` | surrogate_scaling | budget=2000, model=additive, n_sites=32, seed=1 | n_params=640, rho=0.6062 | f82ad67 |
| `7399f981` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=32, seed=0 | n_params=2.112e+04, rho=0.2772 | f82ad67 |
| `8ffcab2e` | surrogate_scaling | budget=2000, model=pairwise, n_sites=32, seed=0 | n_params=1.99e+05, rho=0.5673 | f82ad67 |
| `8ac704e1` | surrogate_scaling | budget=2000, model=additive, n_sites=32, seed=0 | n_params=640, rho=0.5949 | f82ad67 |
| `f14c5cc6` | surrogate_scaling | budget=8000, model=factorised-r32, n_sites=16, seed=2 | n_params=1.056e+04, rho=0.4897 | f82ad67 |
| `70192a9b` | surrogate_scaling | budget=8000, model=pairwise, n_sites=16, seed=2 | n_params=4.832e+04, rho=0.7715 | f82ad67 |
| `3aa90396` | surrogate_scaling | budget=8000, model=additive, n_sites=16, seed=2 | n_params=320, rho=0.7171 | f82ad67 |
| `d5b90683` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=16, seed=2 | n_params=1.056e+04, rho=0.5975 | f82ad67 |
| `9c49be8c` | surrogate_scaling | budget=2000, model=pairwise, n_sites=16, seed=2 | n_params=4.832e+04, rho=0.6943 | f82ad67 |
| `d1fe081c` | surrogate_scaling | budget=2000, model=additive, n_sites=16, seed=2 | n_params=320, rho=0.6825 | f82ad67 |
| `fafbe2c1` | surrogate_scaling | budget=8000, model=factorised-r32, n_sites=16, seed=1 | n_params=1.056e+04, rho=0.4807 | f82ad67 |
| `f9608f4d` | surrogate_scaling | budget=8000, model=pairwise, n_sites=16, seed=1 | n_params=4.832e+04, rho=0.7376 | f82ad67 |
| `671312d6` | surrogate_scaling | budget=8000, model=additive, n_sites=16, seed=1 | n_params=320, rho=0.6655 | f82ad67 |
| `3dd0ac00` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=16, seed=1 | n_params=1.056e+04, rho=0.4843 | f82ad67 |
| `ed896c3a` | surrogate_scaling | budget=2000, model=pairwise, n_sites=16, seed=1 | n_params=4.832e+04, rho=0.6436 | f82ad67 |
| `8fbf2086` | surrogate_scaling | budget=2000, model=additive, n_sites=16, seed=1 | n_params=320, rho=0.6333 | f82ad67 |
| `a78346de` | surrogate_scaling | budget=8000, model=factorised-r32, n_sites=16, seed=0 | n_params=1.056e+04, rho=0.5335 | f82ad67 |
| `e8506cd6` | surrogate_scaling | budget=8000, model=pairwise, n_sites=16, seed=0 | n_params=4.832e+04, rho=0.7737 | f82ad67 |
| `de50932c` | surrogate_scaling | budget=8000, model=additive, n_sites=16, seed=0 | n_params=320, rho=0.7234 | f82ad67 |
| `6586867f` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=16, seed=0 | n_params=1.056e+04, rho=0.6055 | f82ad67 |
| `35645aef` | surrogate_scaling | budget=2000, model=pairwise, n_sites=16, seed=0 | n_params=4.832e+04, rho=0.693 | f82ad67 |
| `4c2236e2` | surrogate_scaling | budget=2000, model=additive, n_sites=16, seed=0 | n_params=320, rho=0.6955 | f82ad67 |
| `59fae373` | surrogate_scaling | budget=8000, model=factorised-r32, n_sites=8, seed=2 | n_params=5280, rho=0.6684 | f82ad67 |
| `01dd1044` | surrogate_scaling | budget=8000, model=pairwise, n_sites=8, seed=2 | n_params=1.136e+04, rho=0.9207 | f82ad67 |
| `c8f41b25` | surrogate_scaling | budget=8000, model=additive, n_sites=8, seed=2 | n_params=160, rho=0.6581 | f82ad67 |
| `997e9f7d` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=8, seed=2 | n_params=5280, rho=0.577 | f82ad67 |
| `6621fde8` | surrogate_scaling | budget=2000, model=pairwise, n_sites=8, seed=2 | n_params=1.136e+04, rho=0.7173 | f82ad67 |
| `ac052808` | surrogate_scaling | budget=2000, model=additive, n_sites=8, seed=2 | n_params=160, rho=0.6311 | f82ad67 |
| `6068d05e` | surrogate_scaling | budget=8000, model=factorised-r32, n_sites=8, seed=1 | n_params=5280, rho=0.6882 | f82ad67 |
| `ba76d85d` | surrogate_scaling | budget=8000, model=pairwise, n_sites=8, seed=1 | n_params=1.136e+04, rho=0.9274 | f82ad67 |
| `2e52e980` | surrogate_scaling | budget=8000, model=additive, n_sites=8, seed=1 | n_params=160, rho=0.6793 | f82ad67 |
| `939716aa` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=8, seed=1 | n_params=5280, rho=0.5485 | f82ad67 |
| `6482cd7e` | surrogate_scaling | budget=2000, model=pairwise, n_sites=8, seed=1 | n_params=1.136e+04, rho=0.727 | f82ad67 |
| `9f42a350` | surrogate_scaling | budget=2000, model=additive, n_sites=8, seed=1 | n_params=160, rho=0.6529 | f82ad67 |
| `a5a76161` | surrogate_scaling | budget=8000, model=factorised-r32, n_sites=8, seed=0 | n_params=5280, rho=0.7054 | f82ad67 |
| `fdb94e01` | surrogate_scaling | budget=8000, model=pairwise, n_sites=8, seed=0 | n_params=1.136e+04, rho=0.9267 | f82ad67 |
| `64423723` | surrogate_scaling | budget=8000, model=additive, n_sites=8, seed=0 | n_params=160, rho=0.7033 | f82ad67 |
| `4c31a54b` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=8, seed=0 | n_params=5280, rho=0.6058 | f82ad67 |
| `9e262e55` | surrogate_scaling | budget=2000, model=pairwise, n_sites=8, seed=0 | n_params=1.136e+04, rho=0.7474 | f82ad67 |
| `24b48fec` | surrogate_scaling | budget=2000, model=additive, n_sites=8, seed=0 | n_params=160, rho=0.6828 | f82ad67 |
| `aa153b52` | surrogate_scaling | budget=8000, model=factorised-r32, n_sites=4, seed=2 | n_params=2640, rho=0.9848 | f82ad67 |
| `5930a467` | surrogate_scaling | budget=8000, model=pairwise, n_sites=4, seed=2 | n_params=2480, rho=0.9991 | f82ad67 |
| `b612bdec` | surrogate_scaling | budget=8000, model=additive, n_sites=4, seed=2 | n_params=80, rho=0.734 | f82ad67 |
| `a8a92b40` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=4, seed=2 | n_params=2640, rho=0.8929 | f82ad67 |
| `90307bd8` | surrogate_scaling | budget=2000, model=pairwise, n_sites=4, seed=2 | n_params=2480, rho=0.931 | f82ad67 |
| `6ce9bb45` | surrogate_scaling | budget=2000, model=additive, n_sites=4, seed=2 | n_params=80, rho=0.7199 | f82ad67 |
| `4535ee06` | surrogate_scaling | budget=8000, model=factorised-r32, n_sites=4, seed=1 | n_params=2640, rho=0.9822 | f82ad67 |
| `071dec14` | surrogate_scaling | budget=8000, model=pairwise, n_sites=4, seed=1 | n_params=2480, rho=0.999 | f82ad67 |
| `08b614be` | surrogate_scaling | budget=8000, model=additive, n_sites=4, seed=1 | n_params=80, rho=0.6464 | f82ad67 |
| `42e71149` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=4, seed=1 | n_params=2640, rho=0.8595 | f82ad67 |
| `d65f7de1` | surrogate_scaling | budget=2000, model=pairwise, n_sites=4, seed=1 | n_params=2480, rho=0.9096 | f82ad67 |
| `0f1fad3c` | surrogate_scaling | budget=2000, model=additive, n_sites=4, seed=1 | n_params=80, rho=0.6315 | f82ad67 |
| `abdf1b36` | surrogate_scaling | budget=8000, model=factorised-r32, n_sites=4, seed=0 | n_params=2640, rho=0.9848 | f82ad67 |
| `97e6559a` | surrogate_scaling | budget=8000, model=pairwise, n_sites=4, seed=0 | n_params=2480, rho=0.999 | f82ad67 |
| `4da1fea3` | surrogate_scaling | budget=8000, model=additive, n_sites=4, seed=0 | n_params=80, rho=0.7001 | f82ad67 |
| `bce76566` | surrogate_scaling | budget=2000, model=factorised-r32, n_sites=4, seed=0 | n_params=2640, rho=0.8712 | f82ad67 |
| `f6fae7e9` | surrogate_scaling | budget=2000, model=pairwise, n_sites=4, seed=0 | n_params=2480, rho=0.9261 | f82ad67 |
| `7fc8d169` | surrogate_scaling | budget=2000, model=additive, n_sites=4, seed=0 | n_params=80, rho=0.6884 | f82ad67 |
| `45d0c227` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=32, seed=2 | n_params=5760, rho=0.3683 | f82ad67 |
| `61effceb` | surrogate_scaling | budget=2000, model=pairwise, n_sites=32, seed=2 | n_params=1.99e+05, rho=0.5789 | f82ad67 |
| `1d765981` | surrogate_scaling | budget=2000, model=additive, n_sites=32, seed=2 | n_params=640, rho=0.5896 | f82ad67 |
| `3fc9419a` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=32, seed=2 | n_params=5760, rho=0.2927 | f82ad67 |
| `26775db5` | surrogate_scaling | budget=500, model=pairwise, n_sites=32, seed=2 | n_params=1.99e+05, rho=0.3988 | f82ad67 |
| `2d87ffa8` | surrogate_scaling | budget=500, model=additive, n_sites=32, seed=2 | n_params=640, rho=0.2981 | f82ad67 |
| `a1c3ff8d` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=32, seed=1 | n_params=5760, rho=0.3796 | f82ad67 |
| `2a59e000` | surrogate_scaling | budget=2000, model=pairwise, n_sites=32, seed=1 | n_params=1.99e+05, rho=0.5907 | f82ad67 |
| `4fc190ca` | surrogate_scaling | budget=2000, model=additive, n_sites=32, seed=1 | n_params=640, rho=0.6031 | f82ad67 |
| `2430d073` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=32, seed=1 | n_params=5760, rho=0.2121 | f82ad67 |
| `d610c453` | surrogate_scaling | budget=500, model=pairwise, n_sites=32, seed=1 | n_params=1.99e+05, rho=0.3775 | f82ad67 |
| `5ceb4251` | surrogate_scaling | budget=500, model=additive, n_sites=32, seed=1 | n_params=640, rho=0.324 | f82ad67 |
| `be8202f3` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=32, seed=0 | n_params=5760, rho=0.3642 | f82ad67 |
| `234ea697` | surrogate_scaling | budget=2000, model=pairwise, n_sites=32, seed=0 | n_params=1.99e+05, rho=0.5652 | f82ad67 |
| `d4d4ec91` | surrogate_scaling | budget=2000, model=additive, n_sites=32, seed=0 | n_params=640, rho=0.591 | f82ad67 |
| `e638da5f` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=32, seed=0 | n_params=5760, rho=0.1698 | f82ad67 |
| `2bdbf09a` | surrogate_scaling | budget=500, model=pairwise, n_sites=32, seed=0 | n_params=1.99e+05, rho=0.3905 | f82ad67 |
| `d00ea704` | surrogate_scaling | budget=500, model=additive, n_sites=32, seed=0 | n_params=640, rho=0.3468 | f82ad67 |
| `0cbcf634` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=16, seed=2 | n_params=2880, rho=0.4441 | f82ad67 |
| `fd875313` | surrogate_scaling | budget=2000, model=pairwise, n_sites=16, seed=2 | n_params=4.832e+04, rho=0.7009 | f82ad67 |
| `542d380a` | surrogate_scaling | budget=2000, model=additive, n_sites=16, seed=2 | n_params=320, rho=0.6891 | f82ad67 |
| `49992094` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=16, seed=2 | n_params=2880, rho=0.4969 | f82ad67 |
| `750e2f41` | surrogate_scaling | budget=500, model=pairwise, n_sites=16, seed=2 | n_params=4.832e+04, rho=0.533 | f82ad67 |
| `7d68c8f8` | surrogate_scaling | budget=500, model=additive, n_sites=16, seed=2 | n_params=320, rho=0.5237 | f82ad67 |
| `49c400b7` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=16, seed=1 | n_params=2880, rho=0.3794 | f82ad67 |
| `8483bf1b` | surrogate_scaling | budget=2000, model=pairwise, n_sites=16, seed=1 | n_params=4.832e+04, rho=0.6429 | f82ad67 |
| `09e846f1` | surrogate_scaling | budget=2000, model=additive, n_sites=16, seed=1 | n_params=320, rho=0.6315 | f82ad67 |
| `bbe8dd4c` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=16, seed=1 | n_params=2880, rho=0.3991 | f82ad67 |
| `b813a0a2` | surrogate_scaling | budget=500, model=pairwise, n_sites=16, seed=1 | n_params=4.832e+04, rho=0.4746 | f82ad67 |
| `b439eb40` | surrogate_scaling | budget=500, model=additive, n_sites=16, seed=1 | n_params=320, rho=0.4639 | f82ad67 |
| `48548c72` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=16, seed=0 | n_params=2880, rho=0.4277 | f82ad67 |
| `ff98d199` | surrogate_scaling | budget=2000, model=pairwise, n_sites=16, seed=0 | n_params=4.832e+04, rho=0.6982 | f82ad67 |
| `04630559` | surrogate_scaling | budget=2000, model=additive, n_sites=16, seed=0 | n_params=320, rho=0.7012 | f82ad67 |
| `8539adea` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=16, seed=0 | n_params=2880, rho=0.5012 | f82ad67 |
| `7ee63cd3` | surrogate_scaling | budget=500, model=pairwise, n_sites=16, seed=0 | n_params=4.832e+04, rho=0.5358 | f82ad67 |
| `a4632f96` | surrogate_scaling | budget=500, model=additive, n_sites=16, seed=0 | n_params=320, rho=0.5171 | f82ad67 |
| `63b983a6` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=8, seed=2 | n_params=1440, rho=0.3963 | f82ad67 |
| `2e209175` | surrogate_scaling | budget=2000, model=pairwise, n_sites=8, seed=2 | n_params=1.136e+04, rho=0.7054 | f82ad67 |
| `0a4d467b` | surrogate_scaling | budget=2000, model=additive, n_sites=8, seed=2 | n_params=160, rho=0.6261 | f82ad67 |
| `545c601b` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=8, seed=2 | n_params=1440, rho=0.4633 | f82ad67 |
| `67c9a90f` | surrogate_scaling | budget=500, model=pairwise, n_sites=8, seed=2 | n_params=1.136e+04, rho=0.5782 | f82ad67 |
| `aa1b2e76` | surrogate_scaling | budget=500, model=additive, n_sites=8, seed=2 | n_params=160, rho=0.5553 | f82ad67 |
| `00944796` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=8, seed=1 | n_params=1440, rho=0.4226 | f82ad67 |
| `a994020d` | surrogate_scaling | budget=2000, model=pairwise, n_sites=8, seed=1 | n_params=1.136e+04, rho=0.7274 | f82ad67 |
| `b69c6f41` | surrogate_scaling | budget=2000, model=additive, n_sites=8, seed=1 | n_params=160, rho=0.6563 | f82ad67 |
| `fe022644` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=8, seed=1 | n_params=1440, rho=0.4594 | f82ad67 |
| `4638c241` | surrogate_scaling | budget=500, model=pairwise, n_sites=8, seed=1 | n_params=1.136e+04, rho=0.5733 | f82ad67 |
| `fceddc98` | surrogate_scaling | budget=500, model=additive, n_sites=8, seed=1 | n_params=160, rho=0.5431 | f82ad67 |
| `b6cd5a7a` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=8, seed=0 | n_params=1440, rho=0.4175 | f82ad67 |
| `b146a181` | surrogate_scaling | budget=2000, model=pairwise, n_sites=8, seed=0 | n_params=1.136e+04, rho=0.7491 | f82ad67 |
| `63810fd0` | surrogate_scaling | budget=2000, model=additive, n_sites=8, seed=0 | n_params=160, rho=0.6853 | f82ad67 |
| `2484f6ac` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=8, seed=0 | n_params=1440, rho=0.4847 | f82ad67 |
| `795bdb3d` | surrogate_scaling | budget=500, model=pairwise, n_sites=8, seed=0 | n_params=1.136e+04, rho=0.6335 | f82ad67 |
| `499bc4b6` | surrogate_scaling | budget=500, model=additive, n_sites=8, seed=0 | n_params=160, rho=0.5963 | f82ad67 |
| `93155314` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=4, seed=2 | n_params=720, rho=0.7295 | f82ad67 |
| `71f0a2a2` | surrogate_scaling | budget=2000, model=pairwise, n_sites=4, seed=2 | n_params=2480, rho=0.9309 | f82ad67 |
| `c5096957` | surrogate_scaling | budget=2000, model=additive, n_sites=4, seed=2 | n_params=80, rho=0.721 | f82ad67 |
| `cd21fffa` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=4, seed=2 | n_params=720, rho=0.5362 | f82ad67 |
| `2047cf5f` | surrogate_scaling | budget=500, model=pairwise, n_sites=4, seed=2 | n_params=2480, rho=0.7577 | f82ad67 |
| `a6827f23` | surrogate_scaling | budget=500, model=additive, n_sites=4, seed=2 | n_params=80, rho=0.6821 | f82ad67 |
| `068ff22c` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=4, seed=1 | n_params=720, rho=0.6551 | f82ad67 |
| `2fae4e21` | surrogate_scaling | budget=2000, model=pairwise, n_sites=4, seed=1 | n_params=2480, rho=0.9214 | f82ad67 |
| `980df064` | surrogate_scaling | budget=2000, model=additive, n_sites=4, seed=1 | n_params=80, rho=0.6344 | f82ad67 |
| `31ddc19c` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=4, seed=1 | n_params=720, rho=0.4716 | f82ad67 |
| `39e2cfff` | surrogate_scaling | budget=500, model=pairwise, n_sites=4, seed=1 | n_params=2480, rho=0.685 | f82ad67 |
| `c8722c8a` | surrogate_scaling | budget=500, model=additive, n_sites=4, seed=1 | n_params=80, rho=0.6024 | f82ad67 |
| `20cd0695` | surrogate_scaling | budget=2000, model=factorised-r8, n_sites=4, seed=0 | n_params=720, rho=0.724 | f82ad67 |
| `a7ad629c` | surrogate_scaling | budget=2000, model=pairwise, n_sites=4, seed=0 | n_params=2480, rho=0.9212 | f82ad67 |
| `3c9ad151` | surrogate_scaling | budget=2000, model=additive, n_sites=4, seed=0 | n_params=80, rho=0.6889 | f82ad67 |
| `c8cb9c45` | surrogate_scaling | budget=500, model=factorised-r8, n_sites=4, seed=0 | n_params=720, rho=0.4788 | f82ad67 |
| `15bb09b6` | surrogate_scaling | budget=500, model=pairwise, n_sites=4, seed=0 | n_params=2480, rho=0.742 | f82ad67 |
| `b4de51d0` | surrogate_scaling | budget=500, model=additive, n_sites=4, seed=0 | n_params=80, rho=0.6647 | f82ad67 |
| `59f5f1ac` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.95, seed=4 | best=5.055, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `738c892e` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.95, seed=4 | best=13.89, per_step_cost=1, spent=2000, steps=1872 | f82ad67 |
| `407f5c61` | dimension_sweep | arm=greedy, n_sites=64, rho=0.95, seed=4 | best=1.462, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `ace273d6` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.95, seed=3 | best=6.689, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `9684c753` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.95, seed=3 | best=13.66, per_step_cost=1, spent=2000, steps=1881 | f82ad67 |
| `1db4eedf` | dimension_sweep | arm=greedy, n_sites=64, rho=0.95, seed=3 | best=1.819, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `e39fd59c` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.95, seed=2 | best=4.903, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `91eab7ff` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.95, seed=2 | best=13.38, per_step_cost=1, spent=2000, steps=1876 | f82ad67 |
| `30818924` | dimension_sweep | arm=greedy, n_sites=64, rho=0.95, seed=2 | best=2.096, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `11e480ab` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.95, seed=1 | best=4.742, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `e44f436f` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.95, seed=1 | best=13.32, per_step_cost=1, spent=2000, steps=1869 | f82ad67 |
| `82463a75` | dimension_sweep | arm=greedy, n_sites=64, rho=0.95, seed=1 | best=-0.01577, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `3ba3220a` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.95, seed=0 | best=5.18, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `f13e8fd7` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.95, seed=0 | best=13.08, per_step_cost=1, spent=2000, steps=1879 | f82ad67 |
| `c6d6604e` | dimension_sweep | arm=greedy, n_sites=64, rho=0.95, seed=0 | best=-1.027, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `083e1328` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.8, seed=4 | best=5.055, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `73d23cea` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.8, seed=4 | best=6.248, per_step_cost=1, spent=2000, steps=1500 | f82ad67 |
| `8b5a326e` | dimension_sweep | arm=greedy, n_sites=64, rho=0.8, seed=4 | best=1.462, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `75cbe0ea` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.8, seed=3 | best=6.689, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `dd68f13b` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.8, seed=3 | best=7.182, per_step_cost=1, spent=2000, steps=1555 | f82ad67 |
| `f720bf87` | dimension_sweep | arm=greedy, n_sites=64, rho=0.8, seed=3 | best=1.819, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `78f49ab0` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.8, seed=2 | best=4.903, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `7cd60262` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.8, seed=2 | best=6.024, per_step_cost=1, spent=2000, steps=1525 | f82ad67 |
| `1304b53a` | dimension_sweep | arm=greedy, n_sites=64, rho=0.8, seed=2 | best=2.096, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `7a40b466` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.8, seed=1 | best=4.742, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `561af15d` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.8, seed=1 | best=5.072, per_step_cost=1, spent=2000, steps=1552 | f82ad67 |
| `76539494` | dimension_sweep | arm=greedy, n_sites=64, rho=0.8, seed=1 | best=-0.01577, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `9f5f2a99` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.8, seed=0 | best=5.18, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `2c2f09fe` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.8, seed=0 | best=6.997, per_step_cost=1, spent=2000, steps=1530 | f82ad67 |
| `3457cead` | dimension_sweep | arm=greedy, n_sites=64, rho=0.8, seed=0 | best=-1.027, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `22388dec` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.5, seed=4 | best=5.055, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `8f16174b` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.5, seed=4 | best=5.451, per_step_cost=1, spent=2000, steps=1195 | f82ad67 |
| `54ae1b20` | dimension_sweep | arm=greedy, n_sites=64, rho=0.5, seed=4 | best=1.462, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `eed60e53` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.5, seed=3 | best=6.689, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `93a8cdd2` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.5, seed=3 | best=5.469, per_step_cost=1, spent=2000, steps=1184 | f82ad67 |
| `6f1deb0e` | dimension_sweep | arm=greedy, n_sites=64, rho=0.5, seed=3 | best=1.819, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `45626735` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.5, seed=2 | best=4.903, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `fd4ceeb0` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.5, seed=2 | best=4.235, per_step_cost=1, spent=2000, steps=1194 | f82ad67 |
| `1d658ea5` | dimension_sweep | arm=greedy, n_sites=64, rho=0.5, seed=2 | best=2.096, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `adca923a` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.5, seed=1 | best=4.742, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `dac69a47` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.5, seed=1 | best=4.773, per_step_cost=1, spent=2000, steps=1163 | f82ad67 |
| `0a2c6e4c` | dimension_sweep | arm=greedy, n_sites=64, rho=0.5, seed=1 | best=-0.01577, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `ef30136b` | dimension_sweep | arm=sample-topB, n_sites=64, rho=0.5, seed=0 | best=5.18, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `831801ac` | dimension_sweep | arm=lookahead, n_sites=64, rho=0.5, seed=0 | best=3.84, per_step_cost=1, spent=2000, steps=1190 | f82ad67 |
| `48e14999` | dimension_sweep | arm=greedy, n_sites=64, rho=0.5, seed=0 | best=-1.027, per_step_cost=1216, spent=1216, steps=1 | f82ad67 |
| `5cd8ae77` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.95, seed=4 | best=5.394, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `a36c282c` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.95, seed=4 | best=12.53, per_step_cost=1, spent=2000, steps=1862 | f82ad67 |
| `fbe7715b` | dimension_sweep | arm=greedy, n_sites=32, rho=0.95, seed=4 | best=1.529, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `66b18ad4` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.95, seed=3 | best=5.752, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `dbca2913` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.95, seed=3 | best=13.72, per_step_cost=1, spent=2000, steps=1861 | f82ad67 |
| `89832611` | dimension_sweep | arm=greedy, n_sites=32, rho=0.95, seed=3 | best=3.11, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `67076c45` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.95, seed=2 | best=5.29, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `0307119f` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.95, seed=2 | best=12.61, per_step_cost=1, spent=2000, steps=1867 | f82ad67 |
| `2bf757d7` | dimension_sweep | arm=greedy, n_sites=32, rho=0.95, seed=2 | best=4.878, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `c018a384` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.95, seed=1 | best=5.026, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `1d8f41ea` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.95, seed=1 | best=13.22, per_step_cost=1, spent=2000, steps=1872 | f82ad67 |
| `295a6ed4` | dimension_sweep | arm=greedy, n_sites=32, rho=0.95, seed=1 | best=1.32, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `754dd4bf` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.95, seed=0 | best=5.518, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `dac4bce9` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.95, seed=0 | best=13.1, per_step_cost=1, spent=2000, steps=1862 | f82ad67 |
| `83bbba41` | dimension_sweep | arm=greedy, n_sites=32, rho=0.95, seed=0 | best=4.825, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `27e04c0e` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.8, seed=4 | best=5.394, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `1a64cb9d` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.8, seed=4 | best=9.289, per_step_cost=1, spent=2000, steps=1641 | f82ad67 |
| `e32de0a1` | dimension_sweep | arm=greedy, n_sites=32, rho=0.8, seed=4 | best=1.529, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `64dc26cf` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.8, seed=3 | best=5.752, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `70ee077e` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.8, seed=3 | best=8.886, per_step_cost=1, spent=2000, steps=1651 | f82ad67 |
| `289cfd2b` | dimension_sweep | arm=greedy, n_sites=32, rho=0.8, seed=3 | best=3.11, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `25ce2717` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.8, seed=2 | best=5.29, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `1af07cd2` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.8, seed=2 | best=7.984, per_step_cost=1, spent=2000, steps=1627 | f82ad67 |
| `88c78cbd` | dimension_sweep | arm=greedy, n_sites=32, rho=0.8, seed=2 | best=4.878, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `bec8ad86` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.8, seed=1 | best=5.026, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `adbdeb29` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.8, seed=1 | best=8.981, per_step_cost=1, spent=2000, steps=1645 | f82ad67 |
| `1bf71e28` | dimension_sweep | arm=greedy, n_sites=32, rho=0.8, seed=1 | best=1.32, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `54f7fc3a` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.8, seed=0 | best=5.518, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `f2ec612d` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.8, seed=0 | best=8.077, per_step_cost=1, spent=2000, steps=1644 | f82ad67 |
| `4bfdc572` | dimension_sweep | arm=greedy, n_sites=32, rho=0.8, seed=0 | best=4.825, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `a3ad60c9` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.5, seed=4 | best=5.394, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `9778564e` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.5, seed=4 | best=6.078, per_step_cost=1, spent=2000, steps=1261 | f82ad67 |
| `ed0ff9d8` | dimension_sweep | arm=greedy, n_sites=32, rho=0.5, seed=4 | best=1.529, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `231da584` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.5, seed=3 | best=5.401, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `61fff55d` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.5, seed=3 | best=6.052, per_step_cost=1, spent=2000, steps=1273 | f82ad67 |
| `6a492d3f` | dimension_sweep | arm=greedy, n_sites=32, rho=0.5, seed=3 | best=3.11, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `4d5a8993` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.5, seed=2 | best=5.051, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `e095a295` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.5, seed=2 | best=5.114, per_step_cost=1, spent=2000, steps=1272 | f82ad67 |
| `1ff5d3df` | dimension_sweep | arm=greedy, n_sites=32, rho=0.5, seed=2 | best=4.878, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `2093c5a8` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.5, seed=1 | best=5.026, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `49da5bd7` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.5, seed=1 | best=4.983, per_step_cost=1, spent=2000, steps=1303 | f82ad67 |
| `eae0de8d` | dimension_sweep | arm=greedy, n_sites=32, rho=0.5, seed=1 | best=1.32, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `a9651f1a` | dimension_sweep | arm=sample-topB, n_sites=32, rho=0.5, seed=0 | best=5.518, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `e06afe68` | dimension_sweep | arm=lookahead, n_sites=32, rho=0.5, seed=0 | best=5.328, per_step_cost=1, spent=2000, steps=1282 | f82ad67 |
| `31f09743` | dimension_sweep | arm=greedy, n_sites=32, rho=0.5, seed=0 | best=4.825, per_step_cost=608, spent=1824, steps=3 | f82ad67 |
| `eae50ec2` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.95, seed=4 | best=5.487, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `1eaf4d55` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.95, seed=4 | best=12.1, per_step_cost=1, spent=2000, steps=1804 | f82ad67 |
| `368a1f77` | dimension_sweep | arm=greedy, n_sites=16, rho=0.95, seed=4 | best=7.019, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `57e93492` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.95, seed=3 | best=5.785, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `0cd012d6` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.95, seed=3 | best=11.76, per_step_cost=1, spent=2000, steps=1822 | f82ad67 |
| `4812de7b` | dimension_sweep | arm=greedy, n_sites=16, rho=0.95, seed=3 | best=6.877, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `7b4eb28a` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.95, seed=2 | best=6.179, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `8f28ec0a` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.95, seed=2 | best=11.63, per_step_cost=1, spent=2000, steps=1820 | f82ad67 |
| `6fcd9530` | dimension_sweep | arm=greedy, n_sites=16, rho=0.95, seed=2 | best=6.311, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `46db5106` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.95, seed=1 | best=5.982, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `5f2a3649` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.95, seed=1 | best=10.75, per_step_cost=1, spent=2000, steps=1826 | f82ad67 |
| `354929a2` | dimension_sweep | arm=greedy, n_sites=16, rho=0.95, seed=1 | best=6.696, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `500b3bfd` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.95, seed=0 | best=5.145, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `20365170` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.95, seed=0 | best=10.97, per_step_cost=1, spent=2000, steps=1818 | f82ad67 |
| `279e9616` | dimension_sweep | arm=greedy, n_sites=16, rho=0.95, seed=0 | best=7.847, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `6615ba12` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.8, seed=4 | best=5.487, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `ca758cfa` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.8, seed=4 | best=9.243, per_step_cost=1, spent=2000, steps=1660 | f82ad67 |
| `8461cd1c` | dimension_sweep | arm=greedy, n_sites=16, rho=0.8, seed=4 | best=7.019, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `175fcffc` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.8, seed=3 | best=5.785, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `19a4c04b` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.8, seed=3 | best=9.061, per_step_cost=1, spent=2000, steps=1660 | f82ad67 |
| `40e04944` | dimension_sweep | arm=greedy, n_sites=16, rho=0.8, seed=3 | best=6.877, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `5b4255d0` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.8, seed=2 | best=6.179, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `582310e0` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.8, seed=2 | best=7.96, per_step_cost=1, spent=2000, steps=1654 | f82ad67 |
| `64aca220` | dimension_sweep | arm=greedy, n_sites=16, rho=0.8, seed=2 | best=6.311, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `03b380c4` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.8, seed=1 | best=5.982, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `730ed7e5` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.8, seed=1 | best=7.952, per_step_cost=1, spent=2000, steps=1654 | f82ad67 |
| `04f7f4c2` | dimension_sweep | arm=greedy, n_sites=16, rho=0.8, seed=1 | best=6.696, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `11fb08b8` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.8, seed=0 | best=5.145, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `b09b6fdf` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.8, seed=0 | best=8.336, per_step_cost=1, spent=2000, steps=1656 | f82ad67 |
| `bed1890b` | dimension_sweep | arm=greedy, n_sites=16, rho=0.8, seed=0 | best=7.847, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `3dea68e3` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.5, seed=4 | best=5.487, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `c178e84f` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.5, seed=4 | best=7.114, per_step_cost=1, spent=2000, steps=1319 | f82ad67 |
| `23a01692` | dimension_sweep | arm=greedy, n_sites=16, rho=0.5, seed=4 | best=7.019, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `f955c0d6` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.5, seed=3 | best=5.785, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `fba3cd5d` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.5, seed=3 | best=7.025, per_step_cost=1, spent=2000, steps=1300 | f82ad67 |
| `1b1be709` | dimension_sweep | arm=greedy, n_sites=16, rho=0.5, seed=3 | best=6.877, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `a3d7288b` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.5, seed=2 | best=6.179, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `65e4056c` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.5, seed=2 | best=6.035, per_step_cost=1, spent=2000, steps=1287 | f82ad67 |
| `feb7e752` | dimension_sweep | arm=greedy, n_sites=16, rho=0.5, seed=2 | best=6.311, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `71cbacc4` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.5, seed=1 | best=5.793, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `e170f751` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.5, seed=1 | best=6.273, per_step_cost=1, spent=2000, steps=1308 | f82ad67 |
| `19805cca` | dimension_sweep | arm=greedy, n_sites=16, rho=0.5, seed=1 | best=6.696, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `5e33ac2b` | dimension_sweep | arm=sample-topB, n_sites=16, rho=0.5, seed=0 | best=5.145, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `274b5277` | dimension_sweep | arm=lookahead, n_sites=16, rho=0.5, seed=0 | best=5.805, per_step_cost=1, spent=2000, steps=1361 | f82ad67 |
| `65842f16` | dimension_sweep | arm=greedy, n_sites=16, rho=0.5, seed=0 | best=7.847, per_step_cost=304, spent=1824, steps=6 | f82ad67 |
| `6dfd6e5f` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.95, seed=4 | best=5.868, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `e6fbd72d` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.95, seed=4 | best=8.408, per_step_cost=1, spent=2000, steps=1727 | f82ad67 |
| `ccdc8767` | dimension_sweep | arm=greedy, n_sites=8, rho=0.95, seed=4 | best=6.963, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `d715509e` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.95, seed=3 | best=6.528, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `8c44f293` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.95, seed=3 | best=9.897, per_step_cost=1, spent=2000, steps=1754 | f82ad67 |
| `b432edf8` | dimension_sweep | arm=greedy, n_sites=8, rho=0.95, seed=3 | best=9.275, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `0436020d` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.95, seed=2 | best=5.315, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `ed2b29b3` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.95, seed=2 | best=8.122, per_step_cost=1, spent=2000, steps=1715 | f82ad67 |
| `8479cedc` | dimension_sweep | arm=greedy, n_sites=8, rho=0.95, seed=2 | best=6.843, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `828934ab` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.95, seed=1 | best=4.529, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `0d2c607d` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.95, seed=1 | best=7.225, per_step_cost=1, spent=2000, steps=1725 | f82ad67 |
| `d86dc23e` | dimension_sweep | arm=greedy, n_sites=8, rho=0.95, seed=1 | best=6.322, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `523bfdbf` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.95, seed=0 | best=5.184, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `28946ed9` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.95, seed=0 | best=8.341, per_step_cost=1, spent=2000, steps=1713 | f82ad67 |
| `60d21a5b` | dimension_sweep | arm=greedy, n_sites=8, rho=0.95, seed=0 | best=7.106, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `6e4a6227` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.8, seed=4 | best=5.868, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `56a6d9ce` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.8, seed=4 | best=8.197, per_step_cost=1, spent=2000, steps=1612 | f82ad67 |
| `944a648b` | dimension_sweep | arm=greedy, n_sites=8, rho=0.8, seed=4 | best=6.963, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `b6793bcf` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.8, seed=3 | best=6.528, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `b7854507` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.8, seed=3 | best=9.79, per_step_cost=1, spent=2000, steps=1617 | f82ad67 |
| `3fb75fbd` | dimension_sweep | arm=greedy, n_sites=8, rho=0.8, seed=3 | best=9.275, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `fab133f6` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.8, seed=2 | best=5.315, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `5594c55d` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.8, seed=2 | best=7.776, per_step_cost=1, spent=2000, steps=1586 | f82ad67 |
| `303772af` | dimension_sweep | arm=greedy, n_sites=8, rho=0.8, seed=2 | best=6.843, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `d643f0ab` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.8, seed=1 | best=4.529, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `8ca1d340` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.8, seed=1 | best=6.7, per_step_cost=1, spent=2000, steps=1597 | f82ad67 |
| `d63b6d93` | dimension_sweep | arm=greedy, n_sites=8, rho=0.8, seed=1 | best=6.322, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `33aac9ba` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.8, seed=0 | best=5.184, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `dc7b1b98` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.8, seed=0 | best=7.542, per_step_cost=1, spent=2000, steps=1592 | f82ad67 |
| `68d4579d` | dimension_sweep | arm=greedy, n_sites=8, rho=0.8, seed=0 | best=7.106, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `125a9b40` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.5, seed=4 | best=5.868, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `2519cb74` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.5, seed=4 | best=6.542, per_step_cost=1, spent=2000, steps=1351 | f82ad67 |
| `63ff087e` | dimension_sweep | arm=greedy, n_sites=8, rho=0.5, seed=4 | best=6.963, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `44f533bc` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.5, seed=3 | best=6.528, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `a09671bd` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.5, seed=3 | best=7.503, per_step_cost=1, spent=2000, steps=1315 | f82ad67 |
| `98adbfbd` | dimension_sweep | arm=greedy, n_sites=8, rho=0.5, seed=3 | best=9.275, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `dc4e0ab5` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.5, seed=2 | best=5.315, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `8496c540` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.5, seed=2 | best=6.406, per_step_cost=1, spent=2000, steps=1344 | f82ad67 |
| `8c66616f` | dimension_sweep | arm=greedy, n_sites=8, rho=0.5, seed=2 | best=6.843, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `6a4e3fa1` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.5, seed=1 | best=4.512, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `e2ce0737` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.5, seed=1 | best=5.282, per_step_cost=1, spent=2000, steps=1355 | f82ad67 |
| `a582ea3e` | dimension_sweep | arm=greedy, n_sites=8, rho=0.5, seed=1 | best=6.322, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `282a1234` | dimension_sweep | arm=sample-topB, n_sites=8, rho=0.5, seed=0 | best=5.184, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `e7fff93b` | dimension_sweep | arm=lookahead, n_sites=8, rho=0.5, seed=0 | best=6.712, per_step_cost=1, spent=2000, steps=1337 | f82ad67 |
| `9e07949b` | dimension_sweep | arm=greedy, n_sites=8, rho=0.5, seed=0 | best=7.106, per_step_cost=152, spent=1976, steps=12 | f82ad67 |
| `ecd0c690` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.95, seed=4 | best=5.142, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `f5a92e53` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.95, seed=4 | best=5.59, per_step_cost=1, spent=2000, steps=1573 | f82ad67 |
| `15f0c59d` | dimension_sweep | arm=greedy, n_sites=4, rho=0.95, seed=4 | best=5.59, per_step_cost=76, spent=1976, steps=21 | f82ad67 |
| `158feaa5` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.95, seed=3 | best=5.506, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `1d58a4af` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.95, seed=3 | best=5.795, per_step_cost=1, spent=2000, steps=1575 | f82ad67 |
| `d8ea3782` | dimension_sweep | arm=greedy, n_sites=4, rho=0.95, seed=3 | best=5.631, per_step_cost=76, spent=1976, steps=21 | f82ad67 |
| `1adf6b75` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.95, seed=2 | best=5.137, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `f6a56f74` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.95, seed=2 | best=5.395, per_step_cost=1, spent=2000, steps=1567 | f82ad67 |
| `2ad3d0c0` | dimension_sweep | arm=greedy, n_sites=4, rho=0.95, seed=2 | best=5.037, per_step_cost=76, spent=1976, steps=22 | f82ad67 |
| `c4b16ef7` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.95, seed=1 | best=5.62, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `94709ad7` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.95, seed=1 | best=5.997, per_step_cost=1, spent=2000, steps=1555 | f82ad67 |
| `1dfbeff9` | dimension_sweep | arm=greedy, n_sites=4, rho=0.95, seed=1 | best=5.997, per_step_cost=76, spent=1976, steps=22 | f82ad67 |
| `ad036012` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.95, seed=0 | best=6.287, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `7a086bfd` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.95, seed=0 | best=6.287, per_step_cost=1, spent=2000, steps=1573 | f82ad67 |
| `32ceff0c` | dimension_sweep | arm=greedy, n_sites=4, rho=0.95, seed=0 | best=5.738, per_step_cost=76, spent=1976, steps=22 | f82ad67 |
| `385bb36b` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.8, seed=4 | best=5.142, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `da8291b0` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.8, seed=4 | best=5.383, per_step_cost=1, spent=2000, steps=1492 | f82ad67 |
| `6f759e68` | dimension_sweep | arm=greedy, n_sites=4, rho=0.8, seed=4 | best=5.59, per_step_cost=76, spent=1976, steps=21 | f82ad67 |
| `4c95301c` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.8, seed=3 | best=5.506, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `92a87324` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.8, seed=3 | best=5.795, per_step_cost=1, spent=2000, steps=1499 | f82ad67 |
| `dfd7412a` | dimension_sweep | arm=greedy, n_sites=4, rho=0.8, seed=3 | best=5.631, per_step_cost=76, spent=1976, steps=21 | f82ad67 |
| `070fc39c` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.8, seed=2 | best=5.137, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `cb47f7b2` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.8, seed=2 | best=5.395, per_step_cost=1, spent=2000, steps=1473 | f82ad67 |
| `5a712496` | dimension_sweep | arm=greedy, n_sites=4, rho=0.8, seed=2 | best=5.037, per_step_cost=76, spent=1976, steps=22 | f82ad67 |
| `545b41a7` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.8, seed=1 | best=5.62, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `a9b5198c` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.8, seed=1 | best=5.997, per_step_cost=1, spent=2000, steps=1492 | f82ad67 |
| `da80d137` | dimension_sweep | arm=greedy, n_sites=4, rho=0.8, seed=1 | best=5.997, per_step_cost=76, spent=1976, steps=22 | f82ad67 |
| `55a8dc88` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.8, seed=0 | best=6.287, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `77aa98f8` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.8, seed=0 | best=5.738, per_step_cost=1, spent=2000, steps=1487 | f82ad67 |
| `3a907b76` | dimension_sweep | arm=greedy, n_sites=4, rho=0.8, seed=0 | best=5.738, per_step_cost=76, spent=1976, steps=22 | f82ad67 |
| `e323ea79` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.5, seed=4 | best=5.142, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `61a3757b` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.5, seed=4 | best=5.283, per_step_cost=1, spent=2000, steps=1270 | f82ad67 |
| `21e1f971` | dimension_sweep | arm=greedy, n_sites=4, rho=0.5, seed=4 | best=5.59, per_step_cost=76, spent=1976, steps=21 | f82ad67 |
| `36faf831` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.5, seed=3 | best=5.506, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `c1f37078` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.5, seed=3 | best=5.504, per_step_cost=1, spent=2000, steps=1307 | f82ad67 |
| `184aff14` | dimension_sweep | arm=greedy, n_sites=4, rho=0.5, seed=3 | best=5.631, per_step_cost=76, spent=1976, steps=21 | f82ad67 |
| `d85f957a` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.5, seed=2 | best=4.91, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `4d4ee9ed` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.5, seed=2 | best=5.395, per_step_cost=1, spent=2000, steps=1277 | f82ad67 |
| `cf78af75` | dimension_sweep | arm=greedy, n_sites=4, rho=0.5, seed=2 | best=5.037, per_step_cost=76, spent=1976, steps=22 | f82ad67 |
| `cd2aa285` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.5, seed=1 | best=5.62, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `c6c5607c` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.5, seed=1 | best=5.62, per_step_cost=1, spent=2000, steps=1285 | f82ad67 |
| `16dd7858` | dimension_sweep | arm=greedy, n_sites=4, rho=0.5, seed=1 | best=5.997, per_step_cost=76, spent=1976, steps=22 | f82ad67 |
| `65630eac` | dimension_sweep | arm=sample-topB, n_sites=4, rho=0.5, seed=0 | best=6.287, per_step_cost=1, spent=2000, steps=0 | f82ad67 |
| `ea60cd89` | dimension_sweep | arm=lookahead, n_sites=4, rho=0.5, seed=0 | best=5.738, per_step_cost=1, spent=2000, steps=1275 | f82ad67 |
| `d2d9fd96` | dimension_sweep | arm=greedy, n_sites=4, rho=0.5, seed=0 | best=5.738, per_step_cost=76, spent=1976, steps=22 | f82ad67 |
| `4d23e0ed` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=1000, seed=4 | best=1.018, oracle_used=1360, steps=400 | f82ad67 |
| `9eeca097` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=1000, seed=4 | best=1.018, oracle_used=1254, steps=6 | f82ad67 |
| `e7d3778b` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=1000, seed=4 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `f8d6b6bf` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=1000, seed=3 | best=1.018, oracle_used=1365, steps=400 | f82ad67 |
| `ee3d73f6` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=1000, seed=3 | best=1.018, oracle_used=1255, steps=6 | f82ad67 |
| `fc2ddecd` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=1000, seed=3 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `43179af4` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=1000, seed=2 | best=1.018, oracle_used=1388, steps=400 | f82ad67 |
| `2b4f4653` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=1000, seed=2 | best=1.018, oracle_used=1246, steps=6 | f82ad67 |
| `3978ac05` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=1000, seed=2 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `eef34732` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=1000, seed=1 | best=1.018, oracle_used=1381, steps=400 | f82ad67 |
| `59c9e308` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=1000, seed=1 | best=1.018, oracle_used=1255, steps=6 | f82ad67 |
| `146d19c3` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=1000, seed=1 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `d2592e30` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=1000, seed=0 | best=1.018, oracle_used=1376, steps=400 | f82ad67 |
| `6930eeb5` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=1000, seed=0 | best=1.018, oracle_used=1254, steps=6 | f82ad67 |
| `c1309f67` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=1000, seed=0 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `f1e4e07e` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=300, seed=4 | best=1.018, oracle_used=697, steps=400 | f82ad67 |
| `9bb054f2` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=300, seed=4 | best=1.018, oracle_used=572, steps=6 | f82ad67 |
| `f8446c10` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=300, seed=4 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `68c3f82e` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=300, seed=3 | best=1.018, oracle_used=691, steps=400 | f82ad67 |
| `d87b72a6` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=300, seed=3 | best=1.018, oracle_used=568, steps=6 | f82ad67 |
| `64008bbb` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=300, seed=3 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `eb447b1f` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=300, seed=2 | best=1.018, oracle_used=693, steps=400 | f82ad67 |
| `c9134265` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=300, seed=2 | best=1.018, oracle_used=568, steps=6 | f82ad67 |
| `af325241` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=300, seed=2 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `6cea0f42` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=300, seed=1 | best=1.018, oracle_used=680, steps=400 | f82ad67 |
| `70b5975d` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=300, seed=1 | best=1.018, oracle_used=563, steps=6 | f82ad67 |
| `cafb7ebf` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=300, seed=1 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `40cef38e` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=300, seed=0 | best=1.018, oracle_used=694, steps=400 | f82ad67 |
| `001724e2` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=300, seed=0 | best=1.018, oracle_used=568, steps=6 | f82ad67 |
| `5df606d3` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=300, seed=0 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `424a3c05` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=100, seed=4 | best=1.018, oracle_used=491, steps=400 | f82ad67 |
| `64813050` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=100, seed=4 | best=1.018, oracle_used=372, steps=6 | f82ad67 |
| `54cba99b` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=100, seed=4 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `40418c03` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=100, seed=3 | best=1.018, oracle_used=496, steps=400 | f82ad67 |
| `b0694e9f` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=100, seed=3 | best=1.018, oracle_used=375, steps=6 | f82ad67 |
| `d4c6b7ad` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=100, seed=3 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `d2713215` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=100, seed=2 | best=1.018, oracle_used=494, steps=400 | f82ad67 |
| `77a7dcc0` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=100, seed=2 | best=1.018, oracle_used=375, steps=6 | f82ad67 |
| `9d9ff14e` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=100, seed=2 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `8aad4d1c` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=100, seed=1 | best=1.018, oracle_used=489, steps=400 | f82ad67 |
| `8de1eec6` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=100, seed=1 | best=1.018, oracle_used=372, steps=6 | f82ad67 |
| `a62edd8c` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=100, seed=1 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `d478904b` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=100, seed=0 | best=1.018, oracle_used=505, steps=400 | f82ad67 |
| `a221fb37` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=100, seed=0 | best=1.018, oracle_used=372, steps=6 | f82ad67 |
| `814970b6` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=100, seed=0 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `43eba9cf` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=0, seed=4 | best=1.018, oracle_used=412, steps=400 | f82ad67 |
| `207675a8` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=0, seed=4 | best=1.018, oracle_used=276, steps=6 | f82ad67 |
| `2a097641` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=0, seed=4 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `216bf360` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=0, seed=3 | best=1.018, oracle_used=412, steps=400 | f82ad67 |
| `249c6708` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=0, seed=3 | best=1.018, oracle_used=276, steps=6 | f82ad67 |
| `23e5385c` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=0, seed=3 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `5aa13a4a` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=0, seed=2 | best=1.018, oracle_used=412, steps=400 | f82ad67 |
| `5da0cde3` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=0, seed=2 | best=1.018, oracle_used=276, steps=6 | f82ad67 |
| `ce7f1f7e` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=0, seed=2 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `cee23a34` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=0, seed=1 | best=1.018, oracle_used=412, steps=400 | f82ad67 |
| `ea568a2c` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=0, seed=1 | best=1.018, oracle_used=276, steps=6 | f82ad67 |
| `9bf7051f` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=0, seed=1 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `203aaade` | path_constrained | arm=lookahead-path, landscape=ParD3, n_fit=0, seed=0 | best=1.018, oracle_used=412, steps=400 | f82ad67 |
| `70b71c49` | path_constrained | arm=greedy-path, landscape=ParD3, n_fit=0, seed=0 | best=1.018, oracle_used=276, steps=6 | f82ad67 |
| `dc2dc990` | path_constrained | arm=unconstrained, landscape=ParD3, n_fit=0, seed=0 | best=1.018, oracle_used=2000, steps=0 | f82ad67 |
| `33b7f921` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=1000, seed=4 | best=0.5373, oracle_used=1596, steps=400 | f82ad67 |
| `c86c3d9a` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=1000, seed=4 | best=0.5373, oracle_used=2000, steps=26 | f82ad67 |
| `905f8c1e` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=1000, seed=4 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `ef0d8bd9` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=1000, seed=3 | best=0.5373, oracle_used=1633, steps=400 | f82ad67 |
| `a5ce4eda` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=1000, seed=3 | best=0.5373, oracle_used=2000, steps=26 | f82ad67 |
| `3488720b` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=1000, seed=3 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `8a20dd99` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=1000, seed=2 | best=0.5373, oracle_used=1703, steps=400 | f82ad67 |
| `65590349` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=1000, seed=2 | best=0.5373, oracle_used=2000, steps=26 | f82ad67 |
| `981d8a26` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=1000, seed=2 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `1a2ea7e9` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=1000, seed=1 | best=0.5373, oracle_used=1704, steps=400 | f82ad67 |
| `17b4999e` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=1000, seed=1 | best=0.5373, oracle_used=2000, steps=26 | f82ad67 |
| `432e4579` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=1000, seed=1 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `0a919d6e` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=1000, seed=0 | best=0.5373, oracle_used=1680, steps=400 | f82ad67 |
| `bd8b72e2` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=1000, seed=0 | best=0.5373, oracle_used=2000, steps=26 | f82ad67 |
| `c5bff0f0` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=1000, seed=0 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `8c7d0d37` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=300, seed=4 | best=0.5373, oracle_used=868, steps=400 | f82ad67 |
| `dc2f53ae` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=300, seed=4 | best=0.5373, oracle_used=1969, steps=43 | f82ad67 |
| `7bfe5801` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=300, seed=4 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `1f2dc07d` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=300, seed=3 | best=0.5373, oracle_used=825, steps=400 | f82ad67 |
| `7e6c3ba4` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=300, seed=3 | best=0.5373, oracle_used=1970, steps=43 | f82ad67 |
| `c6d54054` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=300, seed=3 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `c19ac4cb` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=300, seed=2 | best=0.5373, oracle_used=754, steps=400 | f82ad67 |
| `7f765b11` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=300, seed=2 | best=0.5373, oracle_used=1968, steps=43 | f82ad67 |
| `c9e8784b` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=300, seed=2 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `d04a5089` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=300, seed=1 | best=0.5373, oracle_used=784, steps=400 | f82ad67 |
| `bee12899` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=300, seed=1 | best=0.5373, oracle_used=1973, steps=43 | f82ad67 |
| `83d31db6` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=300, seed=1 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `4aa4ff3c` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=300, seed=0 | best=0.5373, oracle_used=728, steps=400 | f82ad67 |
| `9b77fd4a` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=300, seed=0 | best=0.5373, oracle_used=1971, steps=43 | f82ad67 |
| `32b22413` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=300, seed=0 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `db1c4f7b` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=100, seed=4 | best=0.5373, oracle_used=583, steps=400 | f82ad67 |
| `ed0f6f6b` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=100, seed=4 | best=0.5373, oracle_used=1776, steps=43 | f82ad67 |
| `d6f0846d` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=100, seed=4 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `5e069f33` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=100, seed=3 | best=0.5373, oracle_used=531, steps=400 | f82ad67 |
| `4d7a779a` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=100, seed=3 | best=0.5373, oracle_used=1776, steps=43 | f82ad67 |
| `0572aa5b` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=100, seed=3 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `192994a8` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=100, seed=2 | best=0.5373, oracle_used=661, steps=400 | f82ad67 |
| `8c74e8d1` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=100, seed=2 | best=0.5373, oracle_used=1775, steps=43 | f82ad67 |
| `a94b639e` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=100, seed=2 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `0702ad0d` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=100, seed=1 | best=0.5373, oracle_used=559, steps=400 | f82ad67 |
| `e3b557bd` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=100, seed=1 | best=0.5373, oracle_used=1777, steps=43 | f82ad67 |
| `ed43a7b4` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=100, seed=1 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `5e40d234` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=100, seed=0 | best=0.5373, oracle_used=801, steps=400 | f82ad67 |
| `767bdb06` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=100, seed=0 | best=0.5373, oracle_used=1775, steps=43 | f82ad67 |
| `2ebf6d6c` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=100, seed=0 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `51b45efa` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=0, seed=4 | best=0.5373, oracle_used=709, steps=400 | f82ad67 |
| `e3b3275a` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=0, seed=4 | best=0.5373, oracle_used=1678, steps=43 | f82ad67 |
| `3a38c4f9` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=0, seed=4 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `cd41f631` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=0, seed=3 | best=0.5373, oracle_used=709, steps=400 | f82ad67 |
| `e307551b` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=0, seed=3 | best=0.5373, oracle_used=1678, steps=43 | f82ad67 |
| `9988484a` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=0, seed=3 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `2c7f31ed` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=0, seed=2 | best=0.5373, oracle_used=709, steps=400 | f82ad67 |
| `50de35bb` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=0, seed=2 | best=0.5373, oracle_used=1678, steps=43 | f82ad67 |
| `8e95aaa1` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=0, seed=2 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `c5e779f2` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=0, seed=1 | best=0.5373, oracle_used=709, steps=400 | f82ad67 |
| `4f5c93c2` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=0, seed=1 | best=0.5373, oracle_used=1678, steps=43 | f82ad67 |
| `673524d9` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=0, seed=1 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `874ee1bc` | path_constrained | arm=lookahead-path, landscape=TEV, n_fit=0, seed=0 | best=0.5373, oracle_used=709, steps=400 | f82ad67 |
| `2b9c0ef3` | path_constrained | arm=greedy-path, landscape=TEV, n_fit=0, seed=0 | best=0.5373, oracle_used=1678, steps=43 | f82ad67 |
| `24e92ad6` | path_constrained | arm=unconstrained, landscape=TEV, n_fit=0, seed=0 | best=0.5373, oracle_used=2000, steps=0 | f82ad67 |
| `2ada28c6` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=1000, seed=4 | best=0.8951, oracle_used=1749, steps=400 | f82ad67 |
| `164eb93d` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=1000, seed=4 | best=0.932, oracle_used=2000, steps=21 | f82ad67 |
| `0f855b0b` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=1000, seed=4 | best=1, oracle_used=2000, steps=0 | f82ad67 |
| `4cc040a2` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=1000, seed=3 | best=0.9226, oracle_used=1769, steps=400 | f82ad67 |
| `77d3eea4` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=1000, seed=3 | best=0.932, oracle_used=2000, steps=21 | f82ad67 |
| `9fc2a8d4` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=1000, seed=3 | best=0.8005, oracle_used=2000, steps=0 | f82ad67 |
| `98722285` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=1000, seed=2 | best=0.9226, oracle_used=1880, steps=400 | f82ad67 |
| `07965606` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=1000, seed=2 | best=0.932, oracle_used=2000, steps=21 | f82ad67 |
| `e80ddbee` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=1000, seed=2 | best=0.8326, oracle_used=2000, steps=0 | f82ad67 |
| `1c2f3c6a` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=1000, seed=1 | best=0.9226, oracle_used=1745, steps=400 | f82ad67 |
| `19b147ca` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=1000, seed=1 | best=0.932, oracle_used=2000, steps=21 | f82ad67 |
| `d223abd9` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=1000, seed=1 | best=0.932, oracle_used=2000, steps=0 | f82ad67 |
| `40e39e0f` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=1000, seed=0 | best=0.8951, oracle_used=2000, steps=391 | f82ad67 |
| `1b2e36d7` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=1000, seed=0 | best=0.932, oracle_used=2000, steps=21 | f82ad67 |
| `f8004ae2` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=1000, seed=0 | best=0.8326, oracle_used=2000, steps=0 | f82ad67 |
| `26092c8b` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=300, seed=4 | best=0.9226, oracle_used=1025, steps=400 | f82ad67 |
| `979b1e5b` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=300, seed=4 | best=0.932, oracle_used=1903, steps=33 | f82ad67 |
| `a9ba2157` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=300, seed=4 | best=0.9226, oracle_used=2000, steps=0 | f82ad67 |
| `071f66fd` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=300, seed=3 | best=0.9226, oracle_used=955, steps=400 | f82ad67 |
| `666b0642` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=300, seed=3 | best=0.932, oracle_used=1904, steps=33 | f82ad67 |
| `171c7288` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=300, seed=3 | best=1, oracle_used=2000, steps=0 | f82ad67 |
| `9779b917` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=300, seed=2 | best=0.9226, oracle_used=1075, steps=400 | f82ad67 |
| `e15740b9` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=300, seed=2 | best=0.932, oracle_used=1906, steps=33 | f82ad67 |
| `6b920326` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=300, seed=2 | best=0.9226, oracle_used=2000, steps=0 | f82ad67 |
| `283eacc5` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=300, seed=1 | best=0.9226, oracle_used=946, steps=400 | f82ad67 |
| `6f5b5322` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=300, seed=1 | best=0.932, oracle_used=1903, steps=33 | f82ad67 |
| `c8e00d1c` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=300, seed=1 | best=0.932, oracle_used=2000, steps=0 | f82ad67 |
| `b3af409e` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=300, seed=0 | best=0.9226, oracle_used=1028, steps=400 | f82ad67 |
| `1899345f` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=300, seed=0 | best=0.932, oracle_used=1904, steps=33 | f82ad67 |
| `b386cdde` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=300, seed=0 | best=1, oracle_used=2000, steps=0 | f82ad67 |
| `f65de7c8` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=100, seed=4 | best=0.9226, oracle_used=876, steps=400 | f82ad67 |
| `6d6ba5f2` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=100, seed=4 | best=0.932, oracle_used=1705, steps=33 | f82ad67 |
| `84907a15` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=100, seed=4 | best=0.9226, oracle_used=2000, steps=0 | f82ad67 |
| `711b9d38` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=100, seed=3 | best=0.9226, oracle_used=813, steps=400 | f82ad67 |
| `83004c7f` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=100, seed=3 | best=0.932, oracle_used=1706, steps=33 | f82ad67 |
| `d59e97bf` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=100, seed=3 | best=1, oracle_used=2000, steps=0 | f82ad67 |
| `cfdbf3a8` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=100, seed=2 | best=0.9226, oracle_used=925, steps=400 | f82ad67 |
| `a93e1b65` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=100, seed=2 | best=0.932, oracle_used=1705, steps=33 | f82ad67 |
| `1b7b88a7` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=100, seed=2 | best=0.9226, oracle_used=2000, steps=0 | f82ad67 |
| `44b89598` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=100, seed=1 | best=0.9226, oracle_used=705, steps=400 | f82ad67 |
| `8aaa48a3` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=100, seed=1 | best=0.932, oracle_used=1705, steps=33 | f82ad67 |
| `69a45b6c` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=100, seed=1 | best=0.8326, oracle_used=2000, steps=0 | f82ad67 |
| `48b26fdb` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=100, seed=0 | best=0.9226, oracle_used=898, steps=400 | f82ad67 |
| `c5a5ea4b` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=100, seed=0 | best=0.932, oracle_used=1703, steps=33 | f82ad67 |
| `e95fa4b5` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=100, seed=0 | best=0.8005, oracle_used=2000, steps=0 | f82ad67 |
| `6026be19` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=0, seed=4 | best=0.9226, oracle_used=734, steps=400 | f82ad67 |
| `1c5ccb4a` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=0, seed=4 | best=0.932, oracle_used=1606, steps=33 | f82ad67 |
| `f840ae63` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=0, seed=4 | best=0.8005, oracle_used=2000, steps=0 | f82ad67 |
| `0bdeb3cb` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=0, seed=3 | best=0.9226, oracle_used=734, steps=400 | f82ad67 |
| `a6c869b3` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=0, seed=3 | best=0.932, oracle_used=1606, steps=33 | f82ad67 |
| `6ce01029` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=0, seed=3 | best=0.8005, oracle_used=2000, steps=0 | f82ad67 |
| `5cf41de8` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=0, seed=2 | best=0.9226, oracle_used=734, steps=400 | f82ad67 |
| `3f7c47b5` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=0, seed=2 | best=0.932, oracle_used=1606, steps=33 | f82ad67 |
| `a7fa41a7` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=0, seed=2 | best=0.8005, oracle_used=2000, steps=0 | f82ad67 |
| `d0887b0a` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=0, seed=1 | best=0.9226, oracle_used=734, steps=400 | f82ad67 |
| `54f87798` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=0, seed=1 | best=0.932, oracle_used=1606, steps=33 | f82ad67 |
| `60d03625` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=0, seed=1 | best=0.8005, oracle_used=2000, steps=0 | f82ad67 |
| `999065f7` | path_constrained | arm=lookahead-path, landscape=TrpB4, n_fit=0, seed=0 | best=0.9226, oracle_used=734, steps=400 | f82ad67 |
| `3e6cd36a` | path_constrained | arm=greedy-path, landscape=TrpB4, n_fit=0, seed=0 | best=0.932, oracle_used=1606, steps=33 | f82ad67 |
| `9323da53` | path_constrained | arm=unconstrained, landscape=TrpB4, n_fit=0, seed=0 | best=0.8005, oracle_used=2000, steps=0 | f82ad67 |
| `76a8e628` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=1000, seed=4 | best=6.981, oracle_used=2000, steps=350 | f82ad67 |
| `491a9dc0` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=1000, seed=4 | best=5.772, oracle_used=2000, steps=20 | f82ad67 |
| `6369e5c7` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=1000, seed=4 | best=8.762, oracle_used=2000, steps=0 | f82ad67 |
| `04c0ed9a` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=1000, seed=3 | best=7.282, oracle_used=2000, steps=387 | f82ad67 |
| `1dca37c7` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=1000, seed=3 | best=5.772, oracle_used=2000, steps=20 | f82ad67 |
| `17f5da68` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=1000, seed=3 | best=7.557, oracle_used=2000, steps=0 | f82ad67 |
| `89ee1744` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=1000, seed=2 | best=7.282, oracle_used=2000, steps=357 | f82ad67 |
| `79a964d2` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=1000, seed=2 | best=5.891, oracle_used=2000, steps=20 | f82ad67 |
| `7ad43f97` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=1000, seed=2 | best=8.045, oracle_used=2000, steps=0 | f82ad67 |
| `cf827f48` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=1000, seed=1 | best=7.282, oracle_used=2000, steps=311 | f82ad67 |
| `6ba9ccca` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=1000, seed=1 | best=5.772, oracle_used=2000, steps=20 | f82ad67 |
| `f2b08d28` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=1000, seed=1 | best=8.762, oracle_used=2000, steps=0 | f82ad67 |
| `b446cf21` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=1000, seed=0 | best=7.282, oracle_used=1863, steps=400 | f82ad67 |
| `3e7d6109` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=1000, seed=0 | best=5.772, oracle_used=2000, steps=20 | f82ad67 |
| `082f637b` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=1000, seed=0 | best=7.557, oracle_used=2000, steps=0 | f82ad67 |
| `704c4db5` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=300, seed=4 | best=7.282, oracle_used=1330, steps=400 | f82ad67 |
| `16b5fc68` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=300, seed=4 | best=8.762, oracle_used=2000, steps=37 | f82ad67 |
| `c338146f` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=300, seed=4 | best=7.557, oracle_used=2000, steps=0 | f82ad67 |
| `cbee0064` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=300, seed=3 | best=8.762, oracle_used=1343, steps=400 | f82ad67 |
| `c1ab20ad` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=300, seed=3 | best=8.762, oracle_used=2000, steps=37 | f82ad67 |
| `c289c266` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=300, seed=3 | best=7.555, oracle_used=2000, steps=0 | f82ad67 |
| `e0f92071` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=300, seed=2 | best=7.282, oracle_used=1278, steps=400 | f82ad67 |
| `0e27dd17` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=300, seed=2 | best=8.762, oracle_used=2000, steps=37 | f82ad67 |
| `93d172c7` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=300, seed=2 | best=8.762, oracle_used=2000, steps=0 | f82ad67 |
| `19da23a1` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=300, seed=1 | best=7.313, oracle_used=1257, steps=400 | f82ad67 |
| `097fcbaf` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=300, seed=1 | best=8.762, oracle_used=2000, steps=37 | f82ad67 |
| `b5ceb176` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=300, seed=1 | best=6.124, oracle_used=2000, steps=0 | f82ad67 |
| `4958beb3` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=300, seed=0 | best=7.282, oracle_used=1236, steps=400 | f82ad67 |
| `b215c14f` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=300, seed=0 | best=8.762, oracle_used=2000, steps=37 | f82ad67 |
| `2fe68fbb` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=300, seed=0 | best=8.762, oracle_used=2000, steps=0 | f82ad67 |
| `9e259eb8` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=100, seed=4 | best=8.762, oracle_used=970, steps=400 | f82ad67 |
| `38a5dd66` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=100, seed=4 | best=8.762, oracle_used=2000, steps=40 | f82ad67 |
| `2892d369` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=100, seed=4 | best=6.442, oracle_used=2000, steps=0 | f82ad67 |
| `bb828565` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=100, seed=3 | best=7.282, oracle_used=1129, steps=400 | f82ad67 |
| `ea269c2e` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=100, seed=3 | best=8.762, oracle_used=2000, steps=40 | f82ad67 |
| `2e3690f6` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=100, seed=3 | best=7.282, oracle_used=2000, steps=0 | f82ad67 |
| `0a23ce45` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=100, seed=2 | best=7.282, oracle_used=1048, steps=400 | f82ad67 |
| `5f208bb3` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=100, seed=2 | best=8.762, oracle_used=2000, steps=40 | f82ad67 |
| `2dc9cf47` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=100, seed=2 | best=7.555, oracle_used=2000, steps=0 | f82ad67 |
| `b18a59df` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=100, seed=1 | best=8.045, oracle_used=892, steps=400 | f82ad67 |
| `93200d7f` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=100, seed=1 | best=8.762, oracle_used=2000, steps=40 | f82ad67 |
| `b35b67c9` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=100, seed=1 | best=6.201, oracle_used=2000, steps=0 | f82ad67 |
| `0ad2c2c1` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=100, seed=0 | best=8.762, oracle_used=836, steps=400 | f82ad67 |
| `e5295ac3` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=100, seed=0 | best=8.762, oracle_used=2000, steps=40 | f82ad67 |
| `8f646154` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=100, seed=0 | best=6.878, oracle_used=2000, steps=0 | f82ad67 |
| `a1ad5a20` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=0, seed=4 | best=8.045, oracle_used=902, steps=400 | f82ad67 |
| `52085357` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=0, seed=4 | best=8.762, oracle_used=2000, steps=43 | f82ad67 |
| `cf4064cc` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=0, seed=4 | best=7.229, oracle_used=2000, steps=0 | f82ad67 |
| `8cf90e9a` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=0, seed=3 | best=8.045, oracle_used=902, steps=400 | f82ad67 |
| `f1da8803` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=0, seed=3 | best=8.762, oracle_used=2000, steps=43 | f82ad67 |
| `05c8e031` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=0, seed=3 | best=7.229, oracle_used=2000, steps=0 | f82ad67 |
| `129d9bbf` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=0, seed=2 | best=8.045, oracle_used=902, steps=400 | f82ad67 |
| `b0422467` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=0, seed=2 | best=8.762, oracle_used=2000, steps=43 | f82ad67 |
| `69d23900` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=0, seed=2 | best=7.229, oracle_used=2000, steps=0 | f82ad67 |
| `9a2477ca` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=0, seed=1 | best=8.045, oracle_used=902, steps=400 | f82ad67 |
| `23ea8861` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=0, seed=1 | best=8.762, oracle_used=2000, steps=43 | f82ad67 |
| `9fb0accc` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=0, seed=1 | best=7.229, oracle_used=2000, steps=0 | f82ad67 |
| `afade580` | path_constrained | arm=lookahead-path, landscape=GB1, n_fit=0, seed=0 | best=8.045, oracle_used=902, steps=400 | f82ad67 |
| `e1e6ed30` | path_constrained | arm=greedy-path, landscape=GB1, n_fit=0, seed=0 | best=8.762, oracle_used=2000, steps=43 | f82ad67 |
| `55b12b4e` | path_constrained | arm=unconstrained, landscape=GB1, n_fit=0, seed=0 | best=7.229, oracle_used=2000, steps=0 | f82ad67 |

### 9.5 — What does work: choosing and generating what to measure · `complete`
- Verdict: **go** (2026-12-02T02:11:35+00:00) CHOOSING WHAT TO MEASURE IS THE LEVER, and it is the first result in this sequence that SUPPORTS the proposal's architecture rather than narrowing it. 160 campaigns on HIS3, 10 seeds, measured as how many of 496,137 variants beat the best one found: random 165/90/33/30 at budgets 2k/4k/8k/16k against adaptive 122/8/6/6. Three answers the earlier three-seed run could not give. Adaptive needs a MINIMUM BUDGET -- at 2,000 it wins on 5-7 of 10 seeds, near a coin flip, and from 4,000 on it wins 7-8 of 10. Pure exploitation is as good as information-seeking at every budget but the largest, which is against the usual active-learning intuition and retires an earlier 'UCB found the optimum' reading as variance. And random barely improves with budget (33 -> 30 from 8,000 to 16,000) while adaptive sits at 6. WHY THIS DOES NOT CONTRADICT 9.4: ranking a landscape's top requires covering the interaction space and nothing covers 7.5e11 combinations from 8,000 draws, but FINDING a top variant does not -- each round need only be right about where to look next, and the next measurement corrects the error. So the train-propose-test-retrain loop is the mechanism that makes an uncoverable landscape searchable. CANDIDATE GENERATION, held against the same selection rule, is worth NOTHING on HIS3 (random 7.5, local 7.5, mixed 9.0) and 1.7x-2.2x on Potts where the action space is unrestricted. The null is the benchmark, not the method: HIS3 restricts candidates to 496,137 already-measured variants, so a uniform draw across 14 rounds already surfaces ~84 of the true top 100. That is the FOURTH way restricting evaluation to measured variants flatters the naive baseline -- it made brute-force greedy cheap, gave planning nothing to do, made random selection competitive, and now makes random generation competitive. It also gives the world model a job nothing else here did: not scoring candidates, which a reward head does, but proposing them. Detail: results/his3_active_full.md, his3_proposal.md, potts_proposal.md.

| Run | Experiment | Variant | Metrics | Code |
|---|---|---|---|---|
| `fad523f9` | candidate_source_full | n_sites=32, seed=1, source=mixed | best_found=13.66 | f82ad67 |
| `7ced18a6` | candidate_source_full | n_sites=32, seed=1, source=local | best_found=14.41 | f82ad67 |
| `253e499e` | candidate_source_full | n_sites=32, seed=1, source=random | best_found=5.887 | f82ad67 |
| `f2929cf6` | candidate_source_full | n_sites=32, seed=0, source=mixed | best_found=13.97 | f82ad67 |
| `eee78f57` | candidate_source_full | n_sites=32, seed=0, source=local | best_found=13.41 | f82ad67 |
| `3111d2d9` | candidate_source_full | n_sites=32, seed=0, source=random | best_found=6.387 | f82ad67 |
| `5095fb5c` | candidate_source_full | n_sites=16, seed=1, source=mixed | best_found=11.66 | f82ad67 |
| `8e2bfd27` | candidate_source_full | n_sites=16, seed=1, source=local | best_found=11.13 | f82ad67 |
| `488513ac` | candidate_source_full | n_sites=16, seed=1, source=random | best_found=6.037 | f82ad67 |
| `e4bdeab4` | candidate_source_full | n_sites=16, seed=0, source=mixed | best_found=11.45 | f82ad67 |
| `38f68093` | candidate_source_full | n_sites=16, seed=0, source=local | best_found=11.38 | f82ad67 |
| `22437afe` | candidate_source_full | n_sites=16, seed=0, source=random | best_found=6.128 | f82ad67 |
| `bdb552d7` | candidate_source_real | seed=7, source=mixed | best_found=1.799, local_fallbacks=0, n_better=3 | f82ad67 |
| `22a7bf40` | candidate_source_real | seed=6, source=mixed | best_found=1.686, local_fallbacks=0, n_better=9 | f82ad67 |
| `d76d26c0` | candidate_source_real | seed=7, source=local | best_found=1.839, local_fallbacks=10, n_better=1 | f82ad67 |
| `9e4b7578` | candidate_source_real | seed=6, source=local | best_found=1.686, local_fallbacks=7, n_better=9 | f82ad67 |
| `7435aaea` | candidate_source_real | seed=7, source=random | best_found=1.501, local_fallbacks=0, n_better=51 | f82ad67 |
| `728133de` | candidate_source_real | seed=6, source=random | best_found=1.686, local_fallbacks=0, n_better=9 | f82ad67 |
| `3796160a` | active_learning | budget=16000, seed=9, strategy=ucb-2 | best_found=1.559, frac_of_max=0.67, n_better=27 | f82ad67 |
| `873033da` | active_learning | budget=16000, seed=8, strategy=ucb-2 | best_found=2.327, frac_of_max=1, n_better=0 | f82ad67 |
| `69d06a89` | active_learning | budget=16000, seed=9, strategy=ucb-1 | best_found=1.799, frac_of_max=0.7728, n_better=3 | f82ad67 |
| `ebcf6abb` | active_learning | budget=16000, seed=8, strategy=ucb-1 | best_found=1.641, frac_of_max=0.705, n_better=13 | f82ad67 |
| `fc87d235` | active_learning | budget=16000, seed=9, strategy=exploit | best_found=1.839, frac_of_max=0.7901, n_better=1 | f82ad67 |
| `608d483e` | active_learning | budget=16000, seed=8, strategy=exploit | best_found=2.327, frac_of_max=1, n_better=0 | f82ad67 |
| `91e10cee` | active_learning | budget=16000, seed=9, strategy=random | best_found=1.559, frac_of_max=0.67, n_better=27 | f82ad67 |
| `bef3d782` | active_learning | budget=16000, seed=8, strategy=random | best_found=1.637, frac_of_max=0.7032, n_better=15 | f82ad67 |
| `2a233e0b` | active_learning | budget=8000, seed=9, strategy=ucb-2 | best_found=1.559, frac_of_max=0.67, n_better=27 | f82ad67 |
| `01410065` | active_learning | budget=8000, seed=8, strategy=ucb-2 | best_found=2.327, frac_of_max=1, n_better=0 | f82ad67 |
| `8db956d8` | active_learning | budget=8000, seed=9, strategy=ucb-1 | best_found=1.799, frac_of_max=0.7728, n_better=3 | f82ad67 |
| `defd85c5` | active_learning | budget=8000, seed=8, strategy=ucb-1 | best_found=1.536, frac_of_max=0.6601, n_better=36 | f82ad67 |
| `2b5734b2` | active_learning | budget=8000, seed=9, strategy=exploit | best_found=1.839, frac_of_max=0.7901, n_better=1 | f82ad67 |
| `238e3851` | active_learning | budget=8000, seed=8, strategy=exploit | best_found=2.327, frac_of_max=1, n_better=0 | f82ad67 |
| `8bb8e783` | active_learning | budget=8000, seed=9, strategy=random | best_found=1.559, frac_of_max=0.67, n_better=27 | f82ad67 |
| `42b2e9ed` | active_learning | budget=8000, seed=8, strategy=random | best_found=1.758, frac_of_max=0.7552, n_better=5 | f82ad67 |
| `acdc7171` | active_learning | budget=4000, seed=9, strategy=ucb-2 | best_found=1.559, frac_of_max=0.67, n_better=27 | f82ad67 |
| `276af46b` | active_learning | budget=4000, seed=8, strategy=ucb-2 | best_found=1.481, frac_of_max=0.6363, n_better=64 | f82ad67 |
| `38ae62a1` | active_learning | budget=4000, seed=9, strategy=ucb-1 | best_found=1.799, frac_of_max=0.7728, n_better=3 | f82ad67 |
| `d2b7189a` | active_learning | budget=4000, seed=8, strategy=ucb-1 | best_found=1.536, frac_of_max=0.6601, n_better=36 | f82ad67 |
| `7f200006` | active_learning | budget=4000, seed=9, strategy=exploit | best_found=1.799, frac_of_max=0.7728, n_better=3 | f82ad67 |
| `7cbac455` | active_learning | budget=4000, seed=8, strategy=exploit | best_found=2.327, frac_of_max=1, n_better=0 | f82ad67 |
| `44b93dbd` | active_learning | budget=4000, seed=9, strategy=random | best_found=1.647, frac_of_max=0.7077, n_better=12 | f82ad67 |
| `266144b7` | active_learning | budget=4000, seed=8, strategy=random | best_found=1.364, frac_of_max=0.5861, n_better=254 | f82ad67 |
| `7a101bcf` | active_learning | budget=2000, seed=9, strategy=ucb-2 | best_found=1.559, frac_of_max=0.67, n_better=27 | f82ad67 |
| `eb872c1a` | active_learning | budget=2000, seed=8, strategy=ucb-2 | best_found=1.297, frac_of_max=0.5571, n_better=591 | f82ad67 |
| `219f1147` | active_learning | budget=2000, seed=9, strategy=ucb-1 | best_found=1.799, frac_of_max=0.7728, n_better=3 | f82ad67 |
| `df6e92fe` | active_learning | budget=2000, seed=8, strategy=ucb-1 | best_found=1.453, frac_of_max=0.6245, n_better=87 | f82ad67 |
| `94dfa639` | active_learning | budget=2000, seed=9, strategy=exploit | best_found=1.799, frac_of_max=0.7728, n_better=3 | f82ad67 |
| `64682cd3` | active_learning | budget=2000, seed=8, strategy=exploit | best_found=1.365, frac_of_max=0.5866, n_better=247 | f82ad67 |
| `c7eb5c11` | active_learning | budget=2000, seed=9, strategy=random | best_found=1.559, frac_of_max=0.67, n_better=27 | f82ad67 |
| `318c4ef7` | active_learning | budget=2000, seed=8, strategy=random | best_found=1.387, frac_of_max=0.5958, n_better=196 | f82ad67 |
| `d1fd5453` | active_learning | budget=16000, seed=7, strategy=ucb-2 | best_found=1.799, frac_of_max=0.7728, n_better=3 | f82ad67 |
| `05e682b4` | active_learning | budget=16000, seed=6, strategy=ucb-2 | best_found=1.758, frac_of_max=0.7552, n_better=5 | f82ad67 |
| `f9147f52` | active_learning | budget=16000, seed=7, strategy=ucb-1 | best_found=1.839, frac_of_max=0.7901, n_better=1 | f82ad67 |
| `ac0a7686` | active_learning | budget=16000, seed=6, strategy=ucb-1 | best_found=1.686, frac_of_max=0.7243, n_better=8 | f82ad67 |
| `bf688b52` | active_learning | budget=16000, seed=7, strategy=exploit | best_found=1.686, frac_of_max=0.7243, n_better=8 | f82ad67 |
| `5ae524da` | active_learning | budget=16000, seed=6, strategy=exploit | best_found=1.686, frac_of_max=0.7242, n_better=9 | f82ad67 |
| `3927db43` | active_learning | budget=16000, seed=7, strategy=random | best_found=1.507, frac_of_max=0.6476, n_better=48 | f82ad67 |
| `45e0f304` | active_learning | budget=16000, seed=6, strategy=random | best_found=1.839, frac_of_max=0.7901, n_better=1 | f82ad67 |
| `65a0bd5f` | active_learning | budget=8000, seed=7, strategy=ucb-2 | best_found=1.799, frac_of_max=0.7728, n_better=3 | f82ad67 |
| `ec7469e1` | active_learning | budget=8000, seed=6, strategy=ucb-2 | best_found=1.758, frac_of_max=0.7552, n_better=5 | f82ad67 |
| `de3e1c3c` | active_learning | budget=8000, seed=7, strategy=ucb-1 | best_found=1.516, frac_of_max=0.6512, n_better=44 | f82ad67 |
| `c4e1c7db` | active_learning | budget=8000, seed=6, strategy=ucb-1 | best_found=1.686, frac_of_max=0.7243, n_better=8 | f82ad67 |
| `ee2dcb54` | active_learning | budget=8000, seed=7, strategy=exploit | best_found=1.686, frac_of_max=0.7242, n_better=9 | f82ad67 |
| `f94df6b8` | active_learning | budget=8000, seed=6, strategy=exploit | best_found=1.686, frac_of_max=0.7242, n_better=9 | f82ad67 |
| `d78a37ac` | active_learning | budget=8000, seed=7, strategy=random | best_found=1.387, frac_of_max=0.5959, n_better=195 | f82ad67 |
| `b5c126b5` | active_learning | budget=8000, seed=6, strategy=random | best_found=1.686, frac_of_max=0.7242, n_better=9 | f82ad67 |
| `f1a21e23` | active_learning | budget=4000, seed=7, strategy=ucb-2 | best_found=1.661, frac_of_max=0.7137, n_better=11 | f82ad67 |
| `aab413f9` | active_learning | budget=4000, seed=6, strategy=ucb-2 | best_found=1.758, frac_of_max=0.7552, n_better=5 | f82ad67 |
| `046ec256` | active_learning | budget=4000, seed=7, strategy=ucb-1 | best_found=1.516, frac_of_max=0.6512, n_better=44 | f82ad67 |
| `880d0faf` | active_learning | budget=4000, seed=6, strategy=ucb-1 | best_found=1.686, frac_of_max=0.7242, n_better=9 | f82ad67 |
| `e0c4cf83` | active_learning | budget=4000, seed=7, strategy=exploit | best_found=1.475, frac_of_max=0.6336, n_better=67 | f82ad67 |
| `b9e19969` | active_learning | budget=4000, seed=6, strategy=exploit | best_found=1.686, frac_of_max=0.7242, n_better=9 | f82ad67 |
| `7c4f3c2d` | active_learning | budget=4000, seed=7, strategy=random | best_found=1.399, frac_of_max=0.601, n_better=164 | f82ad67 |
| `31d01a69` | active_learning | budget=4000, seed=6, strategy=random | best_found=1.686, frac_of_max=0.7242, n_better=9 | f82ad67 |
| `92c98ecc` | active_learning | budget=2000, seed=7, strategy=ucb-2 | best_found=1.393, frac_of_max=0.5983, n_better=182 | f82ad67 |
| `f00b994e` | active_learning | budget=2000, seed=6, strategy=ucb-2 | best_found=1.686, frac_of_max=0.7242, n_better=9 | f82ad67 |
| `c84dbd85` | active_learning | budget=2000, seed=7, strategy=ucb-1 | best_found=1.516, frac_of_max=0.6512, n_better=44 | f82ad67 |
| `5cc23f07` | active_learning | budget=2000, seed=6, strategy=ucb-1 | best_found=1.686, frac_of_max=0.7242, n_better=9 | f82ad67 |
| `3292ddf9` | active_learning | budget=2000, seed=7, strategy=exploit | best_found=1.396, frac_of_max=0.5998, n_better=171 | f82ad67 |
| `dea5e20a` | active_learning | budget=2000, seed=6, strategy=exploit | best_found=1.686, frac_of_max=0.7242, n_better=9 | f82ad67 |
| `15b07768` | active_learning | budget=2000, seed=7, strategy=random | best_found=1.336, frac_of_max=0.5741, n_better=352 | f82ad67 |
| `e780be7d` | active_learning | budget=2000, seed=6, strategy=random | best_found=1.686, frac_of_max=0.7242, n_better=9 | f82ad67 |
| `05dc5f60` | active_learning | budget=16000, seed=5, strategy=ucb-2 | best_found=1.734, frac_of_max=0.7451, n_better=6 | f82ad67 |
| `8bdc9027` | active_learning | budget=16000, seed=4, strategy=ucb-2 | best_found=1.704, frac_of_max=0.732, n_better=7 | f82ad67 |
| `3f73c26c` | active_learning | budget=16000, seed=5, strategy=ucb-1 | best_found=1.734, frac_of_max=0.7451, n_better=6 | f82ad67 |
| `90f56c90` | active_learning | budget=16000, seed=4, strategy=ucb-1 | best_found=2.327, frac_of_max=1, n_better=0 | f82ad67 |
| `b16893e1` | active_learning | budget=16000, seed=5, strategy=exploit | best_found=1.758, frac_of_max=0.7552, n_better=5 | f82ad67 |
| `c371e1dc` | active_learning | budget=16000, seed=4, strategy=exploit | best_found=1.758, frac_of_max=0.7552, n_better=5 | f82ad67 |
| `91aa3b59` | active_learning | budget=16000, seed=5, strategy=random | best_found=1.499, frac_of_max=0.6439, n_better=53 | f82ad67 |
| `869035c7` | active_learning | budget=16000, seed=4, strategy=random | best_found=1.507, frac_of_max=0.6476, n_better=48 | f82ad67 |
| `e4eec228` | active_learning | budget=8000, seed=5, strategy=ucb-2 | best_found=1.704, frac_of_max=0.732, n_better=7 | f82ad67 |
| `3267e35b` | active_learning | budget=8000, seed=4, strategy=ucb-2 | best_found=1.704, frac_of_max=0.732, n_better=7 | f82ad67 |
| `4b5f3fbe` | active_learning | budget=8000, seed=5, strategy=ucb-1 | best_found=1.516, frac_of_max=0.6512, n_better=44 | f82ad67 |
| `64b8ed1f` | active_learning | budget=8000, seed=4, strategy=ucb-1 | best_found=2.327, frac_of_max=1, n_better=0 | f82ad67 |
| `24f1cf2d` | active_learning | budget=8000, seed=5, strategy=exploit | best_found=1.758, frac_of_max=0.7552, n_better=5 | f82ad67 |
| `309f658a` | active_learning | budget=8000, seed=4, strategy=exploit | best_found=1.758, frac_of_max=0.7552, n_better=5 | f82ad67 |
| `129475bb` | active_learning | budget=8000, seed=5, strategy=random | best_found=1.839, frac_of_max=0.7901, n_better=1 | f82ad67 |
| `99c20886` | active_learning | budget=8000, seed=4, strategy=random | best_found=1.638, frac_of_max=0.7036, n_better=14 | f82ad67 |
| `5b28c0b9` | active_learning | budget=4000, seed=5, strategy=ucb-2 | best_found=1.516, frac_of_max=0.6512, n_better=44 | f82ad67 |
| `729cf17d` | active_learning | budget=4000, seed=4, strategy=ucb-2 | best_found=1.536, frac_of_max=0.6601, n_better=36 | f82ad67 |
| `a76b3878` | active_learning | budget=4000, seed=5, strategy=ucb-1 | best_found=1.396, frac_of_max=0.6, n_better=169 | f82ad67 |
| `ce3da589` | active_learning | budget=4000, seed=4, strategy=ucb-1 | best_found=1.388, frac_of_max=0.5965, n_better=191 | f82ad67 |
| `4433d7b8` | active_learning | budget=4000, seed=5, strategy=exploit | best_found=1.758, frac_of_max=0.7552, n_better=5 | f82ad67 |
| `ae648990` | active_learning | budget=4000, seed=4, strategy=exploit | best_found=1.49, frac_of_max=0.64, n_better=61 | f82ad67 |
| `10ef6abf` | active_learning | budget=4000, seed=5, strategy=random | best_found=1.839, frac_of_max=0.7901, n_better=1 | f82ad67 |
| `b6277c86` | active_learning | budget=4000, seed=4, strategy=random | best_found=1.445, frac_of_max=0.621, n_better=100 | f82ad67 |
| `19c76b2b` | active_learning | budget=2000, seed=5, strategy=ucb-2 | best_found=1.281, frac_of_max=0.5505, n_better=732 | f82ad67 |
| `b781877e` | active_learning | budget=2000, seed=4, strategy=ucb-2 | best_found=1.403, frac_of_max=0.603, n_better=153 | f82ad67 |
| `52cbe3ce` | active_learning | budget=2000, seed=5, strategy=ucb-1 | best_found=1.282, frac_of_max=0.551, n_better=722 | f82ad67 |
| `5cae450a` | active_learning | budget=2000, seed=4, strategy=ucb-1 | best_found=1.388, frac_of_max=0.5965, n_better=191 | f82ad67 |
| `913bc509` | active_learning | budget=2000, seed=5, strategy=exploit | best_found=1.436, frac_of_max=0.617, n_better=110 | f82ad67 |
| `4b969dbf` | active_learning | budget=2000, seed=4, strategy=exploit | best_found=1.335, frac_of_max=0.5734, n_better=362 | f82ad67 |
| `a209e09c` | active_learning | budget=2000, seed=5, strategy=random | best_found=1.265, frac_of_max=0.5436, n_better=915 | f82ad67 |
| `2fdcb878` | active_learning | budget=2000, seed=4, strategy=random | best_found=1.287, frac_of_max=0.5531, n_better=676 | f82ad67 |
| `60208959` | active_learning | budget=16000, seed=3, strategy=ucb-2 | best_found=1.647, frac_of_max=0.7077, n_better=12 | f82ad67 |
| `38016a96` | active_learning | budget=16000, seed=2, strategy=ucb-2 | best_found=2.327, frac_of_max=1, n_better=0 | f82ad67 |
| `5030972f` | active_learning | budget=16000, seed=3, strategy=ucb-1 | best_found=1.641, frac_of_max=0.705, n_better=13 | f82ad67 |
| `62782c64` | active_learning | budget=16000, seed=2, strategy=ucb-1 | best_found=1.799, frac_of_max=0.773, n_better=2 | f82ad67 |
| `d2cc90b0` | active_learning | budget=16000, seed=3, strategy=exploit | best_found=1.647, frac_of_max=0.7077, n_better=12 | f82ad67 |
| `742fd094` | active_learning | budget=16000, seed=2, strategy=exploit | best_found=1.734, frac_of_max=0.7451, n_better=6 | f82ad67 |
| `18209155` | active_learning | budget=16000, seed=3, strategy=random | best_found=1.675, frac_of_max=0.7197, n_better=10 | f82ad67 |
| `1ec35d31` | active_learning | budget=16000, seed=2, strategy=random | best_found=1.505, frac_of_max=0.6465, n_better=49 | f82ad67 |
| `9c5d2ed4` | active_learning | budget=8000, seed=3, strategy=ucb-2 | best_found=1.559, frac_of_max=0.67, n_better=27 | f82ad67 |
| `149c1dbf` | active_learning | budget=8000, seed=2, strategy=ucb-2 | best_found=1.537, frac_of_max=0.6604, n_better=34 | f82ad67 |
| `ebd52879` | active_learning | budget=8000, seed=3, strategy=ucb-1 | best_found=1.621, frac_of_max=0.6965, n_better=18 | f82ad67 |
| `271ab789` | active_learning | budget=8000, seed=2, strategy=ucb-1 | best_found=1.799, frac_of_max=0.773, n_better=2 | f82ad67 |
| `442f8ca3` | active_learning | budget=8000, seed=3, strategy=exploit | best_found=1.447, frac_of_max=0.6217, n_better=99 | f82ad67 |
| `8f97b160` | active_learning | budget=8000, seed=2, strategy=exploit | best_found=1.734, frac_of_max=0.7451, n_better=6 | f82ad67 |
| `1145f745` | active_learning | budget=8000, seed=3, strategy=random | best_found=1.42, frac_of_max=0.6103, n_better=124 | f82ad67 |
| `6147d4ef` | active_learning | budget=8000, seed=2, strategy=random | best_found=1.514, frac_of_max=0.6505, n_better=46 | f82ad67 |
| `6895218d` | active_learning | budget=4000, seed=3, strategy=ucb-2 | best_found=1.492, frac_of_max=0.6409, n_better=59 | f82ad67 |
| `f9ac4835` | active_learning | budget=4000, seed=2, strategy=ucb-2 | best_found=1.505, frac_of_max=0.6465, n_better=49 | f82ad67 |
| `f7cdcdc6` | active_learning | budget=4000, seed=3, strategy=ucb-1 | best_found=1.621, frac_of_max=0.6965, n_better=18 | f82ad67 |
| `2e80f320` | active_learning | budget=4000, seed=2, strategy=ucb-1 | best_found=1.799, frac_of_max=0.773, n_better=2 | f82ad67 |
| `ea6e3bc7` | active_learning | budget=4000, seed=3, strategy=exploit | best_found=1.447, frac_of_max=0.6217, n_better=99 | f82ad67 |
| `7992143a` | active_learning | budget=4000, seed=2, strategy=exploit | best_found=1.734, frac_of_max=0.7451, n_better=6 | f82ad67 |
| `0c3a4670` | active_learning | budget=4000, seed=3, strategy=random | best_found=1.501, frac_of_max=0.645, n_better=50 | f82ad67 |
| `3332355a` | active_learning | budget=4000, seed=2, strategy=random | best_found=1.43, frac_of_max=0.6144, n_better=114 | f82ad67 |
| `36bc0778` | active_learning | budget=2000, seed=3, strategy=ucb-2 | best_found=1.492, frac_of_max=0.6409, n_better=59 | f82ad67 |
| `67ec5ffd` | active_learning | budget=2000, seed=2, strategy=ucb-2 | best_found=1.505, frac_of_max=0.6465, n_better=49 | f82ad67 |
| `8ff1e668` | active_learning | budget=2000, seed=3, strategy=ucb-1 | best_found=1.621, frac_of_max=0.6965, n_better=18 | f82ad67 |
| `689e6737` | active_learning | budget=2000, seed=2, strategy=ucb-1 | best_found=1.411, frac_of_max=0.6064, n_better=139 | f82ad67 |
| `0999a351` | active_learning | budget=2000, seed=3, strategy=exploit | best_found=1.415, frac_of_max=0.608, n_better=134 | f82ad67 |
| `cf466eb0` | active_learning | budget=2000, seed=2, strategy=exploit | best_found=1.411, frac_of_max=0.6064, n_better=139 | f82ad67 |
| `6fac234b` | active_learning | budget=2000, seed=3, strategy=random | best_found=1.415, frac_of_max=0.608, n_better=134 | f82ad67 |
| `895b8a5e` | active_learning | budget=2000, seed=2, strategy=random | best_found=1.799, frac_of_max=0.7728, n_better=3 | f82ad67 |
| `ad94888b` | active_learning | budget=16000, seed=1, strategy=ucb-2 | best_found=1.686, frac_of_max=0.7243, n_better=8 | f82ad67 |
| `92fa5923` | active_learning | budget=16000, seed=0, strategy=ucb-2 | best_found=1.704, frac_of_max=0.732, n_better=7 | f82ad67 |
| `32c251f4` | active_learning | budget=16000, seed=1, strategy=ucb-1 | best_found=1.486, frac_of_max=0.6386, n_better=63 | f82ad67 |
| `5aed4c22` | active_learning | budget=16000, seed=0, strategy=ucb-1 | best_found=1.799, frac_of_max=0.773, n_better=2 | f82ad67 |
| `531b2bde` | active_learning | budget=16000, seed=1, strategy=exploit | best_found=1.675, frac_of_max=0.7197, n_better=10 | f82ad67 |
| `55d38931` | active_learning | budget=16000, seed=0, strategy=exploit | best_found=2.327, frac_of_max=1, n_better=0 | f82ad67 |
| `a0f827d2` | active_learning | budget=16000, seed=1, strategy=random | best_found=1.578, frac_of_max=0.6782, n_better=25 | f82ad67 |
| `0b48e8b8` | active_learning | budget=16000, seed=0, strategy=random | best_found=1.538, frac_of_max=0.6609, n_better=33 | f82ad67 |
| `6685e873` | active_learning | budget=8000, seed=1, strategy=ucb-2 | best_found=1.458, frac_of_max=0.6263, n_better=84 | f82ad67 |
| `b51cc563` | active_learning | budget=8000, seed=0, strategy=ucb-2 | best_found=1.621, frac_of_max=0.6965, n_better=18 | f82ad67 |
| `9a4bbad0` | active_learning | budget=8000, seed=1, strategy=ucb-1 | best_found=1.486, frac_of_max=0.6386, n_better=63 | f82ad67 |
| `bd5d3d4a` | active_learning | budget=8000, seed=0, strategy=ucb-1 | best_found=1.799, frac_of_max=0.773, n_better=2 | f82ad67 |
| `c23681a0` | active_learning | budget=8000, seed=1, strategy=exploit | best_found=1.598, frac_of_max=0.6864, n_better=23 | f82ad67 |
| `a8783fec` | active_learning | budget=8000, seed=0, strategy=exploit | best_found=2.327, frac_of_max=1, n_better=0 | f82ad67 |
| `b7f39088` | active_learning | budget=8000, seed=1, strategy=random | best_found=1.442, frac_of_max=0.6197, n_better=101 | f82ad67 |
| `6233633f` | active_learning | budget=8000, seed=0, strategy=random | best_found=1.527, frac_of_max=0.6561, n_better=39 | f82ad67 |
| `c9209dd3` | active_learning | budget=4000, seed=1, strategy=ucb-2 | best_found=1.445, frac_of_max=0.621, n_better=100 | f82ad67 |
| `57ac30b5` | active_learning | budget=4000, seed=0, strategy=ucb-2 | best_found=1.621, frac_of_max=0.6965, n_better=18 | f82ad67 |
| `1d90ed9a` | active_learning | budget=4000, seed=1, strategy=ucb-1 | best_found=1.433, frac_of_max=0.6156, n_better=112 | f82ad67 |
| `9cfb3649` | active_learning | budget=4000, seed=0, strategy=ucb-1 | best_found=1.641, frac_of_max=0.705, n_better=13 | f82ad67 |
| `47212bfe` | active_learning | budget=4000, seed=1, strategy=exploit | best_found=1.598, frac_of_max=0.6864, n_better=23 | f82ad67 |
| `dd1f249a` | active_learning | budget=4000, seed=0, strategy=exploit | best_found=2.327, frac_of_max=1, n_better=0 | f82ad67 |
| `0620044e` | active_learning | budget=4000, seed=1, strategy=random | best_found=1.403, frac_of_max=0.603, n_better=153 | f82ad67 |
| `fbf0be18` | active_learning | budget=4000, seed=0, strategy=random | best_found=1.46, frac_of_max=0.6272, n_better=81 | f82ad67 |
| `9513bbe6` | active_learning | budget=2000, seed=1, strategy=ucb-2 | best_found=1.335, frac_of_max=0.5737, n_better=358 | f82ad67 |
| `af020e25` | active_learning | budget=2000, seed=0, strategy=ucb-2 | best_found=1.529, frac_of_max=0.6568, n_better=38 | f82ad67 |
| `08cc682f` | active_learning | budget=2000, seed=1, strategy=ucb-1 | best_found=1.335, frac_of_max=0.5737, n_better=358 | f82ad67 |
| `8723e627` | active_learning | budget=2000, seed=0, strategy=ucb-1 | best_found=1.529, frac_of_max=0.6568, n_better=38 | f82ad67 |
| `21f4a238` | active_learning | budget=2000, seed=1, strategy=exploit | best_found=1.598, frac_of_max=0.6864, n_better=23 | f82ad67 |
| `bd5e10f7` | active_learning | budget=2000, seed=0, strategy=exploit | best_found=1.529, frac_of_max=0.6568, n_better=38 | f82ad67 |
| `c97188b9` | active_learning | budget=2000, seed=1, strategy=random | best_found=1.46, frac_of_max=0.6272, n_better=81 | f82ad67 |
| `7d0f9f82` | active_learning | budget=2000, seed=0, strategy=random | best_found=1.356, frac_of_max=0.5828, n_better=286 | f82ad67 |
