# Step 6.2 — H3: policy classes, and whether calibration explains the ranking

**H3: DOMINANCE DETECTED -- H3's headline is contradicted**

| condition | threshold | observed | |
|---|---|---:|---|
| `policy_gap_over_seed_sd` | >= 2.0 | +3.0000 | PASS |
| `spearman_calibration_vs_policy_rank` | >= 0.5 | +0.2443 | **FAIL** |
| `n_seeds` | >= 5 | 10 | PASS |
| `eta_zero_reported` | == 1 | 1 | PASS |

H3 as registered is deliberately weak: *no policy class will dominate when uncertainty
is miscalibrated*. Its conditions are a real-difference bar
(`policy_gap_over_seed_sd >= 2.0`), a seed floor, a mechanism test
(`spearman_calibration_vs_policy_rank >= 0.5`) and a mandatory `eta = 0` ablation.
**The expected outcome is explicitly allowed to be negative**, and no η was re-tuned
after seeing an outcome.

## A registered deviation, declared before the run

`spearman_calibration_vs_policy_rank` does not say what the correlation runs over. Read
across landscapes it would have n = 4 at best, which cannot resolve a 0.5 bar — the
underpowering defect this project has now hit three times. So the correlation runs
across a deliberate **miscalibration sweep**: the posterior sd is scaled by
c ∈ [0.25, 0.5, 1.0, 2.0, 4.0], which moves interval coverage in a known
direction without touching the mean, and the question becomes whether the advantage of
the uncertainty-using policies over `η = 0` tracks how well calibrated the uncertainty
is. That is H3's stated mechanism, tested with enough points to see.

## Two facts about shape that make a null more likely for the wrong reasons

At four sites with a fixed assignment order a **GFlowNet's state graph is a tree** —
every sequence has exactly one trajectory, so trajectory balance has nothing to balance
and the distinctive thing a GFlowNet does cannot occur. For the same reason **PPO's
episode is a one-step bandit**: there is no credit assignment problem, so the entropy
bonus is the only part of PPO doing work. A tie between them here is a statement about
the landscape's shape, not evidence that the methods are equivalent.

## What the run says

**Active Inference's epistemic term contributes nothing.** η ∈ {0.5, 1, 2, 4} give
results identical to η = 0 on GB1 and TEV, and +0.011 over it on TrpB4. The
pre-registration states the consequence in advance: *"If PPO with an entropy bonus
matches or beats Active Inference, that is the reported result."* It beats it.

**And the reason is Step 6.1's calibration result, acting as a mechanism.** On GB1 all
seven non-PPO policies tie at **exactly 0.5250** — η = 0, the GFlowNet and MCTS all rank
by the posterior mean, and the η > 0 policies do too, because the posterior sd is small
enough that `mean + η·sd` never reorders the top 23. Step 6.1 measured that posterior as
wildly overconfident (1-sd coverage 0.013–0.060 on GB1 against a calibrated 0.683). **An
epistemic acquisition needs an epistemic term large enough to change a decision, and this
one is not.** Expected free energy therefore collapses to greedy whatever η is set to.

**The dominance is landscape-specific**, and the single number in the verdict table hides
that. On GB1 PPO + entropy leads by 0.042 against seven policies tied at 0.5250 — three
times its own seed sd. On TrpB4 the gap is 0.000. On TEV everything reaches 1.000, because
its optimum is a single mutant bought by the mandatory scan, so no policy can be
distinguished there at all.

