# Experimental Plan: A Latent World Model for Protein Engineering

## Objective

Build a **mutation-conditioned world model in latent space** that can
simulate how a protein changes after mutations and predict the
consequences for function and stability. The long-term goal is to
combine this model with reinforcement learning (RL) to discover useful
proteins.

The starting design is **not** to train the protein language model
jointly. Keep a pretrained protein language model (e.g. ESM-2) frozen,
and train a small adapter to extract task-relevant information for the
world model.

## 1. Establish a reliable latent state

**Question:** Does the adapter produce a compact latent representation
that preserves information needed to predict mutation effects?

Experiments: - Compare frozen ESM-2 features with adapter outputs at
several latent dimensions (e.g. 64, 128, 256). - Test mean pooling
against per-residue representations. - Measure whether latent features
retain residue identity, mutation position, and information predictive
of measured fitness and stability. - Use held-out proteins or mutation
backgrounds, not random mutant-level splits.

**Keep the simplest representation that predicts mutation effects.**
Rank preservation alone is not sufficient evidence that a latent space
is biologically useful.

## 2. Learn mutation-conditioned latent transitions

Train a transition model:

\[ z\_{t+1} = z_t + f\_`\theta`{=tex}(z_t, a_t, c) \]

where (z_t) is the current latent state, (a_t) is the mutation (position
and replacement amino acid), and (c) is optional fixed protein context.

Experiments: - Compare a simple residual MLP, a position-aware model,
and a small attention-based model. - Train on single mutations first;
then test on unseen double and higher-order combinations. - Compare
predicted latent changes with the adapter-encoded latents of the
experimentally observed mutant sequences. - Include an additive
mutation-effect baseline.

**Primary test:** Can the model predict the effect of a mutation in a
new sequence background better than the additive baseline?

## 3. Test anti-collapse methods fairly

Do not assume SIGReg is necessary, or that EMA and stop-gradient are
automatically better. Compare them experimentally under the same
architecture, data, compute budget, and seeds.

Run a controlled ablation: 1. No anti-collapse method. 2. SIGReg. 3.
Stop-gradient target only. 4. EMA target encoder plus stop-gradient. 5.
EMA/stop-gradient plus a modest variance or covariance regulariser.

For every arm, measure: - One-step latent prediction error. -
Mutation-position and amino-acid recovery. - Fitness/stability
prediction. - Latent variance, effective rank, and per-residue
information. - Multi-step rollout error.

Use at least three seeds. Select a method only if it improves useful
prediction and rollout, not merely latent rank. Check sensitivity to
regularisation strength.

## 4. Validate rollouts before adding RL

Starting from a known sequence, repeatedly apply predicted mutation
transitions. Compare each imagined state with the latent encoding of the
corresponding real mutant.

Test horizons of 1, 2, 4, and 8 mutations, across proteins of different
lengths and landscape types. Report both raw error and error relative to
an identity/no-change baseline. Track reward prediction at every
horizon.

**Gate:** Do not proceed to RL unless multi-step predictions remain
useful on held-out mutation combinations and do not systematically drift
or exploit model errors.

## 5. Connect the world model to fitness

Train a reward model (R(z)) to predict the relevant experimental
outcomes, such as protein function and stability.

Experiments: - Compare reward prediction from the original
frozen-encoder features and from predicted world-model latents. -
Evaluate global ranking and top-k retrieval (e.g. Precision@K), since
finding a few strong candidates matters more than ranking every variant
perfectly. - Test whether the reward model recognises beneficial
combinations, including cases where an individual mutation is harmful
but a combination is beneficial. - Compare against mutation-count,
additive, pairwise, and direct sequence-feature baselines.

## 6. Only then test reinforcement learning

Once transition and reward models pass the earlier gates, use the
learned latent world model as the RL environment.

Start with short-horizon, receding-horizon optimisation: propose a small
number of mutations, select or experimentally test candidates, update
the model, and plan again. Compare: - Greedy search. - Beam search. -
Model-based RL (e.g. a policy optimised through the learned model). -
Random and additive-model-guided selection.

Use equal experimental evaluation budgets. Include uncertainty-aware
rejection or confirmation of candidates, but first verify that
uncertainty is calibrated.

**Final success criterion:** Under the same number of experimental
measurements, world-model-guided RL should find proteins with better
measured function/stability than the simpler baselines on held-out or
prospective experiments.

## Decision rule

Advance one stage only when it beats the relevant simple baseline on
held-out data. If a stage fails, diagnose and improve that stage before
adding more complexity. The central result should be evidence that
**mutation-conditioned latent dynamics improve the discovery of useful
proteins**---not simply that the model learns a high-rank latent space
or predicts its own representations.
