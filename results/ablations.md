# Step 7.1 — the ten required ablations

**Generated from `results/phase7_inventory.json` and `results/phase7_ablations.json`. Do not edit by hand.**

> *"An unablated decision is an assertion."* -- the step's own premise.

## Summary

| ablation | question | status | metric |
|---|---|---|---|
| `abl_pooling` | Per-residue versus pooled latent | **run for this step** | rank_preserved_vs_input (Step 3.2's gate metric) |
| `abl_inverse_head` | With / without inverse-dynamics head | **run for this step** | rank_preserved_vs_input, one_step_vs_identity |
| `abl_sigreg` | With / without SIGReg, and the action-contrastive alternative | **run for this step** | rank_preserved_vs_input, one_step_vs_identity |
| `abl_dynamics` | Flow matching vs DDPM vs deterministic | harvested | error_growth_slope over a rollout; reward correlation at the end of it |
| `abl_sampling_steps` | Few-step versus many-step sampling | harvested | few_step_fidelity (K=4 against the many-step reference) |
| `abl_eta` | Eta in the expected free energy, including 0 | harvested | epistemic_advantage_over_eta0 (best eta minus eta=0, fixed eta=1) |
| `abl_static_context` | Static structural context present versus absent | harvested | spearman_mean over H1's 11 assays |
| `abl_backbone` | Encoder backbone swap | harvested | spearman_mean over H1's 11 assays; positional rank in Step 1.3 |
| `abl_ema` | EMA target reinstated (does it help after all?) | **run for this step** | rank_preserved_vs_input, final dynamics loss |
| `abl_trust_region` | Trust region on / off (from Step 6.1) | harvested | realised gain fraction, and predicted-fitness inflation |

6 of 10 were already measured by the phase whose subject they were: the three dynamics arms **are** Phase 4, the eta sweep **is** Step 6.2, the trust region **is** Step 6.1. Re-running them would produce a second, differently-seeded copy of a published number rather than new evidence, so they are harvested with a pointer to the run that measured them. `scripts/phase7_inventory.py` fails if a harvested claim loses its evidence.

## Harvested

### `abl_dynamics` — Flow matching vs DDPM vs deterministic

Metric: error_growth_slope over a rollout; reward correlation at the end of it

| arm | value | source |
|---|---:|---|
| deterministic (B), slope | -0.0009558 | `4.2/error_compounding_3arm@11de0117` |
| DDPM, slope | +0.05064 | `4.2/error_compounding_3arm@11de0117` |
| deterministic (B), reward corr | +0.9563 | `4.2/error_compounding_3arm@11de0117` |
| DDPM, reward corr | +0.6186 | `4.2/error_compounding_3arm@11de0117` |
| flow matching, diverged seeds | +3 | `4.1/flow_training@35119d29` |

this ablation IS Phase 4, at 3 seeds. The flow arm is recorded as NOT SUCCESSFULLY TRAINED rather than as a loss: it diverged on 3 of 3 seeds, and PREREGISTRATION.md forbids reading it as evidence about flow matching.

### `abl_sampling_steps` — Few-step versus many-step sampling

Metric: few_step_fidelity (K=4 against the many-step reference)

| arm | value | source |
|---|---:|---|
| few-step fidelity, DDPM, fixed-DDIM | +0.03854 | `4.1/few_step_equivalence@c8ae131f` |
| cost ratio, DDPM over deterministic | +51.18 | `4.2/sampling_cost@2a497d09` |
| accuracy bought per unit cost | -55.15 | `4.2/sampling_cost@2a497d09` |

Step 4.1's gate asks for >= 0.95 and the measurement is 0.039, so few-step sampling is not equivalent to many-step here. The cost arm says the many-step alternative costs 51x and buys negative accuracy, so neither side of the ablation supports the generative head.

### `abl_eta` — Eta in the expected free energy, including 0

Metric: epistemic_advantage_over_eta0 (best eta minus eta=0, fixed eta=1)

| arm | value | source |
|---|---:|---|
| GB1, sd x1 | +0 | `6.2/active_inference@9e8d7439` |
| TEV, sd x1 | +0 | `6.2/active_inference@a60beb99` |
| TrpB4, sd x1 | +0.01118 | `6.2/active_inference@ee3c252a` |
| eta = 0 reported (registered as mandatory) | +1 | `6.2/active_inference@9e8d7439` |

this ablation IS Step 6.2, at 10 seeds and across a five-level miscalibration sweep. eta=0 is exactly greedy, and the epistemic term buys 0.0000 on two of three landscapes.

### `abl_static_context` — Static structural context present versus absent

Metric: spearman_mean over H1's 11 assays

| arm | value | source |
|---|---:|---|
| structure kernel present (pi*k_struct + (1-pi)*k_seq) | +0.5741 | `2.4/gp_composite_kernel@d810698c` |
| structure kernel absent (sequence kernel only) | +0.5586 | `2.4/gp_composite_kernel@d810698c` |

both arms come from the SAME ledger run, so they share the split, the assays and the mean function and differ only in the kernel. Step 2.5 registers `structure_kernel_margin > 0.05` for this comparison and the measured margin is **+0.0155**, so the structure kernel does not clear the bar registered for it. Kermut's own ablation ranks this component first, which is why it was worth testing and why the small margin is worth reporting rather than folding into a total.

### `abl_backbone` — Encoder backbone swap

Metric: spearman_mean over H1's 11 assays; positional rank in Step 1.3

| arm | value | source |
|---|---:|---|
| embeddings from SaProt, prior from ESM-2 | +0.4437 | `2.4/gp_composite_kernel@b95406cc` |
| embeddings from ESM-2, prior from ESM-2 | +0.4195 | `2.4/gp_composite_kernel@d45cfdd2` |
| prior from SaProt | +0.4102 | `2.4/gp_composite_kernel@81afc340` |
| prior from MSA Transformer | +0.5247 | `2.4/gp_composite_kernel@d810698c` |
| latent rank at the mutated position, SaProt (Step 1.3) | +0.1969 | `1.3/backbone_sweep@edb4c87f` |
| latent rank at the mutated position, ESM-2 (Step 1.3) | +0.2651 | `1.3/backbone_sweep@edb4c87f` |

two backbone axes exist and they move the headline by different amounts: swapping the EMBEDDING backbone is worth +0.0242 (SaProt 0.4437 against ESM-2 0.4195, prior held at ESM-2), while swapping the ZERO-SHOT PRIOR is worth +0.0918 (MSA Transformer 0.5247 against SaProt 0.4329, embeddings held at SaProt) -- nearly four times as much. The prior, not the encoder, is what carries H1. Step 1.3 also measured the backbones the other way round: ESM-2's latent ranks the mutated position better than SaProt's (0.2651 against 0.1969), so the encoder this project chose is not the stronger one on that axis either.

### `abl_trust_region` — Trust region on / off (from Step 6.1)

Metric: realised gain fraction, and predicted-fitness inflation

| arm | value | source |
|---|---:|---|
| TEV, B=100, off | +0.4353 | `6.1/trust_region_ablation@21f86b86` |
| TEV, B=100, on | +1 | `6.1/trust_region_ablation@21f86b86` |
| TrpB4, B=300, off | +0.5825 | `6.1/trust_region_ablation@cab0af6a` |
| TrpB4, B=300, on | +0.397 | `6.1/trust_region_ablation@cab0af6a` |
| GB1, B=100, inflation off | -0.7904 | `6.1/trust_region_ablation@1a2aa350` |
| GB1, B=100, inflation on | -0.2081 | `6.1/trust_region_ablation@1a2aa350` |

this ablation IS Step 6.1, over 4 landscapes x 3 budgets. The trust region removes predicted-fitness inflation almost exactly (to 1e-9) and costs realised gain on TrpB4 while buying it on TEV -- it is a safeguard, not an improvement, and it is reported as one.

## Run for this step

- **`abl_pooling`** — the two arms differ in assay set (every planning assay against GCN4 alone) and in epoch count (20 against 3) as well as in state, so the 0.553/0.146 gap cannot be attributed to pooling. The pooled arm also reaches that score on a cache that admits 55 of D7PM05's 20,513 transitions, so it is scored on a different and much easier transition set. A paired run is needed.
- **`abl_inverse_head`** — never run. Step 3.1's docstring predicts the head contributes almost no gradient because Step 1.4 recovers position and residue at 0.999 from the frozen rows, and `world_model_B.md` measures inverse position top-1 at 1.000 from epoch 1 -- but predicting that a term does nothing is not the same as removing it and measuring that nothing changes.
- **`abl_sigreg`** — SIGReg OFF was never run at all -- the registered ladder adds rungs and never removes the one term the architecture already has, and SIGReg is described in Step 3.1 as the ONLY anti-collapse mechanism. The action-contrastive alternative was run but only in prose, on one assay at one seed, and not under the ledger.
- **`abl_ema`** — run once, at one seed, on one assay, and recorded in prose rather than in the ledger. It is also the rung with the most interesting reported effect -- it barely moves rank but makes the dynamics loss monotone, 521 -> 0.42 against a baseline that wandered to 197 in one run and not in another. A claim about stability from a single seed is exactly what Step 7.2 forbids.

### D7PM05_CLYGR_Somermeyer_2022

| arm | seeds | `rank_preserved_vs_input` | `one_step_vs_identity` | inverse pos@1 | what it changes |
|---|---:|---|---|---:|---|
| `contrastive` | 3 | 0.0201 ± 0.0013 | 0.9953 ± 0.0022 | 0.990 | --sigreg 0 --contrastive 1.0: the action-contrastive alternative in SIGReg's place |
| `ema` | 3 | 0.1416 ± 0.0110 | 0.0322 ± 0.0066 | 1.000 | --ema-decay 0.996: takes the dynamics target from a trailing copy instead of a stop-gradient |
| `inverse_off` | 3 | 1.4470 ± 0.0216 | 0.4742 ± 0.0277 | 0.044 | --inverse-weight 0: removes the inverse-dynamics head's gradient |
| `registered` | 3 | 0.0523 ± 0.0249 | 0.0149 ± 0.0027 | 1.000 | the registered architecture: SIGReg on, inverse head on, no EMA, per-residue state |
| `sigreg_off` | 3 | 0.0592 ± 0.0192 | 0.0081 ± 0.0007 | 1.000 | --sigreg 0: removes the only anti-collapse term |

| ablation | arm | against | Δ rank_preserved | Δ / seed sd |
|---|---|---|---:|---:|
| `abl_sigreg` | contrastive | registered | -0.0323 | -1.3 |
| `abl_ema` | ema | registered | +0.0893 | +3.3 |
| `abl_inverse_head` | inverse_off | registered | +1.3946 | +42.3 |
| `abl_sigreg` | sigreg_off | registered | +0.0068 | +0.2 |

### PHOT_CHLRE_Chen_2023

| arm | seeds | `rank_preserved_vs_input` | `one_step_vs_identity` | inverse pos@1 | what it changes |
|---|---:|---|---|---:|---|
| `registered_pooled` | 3 | 0.6671 ± 0.0273 | 0.0275 ± 0.0019 | 1.000 | --state pooled: the mean-pooled 1280-d state the reward head uses |
| `registered_residue` | 3 | 0.2354 ± 0.0348 | 0.0357 ± 0.0027 | 1.000 | the registered per-residue state |

| ablation | arm | against | Δ rank_preserved | Δ / seed sd |
|---|---|---|---:|---:|
| `abl_pooling` | registered_pooled | registered_residue | +0.4317 | +9.8 |

## What the four say

A difference counts as real only if it exceeds **2 x the pooled seed sd**, which is the project's registered standard for seed noise (`PREREGISTRATION.md`). Applied here:

| ablation | arm | Δ | Δ / seed sd | real? |
|---|---|---:|---:|---|
| `abl_sigreg` | contrastive | -0.0323 | -1.3 | no -- inside seed noise |
| `abl_ema` | ema | +0.0893 | +3.3 | **yes** |
| `abl_inverse_head` | inverse_off | +1.3946 | +42.3 | **yes** |
| `abl_sigreg` | sigreg_off | +0.0068 | +0.2 | no -- inside seed noise |
| `abl_pooling` | registered_pooled | +0.4317 | +9.8 | **yes** |

Three readings follow, and one of them is a correction.

**SIGReg does nothing measurable.** Step 3.1 calls it "the anti-collapse mechanism, and with no EMA it is the ONLY one". Removing it moves rank preservation by +0.0068, which is +0.2 seed sd. The registered arm's own spread is +/- 0.0249 on a mean of 0.0523 -- 48% relative -- so a single-seed reading of this ablation can land anywhere; the first seed run here suggested SIGReg OFF nearly doubled rank preservation, and three seeds show that was noise. This is the Phase 3 instability ("one baseline run blew up, a second with identical settings did not") with a number attached.

**The inverse-dynamics head is what holds the latent down, and the rank metric alone cannot see it.** Removing the head sends `rank_preserved_vs_input` to 1.447 -- the latent carries MORE effective rank than its input, and more than twice Step 3.2's 0.70 threshold -- while the inverse head recovers the action at 0.044 and the one-step error rises to 0.474 of the identity baseline. With nothing pulling the latent towards action-relevant structure, SIGReg is free to inflate it into isotropic noise, which is exactly what maximises the gate's own metric. Step 3.2's one-step clauses, added on 2026-11-29, are the only reason this configuration does not pass the gate, and this is the first direct measurement that they were needed.

**The EMA target is the one registered rung that works, and it works on variance more than on the mean.** +0.0893 (+3.3 seed sd) on rank preservation, consistent with Phase 3's single-seed +0.015, but the larger effect is stability: seed sd +/- 0.0110 against the registered arm's +/- 0.0249. Phase 3 reported that EMA made the dynamics loss monotone and could not say whether that was the seed; three seeds say it is not.

And the fourth, where the obvious reading is **wrong**:

**`abl_pooling`'s +0.4317 was read twice on this one assay and got two wrong answers.** `rank_preserved_vs_input` is a ratio, and mean-pooling destroys rank before the world model is given the input: on PHOT the pooled input's effective rank is **7.5** against the per-residue input's **90.4**, so the pooled arm preserves a larger fraction of a far smaller quantity. On PHOT in absolute terms:

| state | input eff. rank | latent eff. rank | `rank_preserved` |
|---|---:|---:|---:|
| pooled | 7.5 | **5.0** | 0.6671 |
| per-residue (registered) | 90.4 | **21.3** | 0.2354 |

*This corrects two claims made earlier in this phase, mine both times.* On the strength of the ratio alone I first wrote that the per-residue state was "the single biggest cause of Step 3.2's failure" and the largest effect in Phase 7. I then corrected that to a pure denominator artifact and concluded from the table above that the registered state was the stronger representation. **Both readings were this one assay, and the second was the first error in the other direction.**

The paired six-assay reading settles it. Over six planning assays at three seeds each, the numerator favours pooling **1.63x** (latent eff. rank 7.82 against 4.80) and the denominator favours it **2.97x** (input eff. rank 21.64 against 64.31). **On absolute latent rank pooling wins 5 of 6 assays** -- PHOT, the assay this table is drawn from, is the sole exception. So the effect is real, the metric overstates it about threefold, and the registered state is not the stronger representation outside PHOT. What survives from the correction is the confound, not the conclusion. Full decomposition: `results/pooled_vs_residue_gate.md`.

Phase 3 warned that this metric confounds starvation with collapse ("starvation and collapse look alike in this metric"); it confounds a low-rank input too, and the warning should have been carried forward before the number was generalised -- in either direction.

Two further confounds in the same metric, both measured here rather than argued: it grows with the amount of data a run sees -- the same assay in the same state gives 0.667 at 20,000 transitions and 1.213 at 60,000 -- and the six planning assays differ threefold in transition count, so Step 3.2's mean-across-assays clause measures data volume alongside architecture. `results/pooled_vs_residue_gate.md` reads the gate on both states at the same six assays and three seeds.

`one_step_vs_identity` is reported but never used to rank an arm. A collapsed latent is trivially easy to step forward, so a low value can mean the model is good or that there is nothing left to predict -- Phase 3 measured exactly that on four assays, where the registered baseline won the one-step metric with a reward head that had gone constant.

