# Pre-registration — ProteinDreamer, H1 to H4

**Registered:** 2026-10-27, before any world model exists.
**Deliverable of Step 0.6.** Machine-checked form lives in `plan.yaml`; `bdtrack status`
evaluates every threshold below against logged metrics.

---

## Why this file exists

A negative result is publishable only if the criterion for failure was fixed in advance.
Written afterwards, a threshold is a rationalisation. Every number here is committed and
dated, and **no threshold is edited once Phase 1 begins** — if one must change, the edit is
logged in the amendment table at the end with its reason, and the original stays visible.

The thresholds are grounded in measurements already taken (Steps 0.2–0.5) rather than chosen
for convenience. Where a number is a judgement rather than a measurement, it says so.

---

## Definitions fixed in advance

Ambiguity here is how a threshold gets reinterpreted later.

| Term | Fixed meaning |
|---|---|
| **Greedy** | Hill-climbing with **5 random restarts**, max 20 steps, on the same oracle as the method under test. *Not* single-step. Measured from the **verified** wild type over 10 seeds: single-restart finds the optimum on 0 of GB1/TEV/TrpB4; 5-restart gives GB1 0.7, TrpB4 0.4, TEV 0.0; 100 restarts gives 1.0, 1.0 and 0.6. The restart count decides the comparison, so it is fixed here. *The figures in this row were wrong twice on 2026-11-26 -- see the amendment table. The definition never changed.* |
| **Additive null** | `AdditiveNull.fit_on_singles`: a site-independent linear model fitted on the wild type and single mutants only, extrapolated to higher orders. |
| **Strongest baseline** | The **maximum** over {greedy, additive null, stack-top-k, random} on the metric in question. Not a chosen comparator. |
| **Oracle budget** | Number of *true* fitness evaluations a method may request. Headline budget **B = 100**, swept over {30, 100, 300}. |
| **Seed noise** | Pooled standard deviation across seeds of the same configuration. A difference counts only if it exceeds **2 × pooled sd**. |
| **Primary landscape** | **TEV, depth-filtered** (reads ≥ median = 209, n = 79,630). The landscape where greedy failure is *total* — 0 of 10 seeds at 5 restarts, 0.6 at 100, path accessibility 0.042 — with substantial structured epistasis present (out-of-fold pairwise increment +0.257). GB1 (+0.417, greedy 0.7) and TrpB3E (+0.196, greedy 0.4) combine the two as well; TEV is the extreme of the set. *Amended 2026-11-26: Step 0.5 chose TEV because its additive signal was absent, which Step 1.1 showed to be read noise — its reliability ceiling is R² ≤ 0.668. The choice stands; the reason for it does not, and the full-depth landscape must not be used.* |
| **Negative controls** | **ParD2, ParD3, DHFR (protein level)** — near-additive (cv1 0.839, 0.849, 0.784). A planner should show little or no advantage here. *DHFR added 2026-11-26; its nucleotide-level figures are not protein-level figures.* |
| **Oracle cost of a baseline** | Distinct sequences measured, counted by `CountingOracle`; repeat queries are free. The registered greedy costs order 10³ on a four-site landscape — see the amendment table. |

---

## H1 — the reward head is competitive and beats the null

**Step 2.2. Gate: yes.** Failing this stops the project at Phase 2.

| Condition | Threshold | Grounding |
|---|---|---|
| `spearman_mean` on the higher-order extrapolation protocol | **≥ 0.55** | Published band on the same protocol: ProteinNPT 0.56, MULTI-evolve 0.61, Kermut 0.62, Cerebra 0.65. 0.55 puts us at the lower edge of it. |
| `margin_over_additive_null` | **> 0.05** Spearman | A margin smaller than this is indistinguishable from the null given assay-to-assay spread. |
| `frac_assays_beating_null` | **≥ 0.70** | A mean can be carried by a few assays; most must beat the null. |
| `spearman_mean_vs_frozen_regression` | **> 0** | Must beat a plain regression head on the frozen encoder, or the world-model training added nothing. |

**Protocol:** train on <300 single and double mutants, test on unseen 3+ mutants — the setting
Cerebra and MULTI-evolve report, so the numbers are comparable. Uses the **`benchmark`
instance** (Step 0.3 two-instance rule); H4 must not use it.

**If missed:** do not proceed to Phase 3. The reward model is the foundation; a planner on a
weak oracle generates confident nonsense. Diagnose in this order: encoder (D2 result), adapter
capacity, loss (ranking vs regression), per-assay normalisation.

> **❌ OUTCOME, 2026-11-27: H1 MISSED.** `spearman_mean` **+0.409** against 0.55 and
> `frac_assays_beating_null` **0.636** against 0.70 both fail; the additive-null margin
> (+0.085) and the frozen-regression margin (+0.108) pass. **Phase 3 is blocked.** No
> threshold was edited. Full report: `results/reward_benchmark.md`.
>
> **✅ OUTCOME, 2026-11-28: H1 PASSES on the completed reward model.** `spearman_mean`
> **+0.574**, additive-null margin **+0.250**, assays beating the null **0.909**,
> frozen-regression margin **+0.273** — all four. The reward model is now a GP with
> Kermut's composite kernel and an alignment-based zero-shot prior mean; the +0.409 above
> was a 266k MLP head and the intermediate +0.479 was that GP missing two components.
> **No threshold was edited at any point**; two experiments registered under Step 2.4 and
> never run were run. `structure_kernel_margin` fails at +0.0494. See the Phase 2 gate
> below and `diagnostics/finetune_scoping.md` §9.
>
> The diagnosis follows the order prescribed above and stops at the first item. A plain
> `RidgeCV(pooled_embedding ++ mutation_count)` scores **+0.390** — the trained 266k head
> beats it by **+0.019** and loses on median. Adapter capacity, loss choice and per-assay
> normalisation are all acquitted (the last provably: per-assay Spearman is invariant
> under increasing per-assay rescaling). The encoder representation is the constraint,
> and specifically the decision to mean-pool it: `pool_first` was validated on stability
> with single mutants of 36–72 residue domains and never tested on multi-mutant fitness.
>
> `vs_zeroshot` and a matched-assay `vs_literature` comparison were **not run**, and are
> recorded as not done rather than estimated.
>
> **Follow-up, same day: the encoder diagnosis is now closed.** The suspected cause —
> mean-pooling the 1280-d latent — was tested on a $0.70 A40 rental and **cleared**.
> Four readouts of the same frozen latents (pooled / mutated-position / displacement /
> both) land within **0.005** of each other, against an init spread of ±0.012, and the
> gain from reading mutated positions correlates **−0.484** with sequence length when the
> hypothesis required a positive correlation. `pool_first` is exonerated. Every item in
> the prescribed diagnosis order is now resolved, which leaves the frozen encoder's
> representation itself. See `diagnostics/positional_readout.md`.

