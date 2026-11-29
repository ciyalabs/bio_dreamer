# Phase 4 — H2: does a generative dynamics head beat a deterministic one?

**Run:** 2026-11-29, rented A40, `PHOT_CHLRE_Chen_2023`, 165,427 encoded states, L = 118.
Three arms × three seeds from a single encode, 20 epochs each.
Reproduce with `bash scripts/phase4_pod.sh --assay PHOT_CHLRE_Chen_2023`.

**Verdict: H2 FAILS. The registered outcome applies — report B as sufficient and simplify
the architecture.**

Read the next two sections before the verdict table. One of the two A arms never trained,
and the other one's first set of numbers was read off a **broken sampler** and has been
withdrawn. Both distinctions change what the result licenses.

> **Withdrawal, 2026-11-29.** Every `ddpm` figure in the first version of this document was
> produced by a `_ddpm_sample` that broke the DDIM identity (see
> "The DDPM arm's first numbers are void"). It was fixed in `a8f7b92` and the arm re-run
> from scratch on the same encode. The numbers below are the **re-run**. The verdict is
> unchanged in every component; the readings are not.

---

## The `flow` arm diverged. That is an optimiser failure, not an answer about architectures

All three seeds diverge, at the same point in the dynamics-weight ramp, one epoch after
being finite **and improving**:

| epoch | `w` | `dyn` (seed 0) | `vs_identity` seed 0 | seed 1 | seed 2 |
|---|---|---:|---:|---:|---:|
| 3 | 0.17 | 179.9 | 0.553 | 0.639 | 0.613 |
| 4 | 0.33 | 142.9 | 0.541 | 0.631 | 0.716 |
| 5 | 0.50 | 131.1 | 0.500 | **3.3e33** | **9.1e32** |
| 6 | 0.67 | **6.1e17** | **7.0e29** | inf | 1.7e35 |
| 19 | 1.00 | 2.6e24 | inf | inf | inf |

`--clip-grad 1.0` was active on every arm and did not prevent it. Once the dynamics term
dominates, the clip renormalises the *whole* gradient onto the diverging direction, which
is visible in the other heads being dragged along: `inv` 0.005 → 32, `rew` 0.22 → 631.

**What this licenses and what it does not.** H2 fails on this arm, but it fails because the
optimiser blew up, **not** because generative dynamics were measured and found wanting.
Writing it up as the latter is the most misleading thing available in this phase, so the
collector prints the distinction, `tests/unit/test_collect_h2.py` pins it, and the verdict
table below labels it.

Two things keep this from being an open question. First, *before* diverging the arm was
already 7–10× worse than B at the same epoch (0.54–0.72 against 0.075). Second, the cost
ratio that trips the registered override (42×) is a property of the sampler, not of how
well it trained. So the repair is run because the registered claim must rest on a model
that trained — not because the outcome is in doubt.

The suspected cause, the discriminating diagnostic, and the prediction for the repaired arm
were all registered in `PREREGISTRATION.md` **before** the diagnostic was run.

---

## The DDPM arm's first numbers are void: a wrong DDIM update

Found on 2026-11-29 *after* this document's first version was committed, when the user asked
whether the generative models were correctly implemented. They were not.

`_ddpm_sample` must clip its `x0` estimate: `_abar` is clamped to 1e-5, so
`x0 = (x − √(1−ᾱ)·ε)/√ᾱ` divides by ≈ 3.16e−3 at the top of the ladder, and unclipped the
sampler reaches **3.6e8×** the target. But the DDIM update that follows,

    x ← √ᾱ' · x0 + √(1−ᾱ') · ε

assumes `x = √ᾱ·x0 + √(1−ᾱ)·ε` holds **for the pair it is handed**. Clipping `x0` and
keeping the raw `ε` breaks that, so every step injected an inconsistency, and the
inconsistencies accumulate. The signature is that **more steps is worse**. Measured on a
deterministic toy residual the model fits to an ε-loss of 0.045, as error relative to the
target:

| K | 4 | 16 | 50 | 100 |
|---|---:|---:|---:|---:|
| before | 0.863 | 0.267 | 0.993 | **2.198** |
| after | 0.963 | 0.335 | 0.606 | **0.300** |

At the full 100-step ladder the broken sampler was *worse than predicting zero*, which no
correct DDIM sampler can be. The fix recomputes `ε` from the clipped `x0`.

**This was written from scratch in `4aadd4e`, not taken from the legacy code.** The legacy
`DDPM` in `biodreamer/protein_dreamer/legacy/blocks.py` is immune to this bug *by
construction*: its ancestral update is the posterior mean `coef1·x0 + coef2·xt`, which never
touches `ε`. Comparing against it would have shown this immediately, and it was neither used
nor consulted.