**A denominator worth naming.** `policy_gap_over_seed_sd` is reported against the leading
policy's own seed sd. Pooling the sd across all policies — the first version of this
collector — gives **24.0** instead of 3.0 on GB1, because seven of the eight are exactly
deterministic (a fixed ranking's top-k does not vary with the seed) and averaging over
seven zeros drives the denominator to 0.0018. The gap is real either way and the verdict
is unchanged, but 24.0 is an artefact and is not the number quoted.

**The mechanism test fails.** `spearman_calibration_vs_policy_rank` is +0.244 against a
bar of 0.5, so H3's proposed explanation — that the policy ranking is explained by how
well calibrated the uncertainty is — is not supported by this measurement.

## Results


### TEV

68 training labels, 31 verification reads at B = 100.

| sd scale | 1-sd coverage | best policy | its gain | top gap | gap/seed sd | epistemic advantage over η=0 |
|---|---:|---|---:|---:|---:|---:|
| ×0.25 | 0.075 | ppo_entropy0.01 | 1.000 | 0.0000 | 0.00 | +0.0000 |
| ×0.5 | 0.147 | ppo_entropy0.01 | 1.000 | 0.0000 | 0.00 | +0.0000 |
| ×1 | 0.281 | ppo_entropy0.01 | 1.000 | 0.0000 | 0.00 | +0.0000 |
| ×2 | 0.500 | ppo_entropy0.01 | 1.000 | 0.0000 | 0.00 | +0.0000 |
| ×4 | 0.721 | ppo_entropy0.01 | 1.000 | 0.0000 | 0.00 | +0.0000 |

Every policy at the surrogate's own calibration (sd ×1):

| policy | gain | optimum hit |
|---|---:|---:|
| active_inference_eta0 | 1.000 ± 0.000 | 1.00 |
| active_inference_eta0.5 | 1.000 ± 0.000 | 1.00 |
| active_inference_eta1 | 1.000 ± 0.000 | 1.00 |
| active_inference_eta2 | 1.000 ± 0.000 | 1.00 |
| active_inference_eta4 | 1.000 ± 0.000 | 1.00 |
| gflownet_beta4 | 1.000 ± 0.000 | 1.00 |
| mcts | 1.000 ± 0.000 | 1.00 |
| ppo_entropy0.01 | 1.000 ± 0.000 | 1.00 |

### TrpB4

76 training labels, 23 verification reads at B = 100.

| sd scale | 1-sd coverage | best policy | its gain | top gap | gap/seed sd | epistemic advantage over η=0 |
|---|---:|---|---:|---:|---:|---:|
| ×0.25 | 0.039 | gflownet_beta4 | 0.564 | 0.0000 | 0.00 | +0.0112 |
| ×0.5 | 0.083 | gflownet_beta4 | 0.564 | 0.0000 | 0.00 | +0.0112 |
| ×1 | 0.191 | gflownet_beta4 | 0.564 | 0.0000 | 0.00 | +0.0112 |
| ×2 | 0.530 | gflownet_beta4 | 0.564 | 0.0000 | 0.00 | +0.0112 |
| ×4 | 0.998 | gflownet_beta4 | 0.564 | 0.0000 | 0.00 | +0.0112 |

Every policy at the surrogate's own calibration (sd ×1):

| policy | gain | optimum hit |
|---|---:|---:|
| active_inference_eta0 | 0.553 ± 0.000 | 0.00 |
| active_inference_eta0.5 | 0.564 ± 0.000 | 0.00 |
| active_inference_eta1 | 0.564 ± 0.000 | 0.00 |
| active_inference_eta2 | 0.564 ± 0.000 | 0.00 |
| active_inference_eta4 | 0.564 ± 0.000 | 0.00 |
| gflownet_beta4 | 0.564 ± 0.000 | 0.00 |
| mcts | 0.553 ± 0.000 | 0.00 |
| ppo_entropy0.01 | 0.548 ± 0.025 | 0.00 |

### GB1

76 training labels, 23 verification reads at B = 100.

| sd scale | 1-sd coverage | best policy | its gain | top gap | gap/seed sd | epistemic advantage over η=0 |
|---|---:|---|---:|---:|---:|---:|
| ×0.25 | 0.013 | ppo_entropy0.01 | 0.567 | 0.0424 | 3.00 | +0.0000 |
| ×0.5 | 0.027 | ppo_entropy0.01 | 0.567 | 0.0424 | 3.00 | +0.0000 |
| ×1 | 0.060 | ppo_entropy0.01 | 0.567 | 0.0424 | 3.00 | +0.0000 |
| ×2 | 0.188 | ppo_entropy0.01 | 0.567 | 0.0424 | 3.00 | +0.0000 |
| ×4 | 0.832 | ppo_entropy0.01 | 0.567 | 0.0424 | 3.00 | +0.0000 |

Every policy at the surrogate's own calibration (sd ×1):

| policy | gain | optimum hit |
|---|---:|---:|
| active_inference_eta0 | 0.525 ± 0.000 | 0.00 |
| active_inference_eta0.5 | 0.525 ± 0.000 | 0.00 |
| active_inference_eta1 | 0.525 ± 0.000 | 0.00 |
| active_inference_eta2 | 0.525 ± 0.000 | 0.00 |
| active_inference_eta4 | 0.525 ± 0.000 | 0.00 |
| gflownet_beta4 | 0.525 ± 0.000 | 0.00 |
| mcts | 0.525 ± 0.000 | 0.00 |
| ppo_entropy0.01 | 0.567 ± 0.014 | 0.00 |