---

## H2 — flow matching beats deterministic dynamics

**Step 4.2. Gate: no** — this chooses an architecture, it does not stop the project.

| Condition | Threshold | Grounding |
|---|---|---|
| `error_growth_slope_ratio` (A ÷ B) | **≤ 0.75** | A must cut error compounding by ≥25% to justify generative dynamics. |
| `error_growth_gap_over_seed_sd` | **≥ 2.0** | Below this the gap is seed noise. |
| `n_seeds` | **≥ 3** | |
| `candidate_diversity_ratio` (A ÷ B) | **≥ 1.10** | The second claimed benefit of distributional dynamics. |

**Cost override.** If A's sampling cost exceeds **5×** B's *and* the accuracy gain is **< 10%**,
**B is declared the better architecture** regardless of the thresholds above. Measured on
wall-clock per rollout, not FLOPs. Step 4.1 already requires `few_step_fidelity ≥ 0.95`, so
A is only eligible for this comparison with few-step sampling working.

**If missed:** report B as sufficient and simplify the architecture. This is a legitimate,
publishable outcome — Step 0.1 found the flow-matching code already exists, so adopting A is
not a sunk cost that needs defending.

---

## H3 — policy classes, and whether calibration explains the ranking

**Step 6.2. Gate: no.**

H3 as stated in the proposal is deliberately weak: *no policy class will dominate when
uncertainty is miscalibrated*. It is a test that can come out either way.

| Condition | Threshold | Grounding |
|---|---|---|
| `policy_gap_over_seed_sd` | **≥ 2.0** to call any difference real | |
| `n_seeds` | **≥ 5** | Low-data regime is high-variance. |
| `spearman_calibration_vs_policy_rank` | **≥ 0.5** to support the stated mechanism | |
| `eta_zero_reported` | **== 1** | The η = 0 ablation is mandatory, not optional. |

**Expected outcome is explicitly allowed to be negative.** Champion et al. found an
expected-free-energy agent collapsing onto a single action while the reward-maximising variant
of the same architecture explored successfully. **If PPO with an entropy bonus matches or beats
Active Inference, that is the reported result.** No re-tuning of η to rescue it after seeing
the outcome.

**If missed:** report no dominance. The world model, not the policy, is the thesis.

---

## H4 — multi-step planning beats the strongest baseline

**Step 6.3. Gate: yes.** The project's central claim.

**This hypothesis was reframed on 2026-10-27, before any model existed**, because Step 0.5
measured greedy-with-restarts solving 4 of 5 landscapes outright. Stated as "peaks greedy
cannot reach", H4 would have been false on three landscapes before training began. It is now
stated **per oracle call**, which is also the question a real engineering campaign asks.

| Condition | Threshold | Grounding |
|---|---|---|
| `optimum_hit_rate_margin_over_best_baseline` at B=100, on **TEV** | **> 0.10** | |
| `best_fitness_margin_over_best_baseline` at B=100, on TEV | **> 0.05** (fraction of max) | Hit rate alone is brittle on a single optimum. |
| `correlation_with_additive` | **≤ 0.95** | **Falsifies H4 regardless of absolute performance.** A model that correlates this closely with the null is the null. |
| `n_seeds` | **≥ 5** | |
| `margin_on_negative_controls` (ParD2, ParD3) | **≤ 0.05** | **A planner that also wins on the near-additive controls is suspect**, not impressive — the likely explanation is reward-model exploitation, not epistatic reasoning. |

**Budget sweep.** Report margin at B ∈ {30, 100, 300}. Greedy needs ≈30 true evaluations to
solve TrpB4, so a method that only wins at very large budgets has not shown what H4 claims.

**Secondary landscapes:** TrpB4 and GB1, reported but not decisive — greedy already solves
both at 5 restarts.

**If missed:** H4 is reported as falsified. Per `RESEARCH_PLAN.md` Step 8.1 this is the
"accurate latent dynamics, but planning gains are explained by additivity" paper, which given
the Visani and Wittmann critiques is a genuine contribution. The trajectory benchmark
(Contribution 2) stands in every branch.

---

## Step 1.1 — the precondition gate

Step 1.1 asks whether there is anything to find at all. Its thresholds are **existential, not
universal**: the project needs *at least one* landscape with headroom, not all of them.

| Condition | Aggregate | Threshold |
|---|---|---|
| `nonadditive_variance_fraction` | **max** | ≥ 0.15 — at least one landscape is non-additive |
| `greedy_optimum_hit_rate` (5 restarts, true oracle) | **min** | ≤ 0.8 — at least one landscape where greedy fails |

Measured already in Step 0.5: TEV satisfies both (0.952 non-additive, greedy 0/5). The gate is
expected to pass on TEV alone, and that expectation is recorded here rather than discovered.

**Outcome (2026-11-26): GO.** `nonadditive_variance_fraction` max 0.972, `greedy_optimum_hit_rate`
min 0.00 — both pass. The expectation above was half right: TEV did satisfy both conditions, but
its 0.952 was read noise rather than epistasis, and the gate's registered metric turned out to be
negatively rank-correlated with real epistasis. The substantive answer comes from elsewhere —
greedy solves 91% of 3-site HIS3 hypercubes and 24% of 9-site ones. See `diagnostics/epistasis_audit.md`.

**Read the dead fraction before the R².** GB1 is 92% dead, so much of its apparent
non-additivity is a floored distribution. Any non-additive figure quoted without its dead
fraction is inadmissible.

---

## Standing rules

1. **Every epistasis or planning claim reports the additive null**, its margin, and the
   model–null correlation. `report_additive_comparison()` emits all three; it is not optional.
2. **No headline number from a single seed.** ProteinJEPA's gains failed to replicate across
   seeds (p = 0.059); single-seed results are not evidence.