**Why the test suite missed it.** The flow arm had a test that trains on a learnable residual
and asserts the sampler recovers it. The DDPM arm had only "produces a gradient" and "does
not explode". **Boundedness is not correctness**, and a test that a sampler cannot explode is
structurally incapable of detecting a wrong-but-bounded one. Three tests now close it, each
verified to *fail* on the reintroduced bug rather than assumed to:
`test_a_trained_ddpm_recovers_a_deterministic_residual`,
`test_MORE_ddpm_steps_is_not_WORSE_which_is_how_the_broken_update_showed_itself`, and
`test_the_ddim_identity_holds_for_the_pair_the_update_uses`. Only the second of the three
could have caught *this* bug, and it is the only one that varies K.

### What the re-run changed

Same encode, same three seeds, same 20 epochs, same hyper-parameters — only the sampler
differs. `results/pod_phase4/` holds the void run; `results/pod_ddpm_fixed/` the re-run.

| | void | re-run | |
|---|---:|---:|---|
| `few_step_fidelity` (K = 4) | −0.0079 | **+0.0385** | sign flipped; both ≈ 0 against a 0.95 bar |
| `error_growth_slope` | +0.06425 ± 0.01838 | **+0.05064 ± 0.00907** | still positive, B's is negative |
| mean `latent_vs_identity` | 1.3956 ± 0.0642 | **1.3806 ± 0.0426** | still worse than doing nothing |
| `reward_corr_vs_measured` @ k = 5 | +0.7599 | **+0.6186** | the arm got **worse** on the co-primary |
| `candidate_diversity` | 1.0394 ± 0.0215 | **1.0413 ± 0.0342** | unchanged |
| sec / transition | 5.70e−04 | **6.05e−04** | cost ratio 48.2× → 51.2× |

Two of these deserve to be said plainly rather than buried. First, the fix moved the gate
reading from *slightly negative* to *slightly positive* — the bug was not what made the gate
fail, but the first document reported a negative number as if it meant something, and it did
not. Second, **the broken sampler flattered the arm on the co-primary**: breaking the
identity damps the predicted residual toward zero, and on this assay the un-stepped identity
is a strong baseline, so a damped sampler scored better. The honest reading of the arm is
worse than the one originally published, not better.

Per-seed, the co-primary spread is wide — +0.712 / +0.516 / +0.627 at k = 5 — which is worth
stating because the aggregate 0.6186 is not a tight number. It does not touch the comparison:
B is at +0.9563, far outside that spread at every k with a real chain count.

---

## The verdict table

| | `b` (deterministic) | `flow` | `ddpm` |
|---|---:|---:|---:|
| seeds | 3 | 3 | 3 |
| trained? | yes | **DIVERGED** | yes |
| `error_growth_slope` | **−0.00096 ± 0.00020** | nan | +0.05064 ± 0.00907 |
| mean `latent_vs_identity` over k = 1..9 | **0.0246 ± 0.0016** | inf | 1.3806 ± 0.0426 |
| `reward_corr_vs_measured` at k = 5 | **+0.9563** | +0.0000 | +0.6186 |
| `candidate_diversity` | 1.0105 ± 0.1978 | 0.5903 | 1.0413 ± 0.0342 |
| `few_step_fidelity` (K = 4) | — | nan | **+0.0385** |
| sec / transition | **1.18e−05** | 4.97e−04 | 6.05e−04 |

`ddpm` column = the re-run with the fixed sampler. `flow` = the registered arm, which
diverged; the repair attempt below diverged too.

### Against the registered thresholds

| condition | `ddpm` | `flow` |
|---|---|---|
| Step 4.1 gate `few_step_fidelity ≥ 0.95` | +0.0385 **FAIL** (25× short) | nan **FAIL** (diverged) |
| `error_growth_slope_ratio ≤ 0.75` | **NOT APPLICABLE** — B's slope is ≤ 0 | same |
| `gap / seed sd ≥ 2.0` | 5.69 PASS | undefined **FAIL** |
| `n_seeds ≥ 3` | 3 PASS | 3 PASS |
| `candidate_diversity_ratio ≥ 1.10` | 1.031 **FAIL** (underpowered) | 0.584 **FAIL** |
| cost override: > 5× cost for < 10% gain | **51.2× / −5515% → TRIPPED** | 42.0× |
| **H2** | **FAIL** | **FAIL (diverged)** |

The slope condition is **not met rather than waived**: B's rollout error does not compound
(−0.00096 ± 0.00020 over three seeds, confirming Step 3.4's PHOT measurement of 0.042 →
0.027), so the quantity H2 asks A to improve is absent from the baseline. That reading was
registered before the run. The verdict therefore rests on the co-primary
`reward_corr_vs_measured`, where B leads at **every** k with a real chain count, and on the
cost override.

