# Phase 4 — H2: does a generative dynamics head beat a deterministic one?

**Run:** 2026-11-29, rented A40, `PHOT_CHLRE_Chen_2023`, 165,427 encoded states, L = 118.
Three arms × three seeds from a single encode, 20 epochs each.
Reproduce with `bash scripts/phase4_pod.sh --assay PHOT_CHLRE_Chen_2023`.

**Verdict: H2 FAILS. The registered outcome applies — report B as sufficient and simplify
the architecture.**

Read the next section before the verdict table, because one of the two A arms never
trained and the distinction changes what the result licenses.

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

## The verdict table

| | `b` (deterministic) | `flow` | `ddpm` |
|---|---:|---:|---:|
| seeds | 3 | 3 | 3 |
| trained? | yes | **DIVERGED** | yes |
| `error_growth_slope` | **−0.00096 ± 0.00020** | nan | +0.06425 ± 0.01838 |
| mean `latent_vs_identity` over k = 1..9 | **0.0246 ± 0.0016** | inf | 1.3956 ± 0.0642 |
| `reward_corr_vs_measured` at k = 5 | **+0.9563** | +0.0000 | +0.7599 |
| `candidate_diversity` | 1.0105 ± 0.1978 | 0.5903 | 1.0394 ± 0.0215 |
| `few_step_fidelity` (K = 4) | — | nan | **−0.0079** |
| sec / transition | **1.18e−05** | 4.97e−04 | 5.70e−04 |

### Against the registered thresholds

| condition | `ddpm` | `flow` |
|---|---|---|
| Step 4.1 gate `few_step_fidelity ≥ 0.95` | −0.0079 **FAIL** | nan **FAIL** (diverged) |
| `error_growth_slope_ratio ≤ 0.75` | **NOT APPLICABLE** — B's slope is ≤ 0 | same |
| `gap / seed sd ≥ 2.0` | 3.55 PASS | undefined **FAIL** |
| `n_seeds ≥ 3` | 3 PASS | 3 PASS |
| `candidate_diversity_ratio ≥ 1.10` | 1.029 **FAIL** (underpowered) | 0.584 **FAIL** |
| cost override: > 5× cost for < 10% gain | **48.2× / −5576% → TRIPPED** | 42.0× |
| **H2** | **FAIL** | **FAIL (diverged)** |

The slope condition is **not met rather than waived**: B's rollout error does not compound
(−0.00096 ± 0.00020 over three seeds, confirming Step 3.4's PHOT measurement of 0.042 →
0.027), so the quantity H2 asks A to improve is absent from the baseline. That reading was
registered before the run. The verdict therefore rests on the co-primary
`reward_corr_vs_measured`, where B leads at **every** k with a real chain count, and on the
cost override.

### The DDPM arm is worse than doing nothing

`latent_vs_identity` above 1.0 means the rolled-out latent is **further** from the truth
than the un-stepped start state. The DDPM arm sits at 1.16–1.58 and *rises* with k, while B
sits at 0.025 and falls. Its `few_step_fidelity` is ≈ 0 at K = 2, K = 4 **and** K = 16
(−0.0086 / −0.0079 / −0.0056), so its sampler is near-uncorrelated with itself across step
counts — the few-step gate is not failing by a margin that more steps would close.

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
| Step 4.1 passes (`few_step_fidelity ≥ 0.95`) | **WRONG.** DDPM −0.0079; flow nan. The toy's 0.975/0.994 did not transfer |
| H2 fails | **right**, but for a reason not predicted: an arm diverged rather than underperforming |
| `candidate_diversity_ratio ≥ 1.10` passes | **WRONG.** 1.029 and 0.584. "A is generative, it will produce spread" was an assumption |
| the cost override probably decides H2 | **right.** 48.2× and 42.0× against a 5× bar |
| B's slope ≤ 0, so the ratio is not applicable | **right.** −0.00096 ± 0.00020 |

Two of five, and both wrong predictions favoured A.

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

### The DDPM gate re-measurement: the fix was necessary and changed nothing

| seed | uncapped (K = 128) | capped (K = 100) |
|---|---:|---:|
| 0 | −0.0065 | −0.0059 |
| 1 | −0.0107 | −0.0095 |
| 2 | −0.0066 | −0.0059 |

The broken reference was **not** what sank the DDPM arm. Its ≈ 0 fidelity is real, holds at
K = 2, 4 and 16 alike, and Step 4.1's FAIL stands on the corrected instrument. Recorded
because a fix that *had* moved the number would have put the original verdict in doubt, and
this one demonstrably does not.