3. **No headline number from a dirty working tree.** The tracker flags these.
4. **Uncertainty calibration is a primary result**, reported alongside accuracy.
5. **No biological claim rests on a simulated label** (SLIP, FoldX, pseudo-labels).
6. **The `benchmark` instance never produces a Phase 6 result** (Step 0.3 firewall).
7. **No wild-type-anchored figure is quoted from an unverified wild type.** `Landscape`
   infers it from the modal residue per site unless told otherwise, which on a
   combinatorially complete landscape is close to arbitrary and in practice returns a
   dead variant. Check `wild_type_source`. The tell is `frac_above_wild_type`: it is
   0.4-2.4% on the three verified landscapes and 34-97% on the unverified ones, and a
   functional wild type is not beaten by most of its own neighbourhood.
8. **No non-additive figure is quoted without its dead fraction and its reliability ceiling.**
   Step 1.1 found all three of noise, floor censoring and codon redundancy masquerading as
   epistasis. The out-of-fold pairwise increment is the figure that separates them.
9. **Every baseline reports its oracle cost** in distinct evaluations, in the same currency as
   the budget the method under test is held to.

---

## Phase 1 gate (2026-11-27): PROCEED

All four diagnostics complete; `diagnostics/phase1_gate.md` reconciles them against this
document. Both Step 1.1 thresholds passed and **no threshold was edited in Phase 1**.

One decision that is *not* an amendment, recorded here so it is not mistaken for one later:
**SaProt 650M remains the default, but is run without its 3Di structure channel.**
Feeding it real predicted 3Di drops its correlation with |ddG| from **+0.459 to +0.304**,
because ESMFold reports a confident folded structure even at ddG ≤ −2 and the tokens then
assert "still folded" for destabilised proteins.

*An intermediate version of this note said the default moved to ESM-2. That was withdrawn
on 2026-11-27: it compared ESM-2's +0.445 against SaProt's +0.304 — ESM-2's only
configuration against SaProt's worst — when SaProt-without-3Di was already ahead at +0.459.
Step 2.1's trained stability head settles it: pooled Spearman **+0.337 for SaProt against
+0.209 for ESM-2**, per-protein median +0.753 against +0.598. ESM-2 stays the comparator;
the question is still closed on H1 at Step 2.2.*

---

## Phase 2 gate (2026-11-28): H1 PASSES, Phase 3 UNBLOCKED — superseding the entry below

**H1's four conditions all pass on the completed reward model, and no threshold was
edited to get there.** What changed between the FAIL below and this is that two
experiments *already registered under Step 2.4* were run for the first time: `msa_zeroshot`
had never been run at all, and `mpnn_site_features` had been run only as a scalar mean
term rather than as the site-comparing kernel Kermut's ablation measures. The FAIL was a
verdict on a reproduction missing two of the published model's parts.

| condition | threshold | measured | |
|---|---|---:|---|
| `spearman_mean` | ≥ 0.55 | **+0.574** | PASS |
| `margin_over_additive_null` | > 0.05 | +0.250 | PASS |
| `frac_assays_beating_null` | ≥ 0.70 | 0.909 | PASS |
| `spearman_mean_vs_frozen_regression` | > 0 | +0.273 | PASS |

Measured on `gp_structure_kernel` — Kermut eq. 4 as published, alignment-based prior mean
— over the 11 `benchmark` assays at split seed 0. Full account: `diagnostics/finetune_scoping.md` §9.

**Reported against our own interest, as the rest of this phase has been:**

1. **Step 2.5's `structure_kernel_margin` FAILS**, at **+0.0494** against its registered
   > 0.05. It passes on within-order skill (+0.0658), which is the depth-free component,
   but the registered metric is the total and the total misses by 0.0006. Recorded as a
   fail. The structure kernel is therefore *not* established as worth its threshold; the
   prior swap (+0.096) is what carries this result.
2. **Step 2.4's `spearman_mean_gp` remains a FAIL** at +0.525. It was registered against
   Kermut-*sequence*, which is Kermut with its largest component removed, and published
   Kermut-sequence sits below published Kermut by that same ablation. Both readings stand;
   neither was retired.
3. **The assay-list difficulty offset was NOT used.** Six published methods score 0.12 …
   0.27 lower on these eleven assays than on the other 206 (`published_bar_check`), so
   0.55 was mis-calibrated for this list. H1 clears 0.55 **unadjusted** and the offset
   contributes nothing to the verdict. It is recorded because the same measurement would
   have been owed had the result gone the other way.
4. **The model now depends on a third-party score file.** `f0` is read from ProteinGym's
   published archive rather than computed here. Kermut does the same and the provenance is
   checksummed in `DATA_REGISTER.md`, but it is a real reproducibility surface. No label
   leakage: these predictors are unsupervised with respect to the DMS measurements.
5. **The structures are not the published ones.** ESMFold rather than the AlphaFold2
   structures Kermut used, and ProteinMPNN run with `--unconditional_probs_only` rather
   than ten averaged decodings. Either could account for the 0.0006.

**Phase 3 is unblocked.** The reward model that unblocks it is `gp_structure_kernel` with
the alignment-based prior, not the 266k head H1 was first read against and not the
Step 2.4 GP.

---

## Decisions on the three open amendments (2026-11-28)

Three amendments were left open with their evidence rather than taken. All three are now
decided. **Two are declined and one is taken, and the one taken is made harder than the
number already in hand, not easier.**

### 1. DECLINED — `spearman_mean_gp` keeps reading `gp_zeroshot_mean`. It stays a FAIL.

| configuration | what it is | `spearman_mean` | vs 0.55 |
|---|---|---:|---|
| `gp_zeroshot_mean` | Kermut-*sequence* as published: RBF on pooled embeddings + affine zero-shot mean | **+0.525** | **FAIL — the registered reading** |
| `gp_composite_kernel` | π·k_subs + (1−π)·k_seq, a **substitution-one-hot stand-in** written when this project had no ProteinMPNN | +0.559 | would PASS |
| `gp_structure_kernel` | Kermut eq. 4 proper, π·k_struct + (1−π)·k_seq | +0.574 | passes; H1's reading |

Re-reading `spearman_mean_gp` on `gp_composite_kernel` would flip a FAIL to a PASS. It is
declined for two independent reasons, either of which is sufficient:

1. **It is not what the metric was registered against.** `plan.yaml` Step 2.4 carries the
   comment *"Kermut-sequence (no structure kernel) is the published configuration being
   reproduced; it reports 0.614 at n=128 on multi-mutants"*, and `scripts/gp_reward.py`
   fixes the referent in code: *"`gp_zeroshot_mean` is Kermut-sequence as published — no
   order term, because Kermut has none — so it is the one the thresholds are read on."*