### The DDPM arm is worse than doing nothing

`latent_vs_identity` above 1.0 means the rolled-out latent is **further** from the truth
than the un-stepped start state. The DDPM arm sits at 1.19–1.46 and *rises* with k, while B
sits at 0.025 and falls. Its `few_step_fidelity` is ≈ 0 at K = 2, K = 4 **and** K = 16
(+0.0455 / +0.0385 / +0.0305), so its sampler is near-uncorrelated with itself across step
counts — the few-step gate is not failing by a margin that more steps would close. This
holds on the **fixed** sampler, whose step profile is now monotone, so it is a statement
about the trained model rather than about the update rule.

---

## Four defects in this project's own measurement code, found by this run

None is a result. Each either destroyed a verdict or manufactured one. All four are logged
as amendments in `PREREGISTRATION.md` with their fixes, and all are pinned by tests.

1. **The collector crashed on the diverged arm.** `inf`/`nan` reached `statistics.pstdev`,
   which raised `AttributeError`, so the arm that trained *correctly* also produced no
   verdict. A non-finite arm is now reported as `DIVERGED` and fails; finite arms score.
2. **The co-primary was read off one chain.** `reward_corr_vs_measured` was taken at the
   deepest k present, where `build_chains` finds 1–2 chains on PHOT. A correlation over one
   point is 0.0 by construction and over two is ±1.0 — the run reported B at **0.000** and
   the DDPM arm at **+1.000** on exactly that basis. The number the verdict rests on was
   noise, **in A's favour**. Now read at the deepest k with ≥ 100 chains, with the full
   k-profile and chain counts printed. *Disclosure:* the 100-chain floor was chosen after
   seeing n = 1 produce 0.0, so it is not pre-specified; it corrects an undefined statistic
   rather than selecting an outcome, and B leads A at every k with a real chain count.
3. **Step 4.1's gate was measured against a reference the sampler cannot reach.**
   `FIDELITY_K_REF = 128` exceeds the DDPM arm's 100-level ladder, so
   `linspace(99, 0, 128).long()` repeats indices and the reference re-noises at levels it
   had already left. Capped at the arm's own ladder and re-measured eval-only.
4. **`candidate_diversity_ratio ≥ 1.10` cannot resolve its own effect size.** B's three
   seeds give 1.2577 / 0.7735 / 1.0003 — a seed sd of **19.6% of the mean** against a 10%
   required gap. Not relaxed: it decides as registered, and it changes nothing here because
   both arms score below 1.0 rather than marginally above 1.10. The collector now prints
   the seed noise and flags the clause. The case it guards against is the one that did not
   happen: a 1.12 would have been a registered PASS the data could not support.

---

## The recorded predictions, scored

| prediction | outcome |
|---|---|
| Step 4.1 passes (`few_step_fidelity ≥ 0.95`) | **WRONG.** DDPM +0.0385; flow nan. The toy's 0.975/0.994 did not transfer |
| H2 fails | **right**, but for a reason not predicted: an arm diverged rather than underperforming |
| `candidate_diversity_ratio ≥ 1.10` passes | **WRONG.** 1.031 and 0.584. "A is generative, it will produce spread" was an assumption |
| the cost override probably decides H2 | **right.** 51.2× and 42.0× against a 5× bar |
| B's slope ≤ 0, so the ratio is not applicable | **right.** −0.00096 ± 0.00020 |
| *(after the diagnostic)* the repaired flow arm will not explode | **WRONG.** It exploded at epoch 8 |

Two of six, and all three wrong predictions were predictions in A's favour. Scored on the
re-run figures; the first four scored the same on the void ones.

---

## The divergence diagnostic

Registered question, written before the run: *does the flow arm train stably without the
self-consistency bootstrap?* Registered prediction: **yes** — and if it diverged too, the
cause would be the 256× dynamics-loss scaling or the ramp, and the repair would be wrong.

**The bootstrap is confirmed as the explosive element.** With `--shortcut-weight 0`, the
dynamics loss falls monotonically for all 20 epochs and never once rises above its initial
value — 559 → 47, no `inf`, no `nan`. The registered arm, identical but for that term,
reached 2.6e24.

**But the arm is useless anyway, and the control was unusable by construction.** While the
loss falls, the thing that matters *rises* monotonically:

| epoch | 3 | 5 | 8 | 12 | 16 | 19 |
|---|---:|---:|---:|---:|---:|---:|
| `dyn` | 190.4 | 128.7 | 87.6 | 62.9 | 52.6 | **47.0** |
| `vs_identity` | 1.117 | 3.981 | 11.869 | 20.029 | 25.548 | **28.158** |