2. **The reading was already settled while it was costless.** The superseded 2026-11-27
   gate below records it explicitly — *"`spearman_mean_gp` is read on `gp_zeroshot_mean`
   (+0.428) … not on the better composite kernel (+0.479). Both fail 0.55"* — at a time
   when both configurations failed and the choice changed no verdict. Changing it now, when
   it decides a FAIL, is the move the pre-registration exists to prevent.

There is a real argument on the other side and it is recorded rather than used:
`gp_composite_kernel` also has no structure kernel, so "Kermut-sequence" is not a
self-evidently unique description. It fails anyway, because that configuration's own
docstring calls its substitution one-hot *"standing in for the structure kernel this
project has no ProteinMPNN for yet"* — a placeholder for a component that now exists in
`gp_structure_kernel`. Promoting a superseded surrogate to the registered referent on the
run where it happens to clear the bar is not a defensible reading.

**Net effect: Step 2.4's `spearman_mean_gp` is a FAIL at +0.525 and stays one.** H1 is
unaffected; it is read on `gp_structure_kernel` under the amendment logged below, which was
argued from Kermut's published full-model ablation and not from our scores.

### 2. DECLINED — 0.55 is not adjusted for this assay list.

`published_bar_check` measures six published methods scoring 0.12 … 0.27 lower on our
eleven `benchmark` assays than on ProteinGym's other 206, mean offset −0.174. That is
sufficient to argue the bar was calibrated on an easier list.

**It is not cashed in.** H1 clears 0.55 **unadjusted** at +0.574, so adjusting the bar
would change no verdict while permanently weakening every number this project reports
against the literature. An offset measured and then not spent is evidence; the same offset
spent to move a threshold is an excuse. It stays in the record for the reason it was taken:
the measurement was owed either way, and had H1 landed at +0.52 this paragraph would have
had to be written with the opposite conclusion and defended.

### 3. TAKEN, with a harder threshold than the one in hand — Step 3.2's collapse gate.

See the Phase 3 gate section below. In one line: the registered
`latent_effective_rank_ratio >= 0.5` is **arithmetically unreachable** on single-protein
variant data, the replacement is registered here **before** the run that will be read
against it, and its threshold is set at **0.7 mean / 0.5 min** rather than the 0.5 that the
already-measured 0.55 would have passed.

---

## Phase 3 gate (2026-11-28): Step 3.2 as registered FAILS, and the metric is replaced

**The registered reading, recorded as a fail:** `latent_effective_rank_ratio` **+0.022**
against `>= 0.5`. `plan.yaml` Step 3.2 names the metric without naming a denominator;
`biodreamer/world_model/collapse.py` fixed it as a fraction of `d_model`, which is the
standard reading in the collapse literature, and that is the reading taken. The ambiguity is
noted but **not** exploited.

**Why the remedy ladder was not applied.** The three registered remedies — a masked-token
loss, an EMA target, AC-MTM — all treat *training* pathologies. The input was measured
first, and the ceiling is on the input side:

| | effective rank | of |
|---|---:|---:|
| frozen encoder states, `PHOT_CHLRE` | **6.6** | 1280 |
| frozen encoder states, `CAPSD_AAV2S` | 14.8 | 1280 |
| frozen encoder states, `GFP_AEQVI` | 21.8 | 1280 |
| world-model latent, `PHOT_CHLRE` | 7.3 | 256 |

Every variant of one protein is a near-identical sequence, so the frozen encoder places a
whole assay in a thin shell around the wild type. A latent cannot span more directions than
its input contains, so `>= 0.5 * d_model` is unreachable here **by any model**, for reasons
unrelated to training. No remedy adds information the input does not carry.

**The strongest objection to that argument was tested and does not rescue the gate.** The
numbers above are pooled states, and pooling is itself a rank-destroying operation — so the
per-residue state Step 3.1 registers might not share the ceiling. Measured on all eleven
cached assays (`scripts/state_rank_ceiling.py`, no new encoding required):

| state | effective rank, of 1280 |
|---|---|
| pooled | 6.0 … 37.3 |
| **per-residue rows** | **26.1 … 69.5** |
| gain from going per-residue | 1.8× … 8.2× |
| **needed to clear the registered floor** | **640** |

Per-residue raises the ceiling about threefold and leaves it roughly ninefold short. The
floor is therefore unreachable on the registered state format too, and the amendment below
is grounded on both formats rather than on the pooled stand-in alone.

**Replacement metric, registered now, before the run it will be read against.**

| metric | op | value | hypothesis |
|---|---|---|---|
| `rank_preserved_vs_input` (mean over assays) | `>=` | **0.7** | no-collapse |
| `rank_preserved_vs_input` (min over assays) | `>=` | **0.5** | no-collapse |

`rank_preserved_vs_input` = latent effective rank ÷ input effective rank: does the adapter
keep the variation its input actually has.

**The threshold is deliberately above the value already measured.** The mean on the pooled
pipeline-validation run is **0.55**, which the originally-proposed `>= 0.5` would have
passed by 0.05 — and a gate cleared that narrowly, by a mean that one assay carries, is not
a gate. The bar is instead set from what a working adapter was *observed* to do:
`PHOT_CHLRE`, the one assay with ample transitions, preserves **1.10** of its input rank.
Full preservation is therefore achievable on this architecture and this encoder, and 0.7
mean / 0.5 min is the weakest bar consistent with that demonstration. **On the numbers in
hand this replacement gate FAILS** (mean 0.55 < 0.7, min 0.22 < 0.5). It is registered in
that state on purpose.

**Two conditions on how it is read**, both registered here rather than chosen afterwards:

1. It is read on the **per-residue** state Step 3.1 registers, not on the pooled state.
   The pooled run is a pipeline validation (`results/world_model_B.md`).
2. It is read **after** the transition cache-coverage gap is closed. Rank preservation on
   the pooled run tracks transition count — `PHOT` 1.10 at 60,000, `CAPSD` 0.34 at 20,142,
   `GFP` 0.22 at 3,769, alongside inverse-dynamics accuracy 1.000 / 0.726 / 0.271 — and
   those counts are an artefact of a cache built for the H1 split, not a property of the
   assays. Reading a collapse gate on starved assays measures starvation.

If the gate still fails once both conditions are met, the diagnosis is data volume and the
remedy is more transitions, which is a data fix and not a threshold fix. The registered
remedy ladder is applied only if preservation fails *with* adequate transitions, which is
the condition under which it would be the right tool.

---

## Phase 2 gate (2026-11-27): H1 FAILED, Phase 3 BLOCKED — superseded, kept for the record

`RESEARCH_PLAN.md`'s Phase 2 gate carries the full statement. Recorded here because the
pre-registration is what the verdict is read against.

**No threshold was edited in Phase 2.** H1's four conditions are unchanged and were re-read
against the replacement reward model with the thresholds taken from `plan.yaml` rather than
restated. `spearman_mean` **+0.479 against 0.55** is the failing condition; the other three
pass.

**Two conditions were reported as failing where a defensible alternative would have passed,
and both are recorded rather than taken.**

1. `gp_margin_over_ridge` is **+0.038 (FAIL)** with the registered SaProt zero-shot and
   **+0.054 (PASS)** with ESM-2's. SaProt is the registered default, so the answer is FAIL.
2. `spearman_mean_gp` is read on `gp_zeroshot_mean` (+0.428), the configuration it was
   registered against, not on the better composite kernel (+0.479). Both fail 0.55.

**An amendment this phase earned but did not take.** A backbone does two separable jobs
here: it supplies the **embeddings** the kernel runs on, and it supplies **`f0`**, the
zero-shot prior mean. Measured as a 2x2 on both protocols (`diagnostics/finetune_scoping.md`
§7.1c), only one of them favours ESM-2:

- **`f0`: ESM-2, consistently.** Ahead in every cell of both protocols — +0.010 … +0.016 on
  H1's, +0.020 at n = 128 on the literature's — and ahead standalone as a zero-shot ranker
  (+0.249 against +0.204, within-order +0.164 against +0.137). This is a real amendment.
- **Embeddings: not supported.** +0.019 at n = 128 on the literature's five datasets but
  **−0.005** on H1's eleven. The protocols disagree, so no change is justified.

*An earlier version of this paragraph claimed three measurements supported changing the
backbone outright. Two of the three varied only `f0` and the third varied both at once; the
claim is withdrawn and the corrected version is the one above.* The default was fixed above
on a **stability** measurement, which remains the right reason to revisit `f0`. It was not
changed tonight, because the only reason to change it tonight would have been that it moves
a threshold.

**What the phase can and cannot claim.** The implementation is validated: on the
literature's own datasets and protocol the Kermut-sequence reproduction scores +0.631 at
n = 128 against a published +0.614 with SaProt, and +0.663 with ESM-2. The assay list is
harder than the literature's by about 0.06 (the 3 shared assays score +0.522, the 8 others
+0.463). After the registered `GCN4_YEAST` exclusion the remaining ten reach +0.510. None
of those rescues 0.55.

---

## Step 3.2 remedy ladder — entered 2026-11-28, with the selection rule fixed first

The amended gate `rank_preserved_vs_input >= 0.7 mean / 0.5 min` is read on the
per-residue state with the coverage gap closed. On `D7PM05_CLYGR` — 20,513 transitions,
**100% of formable transitions retained** — it reads **≈0.15**. The starvation explanation
is therefore unavailable, and by the condition written into the amendment ("if the gate
fails *with* adequate transitions, the remedy ladder is the right tool") the ladder is
entered.

**A scaling bug was found and fixed first, and is reported rather than absorbed.** The
per-residue port summed the dynamics loss over `L x d_model` where the pooled model sums
over `d_model`, making that term L times heavier than every other loss — 235x on D7PM05.
The cheapest way to minimise a dominating dynamics loss is to make its target constant, so
the model collapsed the latent deliberately. Measured `rank_preserved_vs_input`:

| | D7PM05 |
|---|---:|
| mis-scaled (summed over `L x d_model`) | **0.025** |
| corrected (summed over `d_model`, per row) | **≈0.15** |

The corrected number is the one the ladder is entered against. The bug was diagnosed from
the pooled model's convention, not from which version scored better, and the mis-scaled run
is kept in the record.

**Selection rule, fixed before the arms were read.**

1. The ladder is applied **in its registered order**. Remedy 1 is *"an explicit
   masked-token loss at the mutated site"*.
2. Two arms are run: **`mutated`**, which is the ladder's own wording, and **`all`**, an
   MLM-style anchor over every residue. **`mutated` is the primary.** `all` is only
   considered if `mutated` fails, and if it is adopted it is recorded as a *strengthening*
   of remedy 1 — a deviation from the registered wording — not as remedy 1.
3. **All arms are reported whatever they show**, including the baseline with no token loss.
4. A remedy is adopted only if it clears **both** gate conditions. Clearing the mean while
   failing the min is a fail.
5. If remedy 1 fails, remedy 2 (EMA target) follows, then remedy 3 (AC-MTM). The gate is
   not re-read with a different threshold at any point.

**`--sigreg`'s weight is not a rung, and the sweep that will be run is selected on
prediction quality, not on the gate.** SIGReg is the registered anti-collapse mechanism and
its weight was never registered at a value, so raising it until the gate passes would be
threshold-shopping wearing a hyperparameter's clothes. It stays at **1.0 for every rung of
the ladder**.

A sweep is still owed, because the obvious question about a failing anti-collapse gate is
whether the only anti-collapse term was simply under-weighted — and at weight 1.0 the
SIGReg statistic sits at 0.1-0.3, where a unit test puts 0.0006 for isotropic and 0.405 for
total collapse. Leaving that unmeasured would be a hole. **The rule, fixed before the
sweep is read:**

- weights **{1, 3, 10, 30, 100}**, on `D7PM05_CLYGR`, everything else held at the
  ladder's settings;
- **selection is on one-step accuracy, not on rank**: take the *largest* weight whose
  `one_step_vs_identity` is within **20%** of the weight-1.0 baseline's. A regulariser that
  buys rank by destroying the prediction has bought nothing, and this rule cannot be
  satisfied by collapsing toward noise;
- the **whole sweep is reported**, including weights that clear the gate but fail the
  accuracy condition;
- if the selected weight clears the gate, that is an **amendment for the project owner**
  with the sweep attached — not a quiet adjustment, and not a pass claimed in passing.

**Two diagnostics that motivate entering the ladder.** On the corrected baseline,
inverse-dynamics position accuracy is **1.000 from epoch 1** and the reward MSE sits at
**0.98** against a standardised target — the anchor task is free and the reward term is
learning nothing. The objective therefore demands roughly twenty directions of a latent
whose input carries 57-69.

> ~~Remedy 1 is the rung that changes that: `L x 20` residue identities cannot be
> reconstructed from a low-rank latent.~~
>
> **Withdrawn 2026-11-28, before the arms were read to completion, because the reasoning
> is wrong.** The token head is a single `Linear(d_model, 20)` **shared across rows**, so
> each row only has to encode *its own* residue identity. That costs about twenty
> directions in total, not `L x 20`. The argument confused a per-row task repeated `L`
> times with an `L`-way joint task, and nothing in the implementation ever demanded the
> latter.
>
> The measurement agrees and was decisive rather than the argument: the token loss starts
> at **0.19** — already far below `ln(20) = 3.0` at initialisation — and reaches
> **0.0000 by epoch 1** in both arms. It is free, for the same reason the inverse anchor
> is free: Step 1.4 measured that the frozen encoder's per-residue states already recover
> residue identity and position at 0.999 top-1, so *any* readout of what is already in a
> row is solved immediately and supplies no sustained gradient.

**The generalisation this forces, recorded because it predicts the rest of the ladder.**
No auxiliary *reconstruction* task can hold this representation up, because every property
such a task could ask for is already linearly present in the frozen input. Only a rung that
changes what the **dynamics loss** can do to the target is capable of helping — which is
remedy 2, the EMA target, and this is the ladder's own next rung rather than a reordering.

---

## Step 3.2 — the ladder is exhausted and the gate FAILS (2026-11-28)

All three registered remedies were run in their registered order on `D7PM05_CLYGR`
(20,513 transitions, 100% retained, 20 epochs, seed 0, nothing else varied). The
selection rule above was fixed before any arm was read.

| arm | rung | `rank_preserved_vs_input` | one-step ÷ identity |
|---|---|---:|---:|
| registered architecture | — | 0.117 | 0.017 |
| masked token, mutated site | **remedy 1 (primary)** | 0.050 | 0.013 |
| masked token, all residues | remedy 1, strengthened | 0.047 | 0.043 |
| EMA target | **remedy 2** | 0.132 | 0.028 |
| action-contrastive | **remedy 3** | 0.022 | 0.992 |
| latent LayerNorm | *deviation, not a rung* | 0.237 | 0.053 |
| contrastive + LayerNorm | remedy 3 + deviation | 0.250 | 0.822 |

**Verdict: FAIL.** Required 0.7 mean and 0.5 min. The best registered rung reaches 0.132
and the best configuration of any kind reaches 0.250.

**Reported against our own interest:**

1. **Remedy 1, the ladder's first rung, made the representation worse** — 0.050 against
   the baseline's 0.117 — and its stated rationale was mine and was wrong (withdrawn in
   place above).