The finished model scores `few_step_fidelity` **0.0419** and `vs_identity` 5.97 at k = 1.
The reason is a fact this project had **already written down** and I failed to carry into
the diagnostic's design: `sample_residual` conditions the field on `log2d = log2(K) = 2`,
while the flow term anchors only `j = LOG2_STEPS = 8`. With the bootstrap off, **index 2 is
never trained**. The pre-registration's own Step 4.1 prediction says the consequence —
"without it the same toy gives ≈ 0.0" — and 0.042 is that number. The control could not
sample at the operating step count no matter how well it trained.

So the diagnostic establishes what caused the explosion, and establishes nothing about
whether the repair yields a working arm.

**A structural finding it made visible.** The bootstrap propagates *downward* from the
anchored index, so signal reaches the sampling index along
`j = 8 → 7 → 6 → 5 → 4 → 3 → 2`: **six rounds of self-distillation between the only
grounded index and the only index the sampler uses.** That is a consequence of pairing
`LOG2_STEPS = 8` with `n_steps = 4` in this project's own setup — not a property of flow
matching — and it is the most plausible reason a toy that worked at 0.975/0.994 did not
transfer. Anyone continuing this line should anchor the flow term at the index the sampler
actually uses, or shorten the chain.

### The registered repair REFUTED the prediction recorded for it

`--shortcut-warmup 5` holds the bootstrap at zero until the flow term has grounded the
field, then ramps it. The prediction registered before the run was **"no explosion, and
still a failing arm."** One seed, same assay and encode:

| epoch | 5 | 6 | 7 | **8** | 9 | 19 |
|---|---:|---:|---:|---:|---:|---:|
| `w` | 0.50 | 0.67 | 0.83 | **1.00** | 1.00 | 1.00 |
| `sc_w` | 0 | 0 | 0 | **0.042** | 0.083 | 0.25 |
| `dyn` | 134.3 | 115.9 | 102.7 | **4.9e21** | 2.0e24 | 1.1e25 |
| `vs_identity` | 5.27 | 7.53 | 11.20 | **inf** | inf | inf |

It exploded at epoch 8 — the first epoch on which `sc_w` is non-zero — and at
`sc_w = 0.042`, **one twenty-fourth** of the registered shortcut weight. The arm had been
finite and the dynamics loss falling for five consecutive epochs before that. Final eval:
`few_step_fidelity` `nan`, `vs_identity` `inf`.

**The confound, and why it is resolved.** Epoch 8 is also where `w` first reaches 1.00, so
on this run alone the two are inseparable. The no-shortcut diagnostic settles it: it reached
`w = 1.00` at the same epoch 8 and ran all twelve remaining epochs with the dynamics loss
falling monotonically to 47, never `inf`. **Full dynamics weight on its own does not
diverge.** The bootstrap does.

**What this means, stated against my own prediction.** I predicted the schedule was the
problem and the repair would hold. It did not. The self-consistency term destabilises
*whenever* it is switched on and at a weight 24× below nominal, which — after finding one
genuine arithmetic bug in the sibling arm the same day — I now treat as a suspected
implementation problem and not a tuning question. The mechanism is unbounded by
construction: the bootstrap target is the field evaluated **off-path** at
`x_mid = xs + d·v₁`, with no Lipschitz constraint and no EMA target network — the two things
the original formulation relies on and this implementation does not have.

**The flow arm is therefore reported as NOT SUCCESSFULLY TRAINED in this project.** That is
an honest limitation of this implementation, *not* a measurement of flow matching and *not*
evidence that generative dynamics cannot help. Named remedies for anyone continuing:
an EMA target network, clipping the bootstrap target, a larger batch, anchoring the flow
term at the index the sampler actually uses (`j = 2`), or shortening the six-level chain.

No further variants were run. H2's verdict is fixed by a 42–51× cost ratio that no training
fix touches, and spending the budget to lose more precisely would be spending it for
nothing.

### Correction: the earlier "the fix was necessary and changed nothing" is withdrawn

The first version of this document reported the Step 4.1 reference cap (defect 3) as a fix
that moved the fidelity readings by < 0.002, and concluded that *"Step 4.1's FAIL stands on
the corrected instrument."* Both the uncapped and capped columns in that table were produced
by the broken sampler, so the sentence rested on an instrument that was *still* wrong in a
way defect 3 had nothing to do with. The capped-vs-uncapped comparison itself remains valid
— capping genuinely changed little — but the conclusion drawn from it was premature.

Step 4.1 does still FAIL, now on the re-run: **+0.0385 against a 0.95 bar**, with the same
≈ 0 reading at K = 2 and K = 16. The difference is that this is measured on a sampler whose
step profile is monotone, so the FAIL is now a property of the trained model.