2. **Remedy 3 alone is a catastrophic failure**: its loss sits at 3.47 where `log(32) =
   3.466` is the value for telling no action from any other, and one-step accuracy ends at
   0.992 — no better than predicting that nothing changed.
3. **The one change that helped most is not on the ladder.** A LayerNorm on the latent
   doubles rank preservation. It is a deviation from the registered architecture, it is
   reported as one, and it still fails.
4. **Remedy 2 should not be discarded despite failing the gate.** It makes the dynamics
   loss monotone and small (521 → 0.42) where the baseline wanders and, in one of two
   identical runs, diverged to 197 with one-step accuracy degrading to 0.995. That is a
   real result about the registered no-EMA choice even though it is not what the gate asks.
5. **The gate's threshold is itself mis-calibrated**, by my error, in the direction that
   makes this failure easier to reach. See the next section — it is recorded as evidence
   and is **not** used to move the gate.

**What this does and does not establish.** It does not show that no latent world model can
avoid collapse on protein variant data. It shows that *this* architecture, with the
remedies its own pre-registration nominated, does not — and it identifies why the
reconstruction-style rungs could never have worked: every property they ask the latent to
reproduce is already linearly present in the frozen encoder's rows, so they are solved
immediately and stop producing gradient. The one rung that is discriminative rather than
reconstructive (remedy 3) does produce gradient, and trades prediction for it.

**Phase 4 is the registered next architecture.** Whether Phase 3 blocks it, or whether the
threshold is amended on the calibration evidence below, is an owner's decision.

---

## A calibration problem with the 0.7 threshold — found after the failure, NOT acted on

Recorded against our own interest, in the same way Phase 2's assay-difficulty offset was.

**0.7 was calibrated on the pooled run**, where `PHOT_CHLRE` preserved **1.10** of its
input's effective rank. But the pooled input's effective rank is **6.6**. The amended gate
is read on the **per-residue** state, whose input rank is **26–70**. Preserving 70% of
seven directions and preserving 70% of sixty are not the same task, and the second is
strictly harder: the adapter must carry roughly **48** effective directions rather than
roughly **five**.

| | pooled | per-residue |
|---|---:|---:|
| input effective rank (of 1280) | 6.6 … 21.8 | 26.1 … 69.5 |
| directions needed at `preserved ≥ 0.7` | ~5 | ~**48** |
| best achieved | 1.10 (PHOT) | 0.237 (D7PM05, LayerNorm arm) |

So the threshold was transferred across a change of state format that alters what it
demands by roughly an order of magnitude, and I did not notice when registering it.

**This is not being used to move the gate.** Three reasons:

1. It was discovered **after** seeing the failure. That is exactly the situation the
   pre-registration exists to constrain, and "the bar turned out to be harder than I meant"
   is what every post-hoc relaxation sounds like.
2. The threshold was registered *before* the run with its reasoning attached, and that
   reasoning is now visibly wrong. The right repair is an **owner's amendment with this
   evidence**, not a quiet re-derivation by the person whose result it rescues.
3. Nothing measured is close even on a generous reading. The best per-residue value is
   0.237 and the best single epoch is 0.505, so a bar re-derived honestly from the
   per-residue ceiling would have to land below 0.25 to produce a pass — which is lower
   than the 0.5 I rejected as too weak when the number in hand was 0.55.

**Step 3.2 is therefore recorded as a FAIL on the per-residue state, after remedies 1 and
2 and after a non-registered LayerNorm deviation.** The calibration argument is evidence
for whoever decides the amendment, not a verdict.

### Confirmed on all seven planning assays (2026-11-29) — and one number moves

The ladder was run on `D7PM05_CLYGR` alone. The full run trains and evaluates both
configurations on the same uncapped cache across the whole `planning` instance
(`GCN4_YEAST` skipped at 144 transitions; six assays evaluated).

| | mean preserved | min | one-step ÷ identity |
|---|---:|---:|---:|
| chosen (`--latent-norm`) | **0.354** | 0.279 | 0.089 |
| registered baseline | 0.077 | 0.015 | 0.219 |
| **required** | **0.70** | **0.50** | — |

**The FAIL stands**, and no assay clears even the minimum. But the number recorded above
from the ladder — 0.237 — was the *worst* assay. Across six the configuration averages
**0.354** and CAPSD reaches 0.444. This is recorded because it cuts against the
calibration argument I made in my own favour: a bar re-derived from the per-residue
ceiling would now need to land below 0.36, not below 0.25, to produce a pass. The
conclusion that such a bar would be lower than the 0.5 I rejected as too weak is unchanged.

**What the multi-assay run adds that the ladder could not see.** The registered baseline
does not merely score lower — it fails to train on four of six assays:

| assay | baseline latent rank | input rank | baseline reward head |
|---|---:|---:|---|
| CAPSD | **1.0** | 66.4 | constant; latent diverges to ~1e12 |
| GFP | 5.3 | 58.6 | constant (MAE 1e-10, corr 0.000) |
| Q6WV12 | 3.3 | 53.8 | constant (MAE exactly 0.0) |
| Q8WTC7 | **1.5** | 56.8 | constant (MAE exactly 0.0) |
| D7PM05 | 9.2 | 60.2 | working (corr 0.994) |
| PHOT | 10.6 | 90.2 | working (corr 0.980) |

The reward head is trained jointly with an MSE to the measured label, so a constant output
means that term was abandoned. This changes the standing of the LayerNorm deviation: it is
not a tuning improvement but the difference between a model that trains and one that does
not, on two thirds of the planning instance. **It is still a deviation and still does not
pass the gate**, and it remains the owner's call whether to amend the architecture.

**The counter-evidence, stated plainly.** On the four assays where the baseline collapses
it also records a *lower* one-step error — which is what a near-constant latent should do,
since it is trivially easy to step forward. But on D7PM05 the baseline reaches 0.009
against the chosen configuration's 0.083 *with a working reward head*. That is a genuine
nine-fold advantage on the one assay where both train stably, and it is the real cost of
the LayerNorm, not an artefact.

---

## Amendments

Any change after Phase 1 begins is logged here with its date and reason. The original
threshold stays visible.

| Date | What | From | To | Reason |
|---|---|---|---|---|
| 2026-11-28 | **Step 3.2's collapse gate** | `latent_effective_rank_ratio >= 0.5`, a fraction of `d_model` | **`rank_preserved_vs_input >= 0.7` mean and `>= 0.5` min**, read on the per-residue state after the coverage gap is closed | The registered floor is arithmetically unreachable, not merely unmet: the FROZEN encoder's own states have effective rank 6.6-21.8 of 1280, because every variant of one protein is a near-identical sequence. No adapter spans more directions than its input has, so no model and no remedy could pass it on single-protein variant data. The objection that POOLING caused this was tested: the per-residue rows Step 3.1 registers reach only 26-70 of 1280, about 3x the pooled ceiling and still ~9x short of the required 640, so the floor is unreachable on the registered state format as well. The registered reading is recorded as a FAIL at +0.022 and kept. The replacement threshold is set ABOVE the 0.55 already measured -- 0.5 would have passed -- and is calibrated on `PHOT_CHLRE` preserving 1.10, which shows full preservation is achievable here. It FAILS on the numbers in hand and is registered that way |
| 2026-11-28 | *(declined)* **`spearman_mean_gp`'s configuration** | `gp_zeroshot_mean`, +0.525 FAIL | *no change* -- `gp_composite_kernel` at +0.559 would have PASSED | Declined. `plan.yaml` 2.4 and `scripts/gp_reward.py` both name Kermut-*sequence* / `gp_zeroshot_mean` as the referent, and the superseded 2026-11-27 gate settled the reading while BOTH configurations failed and the choice was costless. `gp_composite_kernel`'s substitution one-hot is its own docstring's stand-in for the structure kernel that now exists. Recorded because the rejected reading is the one that would have helped |
| 2026-11-28 | *(declined)* **H1's 0.55 bar for this assay list** | ≥ 0.55 | *no change* -- a −0.174 published offset would have justified lowering it | Declined. H1 clears 0.55 unadjusted at +0.574, so the adjustment changes no verdict while permanently weakening every comparison this project reports. The offset stays as evidence; it is not spent |
| 2026-11-28 | **`f0`, the zero-shot prior mean** | SaProt masked marginals (single-sequence) | **MSA Transformer ensemble** (alignment-based), read from ProteinGym's published archive | `msa_zeroshot` was registered under Step 2.4 and never run. On H1's own test set the single-sequence prior scores +0.249/+0.164 (total/within-order) against +0.442/+0.328. The primary was fixed as `msa-transformer` on ProteinGym's published per-assay table **before** the GP runs finished, not on our test set; all four candidates are reported. Disclosure: the five candidates had already been scored on H1's test set when the choice was made, so it was not blind |
| 2026-11-28 | **Reward model for the H1 gate** | GP, RBF on pooled embeddings + affine zero-shot mean (Kermut-*sequence*) | **GP, Kermut eq. 4**: π·k_struct + (1−π)·k_seq with the ProteinMPNN site kernel | `mpnn_site_features` was registered under Step 2.4 and run only as a scalar mean term, which is not the component Kermut ablates. H1's 0.55 was grounded on published **full**-model scores (Kermut 0.62, Cerebra 0.65), so reading it against a configuration with that model's largest component removed was the mismatch. Step 2.4's `spearman_mean_gp` keeps its original Kermut-sequence definition and keeps its FAIL |
| 2026-11-26 | **TEV data rule** | full landscape | **depth-filtered**, reads ≥ median (209) | Step 1.1: TEV's reliability ceiling is R² ≤ 0.668. At full depth its out-of-fold pairwise increment is +0.030; filtered it is +0.257. The full-depth figure measures read noise |
| 2026-11-26 | **TEV's justification as primary** | "additive signal absent, null Spearman −0.005" | "total greedy failure with structured epistasis present" | The registered reason was a noise artifact. TEV stays primary; the stated ground for it was wrong |
| 2026-11-26 | **DHFR** | candidate landscape | **third negative control**, protein level only | Step 1.1: at protein level DHFR is 78% additive (cv1 0.784) and greedy solves it 0.9. Its nucleotide-level epistasis is a noise-averaging artifact of 16 synonymous codons per protein |
| 2026-11-26 | **Landscape set** | all 16 SSMuLA landscapes | **T7, TrpB3A/B/C/F/H dropped** | Out-of-fold pairwise increment ≤ 0.043. A method cannot be shown to use epistasis on a landscape whose epistasis is not measurable |
| 2026-11-26 | **Reporting metric for epistasis** | `1 − additive R²` (full fit) | out-of-fold pairwise increment | `1 − additive R²` is rank-correlated with real epistasis at ρ = −0.49 (p = 0.052, n = 16). **Gate thresholds are unchanged**; this governs reporting and landscape selection only |
| 2026-11-26 | **Single-restart greedy's hit rate** | 0 of 5 landscapes | **0 of 3 verified** | Corrected twice in one day. First to "2 of 5", from a max_steps=5 versus 20 discrepancy. Then again, because that recount still used `Landscape`'s inferred wild type, which is the modal residue per site and is a **dead variant** on every combinatorially complete landscape. From the verified wild type, single-restart greedy finds the optimum on 0 of GB1, TEV, TrpB4. The registered figure was right in substance; both the original and the first correction were measured wrongly |
| 2026-11-26 | **5-restart greedy's hit rate** | 4 of 5 landscapes | **0 of 3 verified reaches 0.8** | Same cause. From the verified wild type: GB1 0.7, TrpB4 0.4, TEV 0.0 over 10 seeds. At 100 restarts GB1 and TrpB4 reach 1.0 and TEV 0.6, so H4's per-oracle-budget framing stands and is now better supported -- but "greedy solves 4 of 5 landscapes", the measurement that drove the reframing, was an artifact of walking from a dead variant |
| 2026-11-26 | **Path accessibility of the primary landscapes** | TEV 0.042 | **TEV 0.000, TrpB4 0.000, GB1 0.208** | Same cause. From the verified wild type, no monotone shortest path reaches the global optimum on TEV or TrpB4 at all |
| 2026-11-26 | **Greedy's oracle cost** | unspecified | **counted, and must be reconciled with B** | The registered greedy (5 restarts × 20 steps) costs order 10³ evaluations on a four-site landscape, against a registered budget of B = 100. Blocking requirement on Step 6.3 |

| 2026-11-27 | **Step 2.2's recorded diagnosis** | "the encoder's representation is the ceiling"; next lever is a fine-tune, "materially larger than a $0.70 rental" | **withdrawn**; next lever is a zero-shot prior (new Step 2.4), fine-tune last | Kermut scores 0.62 on this exact protocol with a **frozen, mean-pooled** sequence kernel, so the frozen pooled representation is not what caps the task at 0.409. The diagnosis enumerated only components this model *has* (capacity, loss, normalisation, readout) and so could not detect one it **lacks**: every method above 0.55 here carries a pretrained likelihood as a separate term and this project had never computed one. The costing was wrong too — the relevant fine-tune is 4 min/assay on an H100, and buys **+0.003** at n = 128 and **−0.015** at n = 512. See `diagnostics/finetune_scoping.md` |
| 2026-11-27 | **`vs_literature`'s status** | an unchecked item in Step 2.2 | **a precondition for interpreting H1** | Every published figure is a mean over its own assay list; +0.409 is a mean over ours. The registered 0.55 was set from published means, so an unknown part of the 0.141 shortfall is assay difficulty rather than method quality. Until it is closed, neither a pass nor a fail of H1 is attributable to the method |

**No threshold was edited.** The 2026-11-27 entries withdraw a *conclusion* and re-order the
work; H1's four thresholds are untouched and its FAIL verdict stands. Step 2.4 adds one new
threshold (`zeroshot_feature_margin > 0.05`), registered **before** the measurement was run.

**What a future H1 re-run may and may not claim.** The order ≥ 3 test set has now been read
repeatedly: H1 itself, the positional readout, the zero-shot ranker, the zero-shot feature,
the GP ladder (constant mean / zero-shot mean / + order), the composite kernel, and the
`planning` replication. Each reading costs independence, and the count only goes up.

Three of those are specified by something other than our own results, which is the only
thing that limits the damage: `gp_zeroshot_mean` is **Kermut-sequence as published**, the
composite kernel is **Kermut's own kernel composition (eq. 4)**, and `masked-marginals` is
**ProteinGym's standard rule**. Where a choice could have been made on our numbers, it was
not: the prior-mean backbone is SaProt because this document fixes it as the default, even
though ESM-2's zero-shot scores higher on the order ≥ 3 set, and an ESM-2 run is reported
as a labelled sensitivity rather than promoted.

Nonetheless a later H1 pass would be **weaker evidence than this document originally
intended**, and that is recorded now rather than reconstructed afterwards. The mitigations
are to report per-assay results rather than leaning on the mean, and to treat the
matched-assay literature comparison — which uses *different datasets* and a *different
protocol* — as the load-bearing external check.

**No threshold was edited in Phase 1.** All six Step 1.1 entries correct a measurement error or a definition.
None follows from a model result, because no model exists — these come from the step whose
purpose is to find such errors. They are logged as amendments rather than pre-Phase-1
revisions only because Step 1.1 is itself the first step of Phase 1.

**Pre-Phase-1 revisions**, made while this file was being written and therefore not amendments:

| Date | What | Reason |
|---|---|---|
| 2026-10-27 | H4 reframed from "peaks greedy cannot reach" to a per-oracle-budget margin | Step 0.5 measured greedy-with-restarts solving 4/5 landscapes |
| 2026-10-27 | "Greedy" fixed as 5-restart, not single-step | Single-step finds the optimum on 0/5 landscapes; the restart count decides the comparison |
| 2026-10-27 | Primary landscape TrpB4 → TEV | Only landscape with both absent additive signal and failing greedy |
| 2026-10-27 | Negative-control condition added to H4 | A planner winning on near-additive controls indicates reward exploitation |
| 2026-10-27 | H4 seeds 3 → 5 | Consistency with H3 |
| 2026-10-27 | Step 1.1 aggregates `all` → `max`/`min` | The gate is existential: one landscape with headroom suffices |
