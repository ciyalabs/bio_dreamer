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

## Step 3.2 — the owner's decisions, and an attempt to FIX the failure (2026-11-29)

The owner took both open decisions: adopt the latent LayerNorm into the architecture, and
treat the Step 3.2 FAIL as a problem to solve rather than a result to record, amending the
architecture if that is what it takes. Everything below is registered **before** the run.

### What the failure actually is, measured

`scripts/where_rank_dies.py` pushes real per-residue rows through the trained adapters one
stage at a time. It needs no retraining — it is a question about the map.

| | D7PM05 | GFP | Q6WV12 | CAPSD |
|---|---:|---:|---:|---:|
| **untrained adapter** (random init) | **0.711** | **0.732** | **0.746** | **0.790** |
| trained, `--latent-norm` | 0.228 | 0.243 | 0.288 | 0.414 |
| trained, registered baseline | 0.120 | 0.101 | 0.076 | 0.024 |

**The architecture clears the 0.7 gate at initialisation and training destroys it.** The
rank is lost inside the two `Linear` layers (D7PM05 68.5 → 29.0 at the first); GELU
*restores* it (29.0 → 46.2). Two consequences, one of them against my own earlier record:

1. **The 0.70 threshold is well calibrated, not unreachable.** I previously recorded a
   calibration argument suggesting the bar was set too high for the per-residue state.
   That argument is now **withdrawn**: a random projection of this very data reaches
   0.71–0.79, so 0.70 is almost exactly "do not lose more structure than a random
   projection would". The earlier FAIL stands on its own terms and so does this one.
2. **The gate is one-sided and a useless model passes it.** An untrained adapter scores
   0.75. A rank number alone can be manufactured. The gate needs a companion clause.

### The strengthened gate, registered now

Step 3.2 passes only if **all** of:

- `rank_preserved_vs_input` **mean ≥ 0.70** and **min ≥ 0.50** (unchanged), **and**
- `one_step_vs_identity` **mean ≤ 0.25** and **max ≤ 0.50**.

The second clause is calibrated on numbers already in hand — the `--latent-norm`
configuration measures mean 0.089 and max 0.176 across six assays — so it is set at a
level already achieved and makes the gate **strictly harder** than the one that failed.
It is not reverse-engineered from any new arm: no new arm has been run. The registered
baseline would fail it outright (CAPSD 1.000).

### Arms, and what each is for

All on `D7PM05` and `GFP`, 20 epochs, seed 0, `--latent-norm` throughout.

| arm | what it tests |
|---|---|
| `lnorm` | control — the configuration that failed at 0.279 / 0.313 |
| `orth` | adapter as ONE orthogonally-parametrised `Linear(1280→256)` |
| `recon` | + linear reconstruction of the input row from the latent, weight **1.0** |
| `orth+recon` | both |
| `frozen` | **control, not a candidate** — the registered adapter held at init |

`recon`'s weight is fixed at 1.0 in advance, matching the other unit-scale terms. A
tunable anti-collapse weight can be turned up until a gate passes, and that is not
evidence; the weight is therefore not tuned. The term is reported as `1 - R²`, so
"the latent retains the input" is checkable independently of the rank number.

### Predictions, recorded before the run

From a toy reproduction (rank-20 input, a rank-1 target as the collapse pressure):

- `frozen` **passes the rank clause** (~0.75) and is expected to **fail the one-step
  clause**. That is the point of including it: it is the demonstration that the rank
  clause alone is not a gate.
- `orth` **fails**, at < 0.5. Orthogonality is the obvious fix and the toy says it does
  not work: a semi-orthogonal map that *reduces* dimension still chooses which 256-slice
  to keep, and training aligns its null space with the input's signal. Measured 0.060 in
  the toy against 0.091 for the free adapter — no better.
- `recon` **passes**, ≥ 0.70 with R² ≥ 0.80. Toy: 1.117 preserved at R² 0.959.
- `orth+recon` ≈ `recon`. Toy: 1.075 at R² 0.937.

If `orth` passes or `recon` fails, these predictions were wrong and that is recorded.

### Selection rule, fixed before any arm is read

Among arms passing the **strengthened** gate, take the lowest `one_step_vs_identity`.
Ties within 0.01 go to the arm with fewer deviations from the registered architecture.
**If no arm passes, Step 3.2 stays a FAIL** and nothing is adopted — the fix attempt is
reported as a failed attempt. The winner is then validated on all seven planning assays,
and Steps 3.3/3.4 are re-run on it, because a change that buys rank by destroying the
one-step prediction is not a fix and 3.3/3.4 are where that would show.

### A trap found while building this, worth recording

`torch.nn.utils.parametrizations.orthogonal` defaults to a **Householder** map, and AdamW's
decoupled weight decay corrupts the reflector coordinates: the adapter weight goes to
**exactly zero on the first step** and stays there. Weight decay on an orthogonal weight is
meaningless anyway — all its singular values are 1 — so the fix is to exclude the
parametrisation's coordinates from decay. Left unnoticed this would have produced an arm
that looked like total collapse *caused by the fix meant to prevent it*.
`test_weight_decay_on_parametrisation_coords_destroys_the_weight` pins it.

## The fix arms: NO ARM PASSES, and what they measured instead (2026-11-29)

Five arms, two assays, 20 epochs, run on one A40 in 2 h 51 m. Applying the selection rule
exactly as registered above: **no arm passes the strengthened gate, so Step 3.2 stays a
FAIL and nothing is adopted.** The fix attempt is reported as a failed attempt.

| arm | rank mean | rank min | 1step mean | 1step max | reward loss | verdict |
|---|---:|---:|---:|---:|---:|---|
| `lnorm` (control) | 0.248 | 0.236 | 0.070 | 0.093 | **0.695** | FAIL — rank |
| `recon` | 0.294 | 0.280 | 0.080 | 0.084 | 0.821 | FAIL — rank |
| `orth` | 0.539 | 0.511 | 0.227 | 0.243 | 0.920 | FAIL — rank mean |
| `orth_recon` | 0.611 | 0.580 | 0.252 | 0.285 | 0.929 | FAIL — rank mean, 1step mean |
| `frozen` (control) | **0.748** | 0.745 | 0.435 | 0.460 | 0.849 | FAIL — 1step mean |

### Scoring the predictions: two of three were WRONG

- **`recon` was predicted to pass at >= 0.70. It did not — 0.294.** The prediction came
  from a toy whose target was rank-1, where preserving the subspace and preserving the
  spectrum are the same act. They are not the same on real rows. The decoder reached
  R^2 0.97/0.95, so the latent *does* retain the input's subspace almost perfectly and
  the rank metric still reads 0.29. The toy was not a model of the real failure.
- **`orth` was predicted to fail below 0.5. It came second on rank — 0.539 mean, 0.511
  min** — and it is the only arm satisfying BOTH one-step clauses. The toy's 0.060 did
  not transfer either.
- **`frozen` was predicted to pass rank (~0.75) and fail one-step. Correct** — 0.748 and
  0.435. This was the one prediction that held, and it is the control, not a candidate.

### What the arms did establish: a monotone frontier

Ordered by preserved rank, the one-step error rises monotonically with no exceptions
across five configurations and two assays — 0.248/0.070, 0.294/0.080, 0.539/0.227,
0.611/0.252, 0.748/0.435 — and the reward loss worsens with it, best at the LOWEST rank
(0.695) and worse at every step up. The gate requires rank >= 0.70 with one-step <= 0.25.
That point is above the measured frontier.

This is **not** the withdrawn mis-calibration claim returning by another route, and the
difference matters. What was withdrawn was the claim that **0.70 is unreachable**; that
claim was wrong and stays withdrawn — `frozen` reaches 0.748. What the frontier adds is a
different and independently measured fact: 0.70 **is** reachable, and reaching it costs
6x the one-step error and a worse reward fit. Reachable-but-anticorrelated is a different
objection from unreachable, and it is supported by evidence that did not exist when the
earlier claim was made or withdrawn.

## A probe registered BEFORE it is run, with the condition that would discard it

The frontier raises a question it cannot answer: **is the low-rank latent throwing the
state away, or only reshaping its spectrum?** `rank_preserved_vs_input` is built on
effective rank, `exp(entropy of the normalised eigenspectrum)`, which measures how FLAT a
spectrum is. A linear map can retain every direction and still sharpen the spectrum, and
that would read as collapse. So the metric may be reading the wrong property of the latent.

`scripts/collapse_probe.py` asks the information question directly, with no retraining:

- **`decode_r2`** — held-out R^2 of a LINEAR map from the trained latent back to the
  1280-d input row, on real rows from the positional cache, 70/30 row split. Information
  destroyed by collapse cannot be recovered by any linear map; a sharpened spectrum can.
- **`pc_recovery`** — the fraction of the input's leading principal components (as many
  as its effective rank) recovered at held-out R^2 >= 0.5. This separates the two
  mechanisms: reshaping leaves the profile flat across PCs, information loss makes it
  fall off with PC index.

**Thresholds, fixed now:** `decode_r2 >= 0.80` and `pc_recovery >= 0.80` on every assay,
**and** the existing `one_step_vs_identity` clauses unchanged (mean <= 0.25, max <= 0.50).
0.80 is not tuned to anything measured: the collapse this gate exists to catch is CAPSD's
baseline at latent effective rank 1.0 of input 66.4, which can carry at most one direction
and must land near zero, so any threshold between roughly 0.3 and 0.95 separates it from a
working model. 0.80 is chosen as "most of the variance" and will be reported as measured
even if a configuration lands just under it.

**Mechanistic prediction, recorded before running:** if the collapse is spectral
reshaping, `lnorm`'s per-PC profile is flat and high across the input's leading PCs. If it
is information loss, R^2 falls off with PC index. These are distinguishable and only one
can hold.

**The condition that discards the probe.** This would be the **second** time Step 3.2's
metric is changed after Step 3.2 failed — the first was 2026-11-28, denominator
`d_model` -> input rank. That pattern is exactly how a gate gets defined into passing, so
this replacement does not get accepted on an argument. It is admissible **only if it
FAILS the runs already known to have collapsed**: the registered baseline on CAPSD
(latent effective rank 1.0, diverging to ~1e12) and on GFP, Q6WV12 and Q8WTC7 (constant
reward head). If the probe passes those, it detects nothing, it is discarded, and
**Step 3.2 remains a FAIL under the original metric with no replacement proposed.**
Both outcomes are reported.

---

### Outcome: the probe FAILS its own admissibility condition and is DISCARDED

Run on all 22 checkpoints — the six-assay adopted configuration, the six registered
baselines, and the ten fix arms.

| registered baseline | latent eff. rank | preserved | decode R² | PC recovery | admissible? |
|---|---:|---:|---:|---:|---|
| CAPSD — diverged to ~1e12 | 1.00 | 0.023 | 0.673 | 0.488 | detected |
| Q8WTC7 — constant reward head | **1.47** | 0.027 | **0.892** | **1.000** | **missed** |
| Q6WV12 — constant reward head | 4.6 | 0.076 | 0.883 | 0.967 | **missed** |
| GFP — constant reward head | 6.0 | 0.101 | 0.870 | 1.000 | **missed** |

**Four of the six baselines pass the probe**, and `decode_r2` ranges 0.673–0.979 across
all 22 checkpoints, so it barely discriminates at all. The registered condition is
triggered exactly as written: the probe detects nothing, it is **discarded**, and
**Step 3.2 remains a FAIL under the original metric with no replacement proposed.**

The mechanistic prediction recorded above was also wrong in its framing. It offered two
options — flat profile (reshaping) or falling profile (information loss) — and the real
answer is that *the profile is flat for almost everything, including latents of effective
rank 1.47*, so the test could not have discriminated whatever it returned. That is a flaw
in the instrument, not a finding about the model, and the pre-registered control is what
exposed it.

**The result argues for keeping the registered metric.** Least squares is scale-blind: a
direction holding 1e-6 of the variance is decoded as well as one holding half. Effective
rank weights directions by variance, which is what a downstream head trained on finite
data actually experiences. The metric I set out to replace is the better instrument.
`tests/unit/test_collapse_probe.py` pins this — effective-rank ratio 0.025 decoding at
R² 1.000 — so the negative result survives as a test rather than a paragraph.

## Step 3.2 is FINAL: FAIL. And the Phase 4 decision (2026-11-29)

Three attempts, all recorded as failures: the latent LayerNorm (adopted for a different
reason, does not pass the gate), five architecture arms (none passes), and a metric
replacement (discarded by its own control). Step 3.2 **fails as registered** and the
record is not adjusted to say otherwise.

**Decision: Phase 4 proceeds, carrying the failure explicitly.** This is the owner's call
and the reasoning is stated so it can be overruled:

1. The gate exists to stop a planner being built on a world model whose latent has
   collapsed. It is a **proxy** for that.
2. Steps 3.3 and 3.4 measure the thing itself and pass: one-step latent error 0.04–0.16
   of the identity baseline; the reward's correlation with MEASURED fitness through the
   predicted state equals the correlation through the true state to within 0.015 on every
   assay; nine-step rollout error does not compound (CAPSD 0.218 → 0.230, PHOT 0.042 →
   0.027); PHOT reaches 0.977 with `frac_edges_seen_in_training` = 0.04.
3. The frontier says the proxy is not merely failed but **anti-correlated** with the
   capability it stands in for, across five configurations and two assays.

**The obvious objection, stated rather than avoided:** "the gate failed, so proceed
anyway" is how gates are made meaningless, and three failed attempts to pass it do not
earn a pass. What limits that here is that nothing is being reclassified — Step 3.2 stays
FAIL in `plan.yaml`, in the results, and in any writeup — and the decision is narrow:
Phase 4 may use this world model, while the claim "the latent does not collapse" is
**not** available to the project and must not appear in any conclusion.

**The tripwire.** The specific hazard a low-rank latent creates downstream is reward
exploitation: a planner finding latent states with high predicted reward that do not
correspond to real sequences. H4's negative-control condition is already registered for
exactly this ("a planner winning on near-additive controls indicates reward
exploitation", amended 2026-10-27). It is hereby the designated consequence check for
this decision: **if H4's negative control trips, this Phase 4 decision is what caused it**
and Step 3.2's failure is the first explanation to test.


---

## Phase 4 opened (2026-11-29) — World Model A, and the protocol fixed before any run

Phase 4 proceeds with Step 3.2 carried as a FAIL, per the decision above. Everything in
this section is registered **before** World Model A is trained on any real assay. The
implementation exists and its unit tests pass; no run on a planning assay has happened.

### Design decisions forced during implementation, and why each could have gone otherwise

1. **A is B with exactly one module replaced.** `ResidueWorldModelA` subclasses
   `ResidueWorldModelB`; the adapter, offset bucketing, inverse/reward/token heads,
   SIGReg and the latent LayerNorm are inherited. B's deterministic MLP is *deleted*, not
   left dead, so a checkpoint cannot silently carry it. H2 is a claim about dynamics
   heads, and any other difference would be measured as if it were one.
2. **Both generative arms share one conditioning network** (`VelocityField`). Flow and
   DDPM differ only in training target and sampler. A three-arm comparison whose arms
   also differ in backbone measures backbones.
3. **The generative model is over the RESIDUAL** `Δ = h_next − h`, matching what B
   predicts, and the residual is **standardised** by a running-RMS buffer that ships with
   the checkpoint. Without it an untrained DDPM sampler returned variance 6.6e4, because
   its `x0` estimate divides by `sqrt(abar) ≈ 3e-3` at the noisiest step.
4. **σ_min = 0.02 at the data end.** Flow matching's regression optimum is
   `(x1 − x_τ)/(1 − τ)`, which diverges when the conditional is a point mass. **This
   problem is specific to this project**: B reaches 0.07 one-step error, so
   `p(h_next | h, a)` really is nearly deterministic — the regime where flow matching is
   worst conditioned. Measured on a toy before σ_min: pure flow matching *degraded* from
   0.18 to 0.48 as capacity grew. This is recorded now because it is a reason A may lose
   that has nothing to do with A being a worse idea.
5. **A's dynamics loss is multiplied by `d_model`** to match B's convention of summing the
   dynamics term over the feature axis. Without it the generative head would sit 256×
   lighter than `l_inv`, `l_rew` and `l_sig`, and H2 would be a statement about loss
   weighting.
6. **Gradient clipping is applied to ALL THREE arms** (`--clip-grad 1.0`), though only the
   generative ones need it. Giving a stabiliser to one arm would confound the comparison.
   It is off by default so Phase 3's runs stay reproducible.
7. **K must be a power of two.** The shortcut objective trains dyadic step sizes only, and
   sampling at an untrained step size is rejected rather than silently extrapolated.

### Step 4.1 gate, defined precisely

`few_step_fidelity` = mean cosine similarity between the sampled residual at **K = 4** and
at **K = 128**, *from the same initial noise draw*, over held-out transitions. Gate:
**≥ 0.95**. Same-noise is what makes it a statement about the integrator rather than about
sampling variance.

### How the arms are compared, fixed now because each choice can decide H2

- **Each arm trains its own adapter end-to-end.** The adapter is part of the world model,
  and handing A a representation optimised for deterministic prediction would be a thumb
  on the scale. The consequence is that the arms' latents live in **different spaces**, so
  absolute latent error is NOT comparable across arms.
- **Therefore the cross-arm comparators must be scale-free.**
  `error_growth_slope_ratio` is the least-squares slope of `one_step_vs_identity(k)` over
  k = 1..9 — each arm normalised by *its own* identity baseline, so dimensionless. Added
  as a co-primary: **`reward_corr_vs_measured(k)`**, the correlation between the rolled-out
  state's predicted reward and the **measured** fitness of the true end state. That is in
  the same units for every arm because the ground truth is external to the model.
- **A's point estimate is the mean of 8 samples**, which is what a point-prediction
  comparison against B should use; single-sample is reported alongside. **Cost is measured
  at the same budget** — 8 × K = 32 denoiser passes per step against B's one MLP pass —
  because choosing the sample count would otherwise decide the 5× cost override by itself.
  Diversity and uncertainty metrics use the samples, not the mean.
- **Assays:** `PHOT_CHLRE` primary and `CAPSD_AAV2S` as confirmation if budget allows.
  Step 3.4 established these are the only two graphs dense enough to give chains out to
  k = 9, so they are forced, not chosen.
- **Seeds:** ≥ 3 per arm, as registered for H2.
- **Equal epochs for the headline.** If A loses, ONE run at 2× epochs on the primary assay
  is permitted to test the "A was undertrained" explanation, and its result is reported
  whichever way it comes out. A win that requires 2× the training is reported as that.

### Predictions, recorded before any real run

- **Step 4.1 passes.** A toy reached `few_step_fidelity` 0.975 at hidden 64 and 0.994 at
  hidden 128, and the shortcut term is what produces it — without it the same toy gives
  ≈ 0.0 and the integration diverges.
- **H2 FAILS: `error_growth_slope_ratio` > 0.75.** The conditional is nearly deterministic
  (B's 0.07), so there is little distribution for a generative model to capture, and
  point-4 above says this is flow matching's worst regime.
- **`candidate_diversity_ratio` ≥ 1.10 PASSES.** A is generative; it will produce spread.
  If diversity is the only threshold A passes, that is reported as exactly that.
- **The cost override probably decides H2 regardless of accuracy.** At 8 samples × K = 4,
  A costs ~32× B. Unless A's accuracy gain exceeds 10%, the registered rule declares B the
  better architecture. **This is flagged now rather than discovered later**, because a gate
  whose outcome is near-determined by a cost ratio fixed in advance should be known to be
  so before it is run, not presented afterwards as a finding.
- **Observed already, on a 144-transition toy assay (GCN4, 14 epochs, CPU):** B reaches
  `one_step_vs_identity` 0.25 while flow reaches 1.10 and DDPM 3.21. That is far too small
  an assay to conclude anything, and it is recorded only so that a later A loss cannot be
  presented as a surprise, nor a later A win as expected.

### A problem with H2's primary threshold, found while building the collector — before any run

`error_growth_slope_ratio` (A ÷ B) ≤ 0.75 encodes "A must cut error compounding by ≥ 25%".
It presumes B compounds. **Step 3.4 already measured that it does not**: B's rollout error
relative to identity is flat or *improving* over nine steps (CAPSD 0.218 → 0.230, PHOT
0.042 → **0.027**), so B's slope is near zero and can be negative. A ratio of slopes is
then meaningless — a negative denominator inverts the comparison, and a near-zero one
makes the ratio explode.

This is registered now rather than discovered after the numbers land:

- If **B's `error_growth_slope` ≤ 0** on an assay, `error_growth_slope_ratio` is reported
  as **not applicable** there. H2's first condition is then **not met** — not waived —
  because the benefit it describes is absent from the baseline: there is no compounding
  to cut. The reason is reported with the verdict.
- `accuracy_gain`, which the 5× cost override needs, is defined as the relative
  improvement in **mean `latent_vs_identity` over k = 1..9**, which is well defined
  whatever the slope does. Gain = (B_mean − A_mean) / B_mean.
- The co-primary `reward_corr_vs_measured` carries the verdict in that case, together
  with `candidate_diversity_ratio`.

That this was foreseeable from Phase 3 and not caught when H2 was written is a flaw in the
original pre-registration, and it is logged as one rather than quietly patched.

**If H2 fails, the registered outcome is "report B as sufficient and simplify the
architecture."** That is a publishable result, and Step 0.1 already established the
flow-matching code was pre-existing, so adopting A is not a sunk cost needing defence.

### The first full-scale Phase 4 run: the `flow` arm DIVERGED, and three defects in my own measurement code

Recorded 2026-11-29, while the run was still in progress, before the H2 write-up existed.

**The `flow` arm does not train at full scale.** All three seeds diverge, at the same place
in the dynamics-weight ramp, after being finite *and improving* the epoch before:

| epoch | `w` | `dyn` loss (seed 0) | `vs_identity` (seed 0) | seed 1 | seed 2 |
|---|---|---|---|---|---|
| 3 | 0.17 | 179.9 | 0.553 | 0.639 | 0.613 |
| 4 | 0.33 | 142.9 | 0.541 | 0.631 | 0.716 |
| 5 | 0.50 | 131.1 | 0.500 | **3.3e33** | **9.1e32** |
| 6 | 0.67 | **6.1e17** | **7.0e29** | inf | 1.7e35 |
| 19 | 1.00 | 2.6e24 | inf | inf | inf |

`--clip-grad 1.0` was active on every arm and did not prevent it; once `dyn` dominates, the
clip renormalises the *whole* gradient onto the diverging direction, which is visible in the
other heads being dragged along (`inv` 0.005 → 32, `rew` 0.22 → 631).

**What this does and does not license.** H2 FAILS on this arm, but the failure is an
optimiser instability, **not** evidence that generative dynamics cannot help. Writing it up
as the latter would be the single most misleading thing available in this phase, so the
collector now prints the distinction and `tests/unit/test_collect_h2.py` pins it. Note also
that *before* diverging the arm was already 7-10× worse than B (0.54-0.72 against 0.075 at
the same epoch), so the repair below is very unlikely to change H2's verdict — it is run
because the registered claim must rest on a measurement of a model that trained, not
because the outcome is in doubt.

**The suspected cause, stated before the test that discriminates it.** The self-consistency
term is active from the first gradient step the dynamics head ever receives: `w` ramps the
*dynamics* loss from 0, but `--shortcut-weight` is a constant 1.0, so levels `j = 0..7` are
trained **only** by a bootstrap off a randomly-initialised field, recursively, while the
flow term anchors `j = 8` alone. The target is also evaluated off-path, at
`x_mid = xs + d·v1`, where the field has never been trained.

- **Diagnostic, 8 epochs, one seed:** `--shortcut-weight 0` (pure flow matching, no
  bootstrap). **Prediction: it trains stably** — if it also diverges, the cause is the
  256× dynamics-loss scaling or the ramp, not the bootstrap, and the repair below is wrong.
- **Repair, if the diagnostic confirms it:** hold the shortcut term at zero until the flow
  term has trained, then ramp it. The flow arm is then re-run at the registered 20 epochs ×
  3 seeds and reported as the arm's measurement, **with the diverged attempt reported
  alongside it**. This is a repair of an arm that never ran, not a retry of an arm that
  lost; it does not consume the one permitted 2×-epochs run, and it is not available as a
  precedent for re-running an arm that trains and loses.
- **Prediction for the repaired arm, recorded now:** it trains, and **still loses H2** —
  the 42× cost ratio already measured trips the override unless accuracy improves ≥ 10%,
  and B is at `latent_vs_identity` 0.025 with reward correlation 0.956.

**Three defects in the measurement code, all mine, all found by this run.** None is a
result; each one either destroyed a verdict or manufactured one:

1. **The collector crashed on the diverged arm.** `inf`/`nan` reached `statistics.pstdev`,
   which raised `AttributeError`, so the arm that trained *correctly* also got no verdict.
   A non-finite arm is now reported as `DIVERGED` and fails, and the finite arms still
   score.
2. **The co-primary was read off one chain.** `reward_corr_vs_measured` was taken at the
   deepest `k` present, where `build_chains` finds **1-2 chains** on PHOT. A correlation
   over one point is 0.0 by construction and over two is ±1.0 — the run really did report
   B at **0.000** and the DDPM arm at **+1.000** this way, i.e. the number H2's verdict
   rests on was pure noise, and it favoured A. It is now read at the deepest `k` with
   ≥ 100 chains, and the full k-profile with chain counts is printed so the choice is
   checkable. **Disclosure:** the 100-chain floor was chosen after seeing `n = 1` produce
   0.0. It is a correction to an undefined statistic rather than a choice between outcomes,
   and B leads A at *every* k with a real chain count, so no floor in range changes the
   verdict — but the ordering is disclosed rather than presented as pre-specified.
3. **Step 4.1's gate was measured against a reference the sampler cannot reach.**
   `FIDELITY_K_REF = 128` exceeds the DDPM arm's ladder of `ddpm_steps = 100`, so
   `linspace(99, 0, 128).long()` repeats indices and the "accurate" reference re-noises at
   levels it had already left. The reference is now capped at the arm's own ladder. The
   DDPM arm's gate reading of **−0.0065** was taken against the uncapped reference and is
   re-measured; it is a cheap eval-only re-run, no retraining.

**A fourth defect: `candidate_diversity_ratio ≥ 1.10` cannot resolve its own effect.**
B's `candidate_diversity` across the three seeds is 1.2577 / 0.7735 / 1.0003 — a seed
standard deviation of **19.6% of its own mean**, against a threshold asking A to exceed B
by 10%. The condition is underpowered by roughly 2×, so a marginal pass would not have been
distinguishable from seed noise.

This changes no verdict here — both arms score *below* 1.0 (DDPM 0.999, flow 0.584), not
marginally above 1.10 — and the threshold is **not** being relaxed or waived: it decides
exactly as registered. The collector now prints the seed noise beside the ratio and flags
the condition as underpowered, because a pass on this clause would have needed that caveat
and I would rather it be attached to the instrument than remembered later. Had A scored
1.12, the registered reading would have been a PASS that the data could not support, and
*that* is the case this flag exists for.

A fifth, cosmetic: `_ddpm_sample`'s docstring said "ancestral" while the sampler is
deterministic (DDIM-style, no per-step draw). That is the property that makes the same-noise
fidelity test well defined at all, so the docstring was not merely wrong but wrong about the
thing the test depends on.

### Scoring the recorded Phase 4 predictions

| Prediction | Outcome |
|---|---|
| Step 4.1 passes (`few_step_fidelity ≥ 0.95`) | **WRONG.** DDPM **+0.0385** on the re-run with the fixed sampler. Flow: `nan`, the arm diverged. The toy's 0.975/0.994 did not transfer |
| H2 fails | **right**, but for a reason I did not predict: the flow arm diverged rather than merely underperforming |
| `candidate_diversity_ratio ≥ 1.10` passes | **WRONG.** DDPM 1.031, flow 0.584. "A is generative; it will produce spread" was an assumption, not a measurement |
| The cost override probably decides H2 | **right.** 51× (DDPM) and 42× (flow), against a 5× bar |
| B's slope ≤ 0, so the slope ratio is not applicable | **right.** B −0.00096 ± 0.00020 over three seeds |
| *(registered after the diagnostic)* the repaired flow arm will not explode | **WRONG.** It exploded at epoch 8, the first epoch the bootstrap was active |

Two of six right, and **all three** wrong ones were predictions in A's or in my own repair's
favour. Scored on the re-run figures; the first five scored identically on the void ones, so
the correction does not rescue any prediction.

### The diagnostic result, and where both my prediction and my diagnostic design were wrong

Run 2026-11-29 after the main run finished, on the same assay and encode.

**The bootstrap is confirmed as the explosive element.** With `--shortcut-weight 0` the
dynamics loss falls monotonically for all 20 epochs — 559 → 47, never once above its
initial value, no `inf`, no `nan`. The registered arm, identical except for the
self-consistency term, reached 2.6e24. So the registered prediction is **literally right**:
it does not diverge, and the cause is the bootstrap rather than the 256× loss scaling or
the ramp.

**But "it trains stably" is substantively wrong, and the control was unusable by
construction.** While the loss falls, `vs_identity` *rises monotonically* — 1.117 at epoch
3 to 28.158 at epoch 19 — and the finished model scores `few_step_fidelity` **0.0419** with
`vs_identity` 5.97 at k=1, i.e. 240× worse than B. The reason is a fact **this document had
already recorded** and I failed to carry into the diagnostic's design:

`sample_residual` conditions the field on `log2d = log2(K) = 2`, while the flow term
anchors only `j = LOG2_STEPS = 8`. With the bootstrap off, **index 2 is never trained at
all**. The registered prediction for Step 4.1 even states the consequence — "without it the
same toy gives ≈ 0.0" — and the measured 0.042 matches it. So the control condition could
not sample at the operating step count no matter what, and I designed it anyway.

What the diagnostic therefore does and does not license:

- **Establishes:** the numerical explosion is caused by the self-consistency bootstrap.
- **Does NOT establish** that the registered repair yields a working arm, because the
  control gives no baseline for "flow matching trains fine, it is only the schedule".

**A structural finding the diagnostic made visible.** The bootstrap propagates *downward*
from the anchored index, so signal reaches the sampling index by the chain
`j = 8 → 7 → 6 → 5 → 4 → 3 → 2`: **six rounds of self-distillation between the only
grounded index and the only index the sampler uses.** That is a property of how this
project set the arm up — `LOG2_STEPS = 8` with `n_steps = 4` — and not of flow matching.
It is the most plausible reason the toy (which is small enough for six levels to stay
coherent) did not transfer.

**Revised prediction for the registered repair, recorded before it runs.** `--shortcut-warmup`
holds the bootstrap at zero until the flow term has grounded the field, then ramps it. I now
expect: **no explosion, and still a failing arm** — finite losses, `few_step_fidelity` well
below 0.95, and `vs_identity` far above B's 0.025. The ramp addresses the explosion; it does
not shorten the six-level distance. This is a *worse* prediction for the repair than the one
registered before the diagnostic, and it is being written down before the run rather than
after.

**Scope of the repair, unchanged.** One configuration, one seed first. If it fails as now
predicted, the flow arm is reported as **not successfully trained in this project** — an
honest limitation — and *not* as evidence that generative dynamics cannot help. No further
architecture variants are explored: H2's verdict is already fixed by a 42× cost ratio that
no training fix changes, and spending the budget to lose more precisely would be spending it
for nothing.

### The DDPM gate re-measurement: the fix was necessary and changed nothing

Defect 3 above capped `few_step_fidelity`'s reference at the sampler's own 100-level ladder.
Re-measured eval-only on all three DDPM checkpoints:

| seed | uncapped (K = 128) | capped (K = 100) |
|---|---:|---:|
| 0 | −0.0065 | −0.0059 |
| 1 | −0.0107 | −0.0095 |
| 2 | −0.0066 | −0.0059 |

The broken reference was **not** what sank the DDPM arm. Its gate reading of ≈ 0 is real,
holds at K = 2, 4 and 16 alike, and Step 4.1's FAIL stands on the corrected instrument.
Recorded because a fix that moved the number would have raised the question of whether the
original verdict had been read off an artifact, and this one demonstrably was not.

> **WITHDRAWN the same day — see "The fifth defect" below.** Both columns of that table were
> produced by a sampler with a broken DDIM update. Capping the reference genuinely changed
> little, but the sentence "Step 4.1's FAIL stands on the corrected instrument" was false:
> the instrument was *still* wrong, in a way defect 3 had nothing to do with. Step 4.1 does
> still FAIL, now at **+0.0385** on the re-run. Kept visible because it is exactly the kind
> of reassuring sentence this document exists to prevent.

### The fifth defect, and the one that voided a result: a wrong DDIM update

Found 2026-11-29, after the Phase 4 write-up was committed, when the project owner asked
whether the generative models were correctly implemented. They were not.

**Provenance first, because I had it wrong too.** `biodreamer/world_model/model_a.py`,
including `VelocityField` and `_ddpm_sample`, was written from scratch in `4aadd4e` during
this phase. It is **not** adapted from `biodreamer/protein_dreamer/legacy/`, which contains
an independent and standard DDPM. That legacy code was neither used nor consulted, and it is
**immune to this bug by construction**: its ancestral update is the posterior mean
`coef1·x0 + coef2·xt`, which never touches `ε`. One comparison against code already in the
repository would have caught this.

**The bug.** `_ddpm_sample` must clip its `x0` estimate — `_abar` is clamped to 1e-5, so
`x0 = (x − √(1−ᾱ)·ε)/√ᾱ` divides by ≈ 3.16e−3 at the top of the ladder and unclipped the
sampler reaches **3.6e8×** the target. But the DDIM update that follows assumes
`x = √ᾱ·x0 + √(1−ᾱ)·ε` holds **for the pair it is handed**. Clipping `x0` while keeping the
raw `ε` breaks the identity, so every step injects an inconsistency, and they accumulate.

**The signature is that more steps is worse.** On a deterministic toy residual the model
fits to an ε-loss of 0.045, error relative to the target:

| K | 4 | 16 | 50 | 100 |
|---|---:|---:|---:|---:|
| broken | 0.863 | 0.267 | 0.993 | **2.198** |
| fixed | 0.963 | 0.335 | 0.606 | **0.300** |

At the full ladder the broken sampler is worse than predicting zero, which no correct DDIM
sampler can be. The fix recomputes `ε` from the clipped `x0`.

**Why this project's own tests did not catch it, which is the part worth keeping.** The flow
arm had `test_a_trained_flow_recovers_a_deterministic_residual`. The DDPM arm had two tests:
one that a gradient exists, and one that the sampler does not explode. **A boundedness test
is structurally incapable of detecting a wrong-but-bounded sampler** — it is not a weak test
of correctness, it is a test of something else — and a bounded, wrong sampler is exactly what
reached a GPU run. Three tests now close it, each verified to FAIL on the reintroduced bug
rather than assumed to:

- `test_a_trained_ddpm_recovers_a_deterministic_residual`
- `test_MORE_ddpm_steps_is_not_WORSE_which_is_how_the_broken_update_showed_itself`
- `test_the_ddim_identity_holds_for_the_pair_the_update_uses`

Only the second could have caught *this* bug, and it is the only one of the three that varies
K. The general rule taken from it: **a sampler test that does not vary the step count tests
the training loss, not the sampler.**

**Consequence, and what the re-run changed.** Every `ddpm` figure in the first Phase 4
write-up is void. The arm was re-run from scratch on the same encode, the same three seeds
and the same hyper-parameters, with only the sampler differing (`results/pod_ddpm_fixed/`):

| | void | re-run |
|---|---:|---:|
| `few_step_fidelity` (K = 4) | −0.0079 | **+0.0385** |
| `error_growth_slope` | +0.06425 ± 0.01838 | **+0.05064 ± 0.00907** |
| mean `latent_vs_identity` | 1.3956 ± 0.0642 | **1.3806 ± 0.0426** |
| `reward_corr_vs_measured` @ k = 5 | +0.7599 | **+0.6186** |
| `candidate_diversity` | 1.0394 ± 0.0215 | **1.0413 ± 0.0342** |
| cost ratio | 48.2× | **51.2×** |

H2's verdict is unchanged in every component: the gate fails by 25×, the slope is positive
where B's is negative, and the cost override trips. **But the broken sampler was flattering
the arm on the co-primary** — breaking the identity damps the predicted residual toward zero,
and the un-stepped identity is a strong baseline on this assay, so a damped sampler scored
better. The honest reading of the DDPM arm is *worse* than the one originally published, not
better. Per-seed the co-primary is +0.712 / +0.516 / +0.627, a wide spread that is recorded
because the aggregate 0.6186 is not a tight number; it does not touch the comparison, since
B is at +0.9563.

### The registered repair was REFUTED, and the bootstrap is unstable at any schedule

The prediction recorded above, before the run, was **"no explosion, and still a failing
arm."** Measured, one seed, `--shortcut-warmup 5`:

| epoch | 5 | 6 | 7 | **8** | 9 | 19 |
|---|---:|---:|---:|---:|---:|---:|
| `w` | 0.50 | 0.67 | 0.83 | **1.00** | 1.00 | 1.00 |
| `sc_w` | 0 | 0 | 0 | **0.042** | 0.083 | 0.25 |
| `dyn` | 134.3 | 115.9 | 102.7 | **4.9e21** | 2.0e24 | 1.1e25 |
| `vs_identity` | 5.27 | 7.53 | 11.20 | **inf** | inf | inf |

**It exploded on the first epoch the bootstrap was active, at 1/24 of its registered
weight**, after five consecutive epochs of finite and falling loss. The prediction is wrong,
and it was wrong in the direction of my own repair working.

**The confound and its resolution.** Epoch 8 is also where `w` first reaches 1.00, so this
run alone cannot separate them. The no-shortcut diagnostic does: it reached `w = 1.00` at the
same epoch 8 and ran the remaining twelve epochs with `dyn` falling monotonically to 47, no
`inf`. Full dynamics weight on its own does not diverge.

**What is now claimed.** The self-consistency term destabilises *whenever* it is switched on,
not merely when it is switched on early, so the registered hypothesis that this was a
scheduling problem is withdrawn. Given that a genuine arithmetic bug was found in the sibling
arm the same day, this is recorded as a **suspected implementation problem**, not a tuning
question. The mechanism is unbounded by construction: the bootstrap target is the field
evaluated **off-path** at `x_mid = xs + d·v₁`, with no Lipschitz constraint and no EMA target
network — the two stabilisers the original formulation relies on and this implementation
lacks.

**Registered conclusion for the flow arm: NOT SUCCESSFULLY TRAINED in this project.** An
honest limitation of this implementation. It is **not** a measurement of flow matching and
**not** evidence that generative dynamics cannot help, and no write-up from this project may
use it as either. Named remedies for anyone continuing: an EMA target network, clipping the
bootstrap target, a larger batch, anchoring the flow term at the index the sampler actually
uses (`j = 2`), or shortening the six-level distillation chain.

**No further variants will be run**, as registered: H2's verdict is fixed by a 42–51× cost
ratio that no training fix touches.
---

## Step 6.3's BLOCKING oracle-budget requirement, discharged

Registered 2026-11-29, **before any Phase 5 or Phase 6 run**. Measured by
`scripts/price_baselines.py` on synthetic Potts draws shaped like the real
four-site assays (4 sites, 20 residues, so 76 single mutants). **The held-out
landscapes were not touched**: the question is about counting, and the shapes are
public.

### What a baseline actually spends

| baseline | distinct oracle calls (3 draws) | finds the optimum |
|---|---:|---|
| greedy, 5 restarts x 20 steps (**as registered**) | 959 / 1373 / 1645 | **3 of 3** |
| greedy, 1 restart x 20 steps | 246 / 246 / 414 | 0 of 3 |
| stack-top-k | 79 | 0 of 3 |
| additive null on singles | 96 | 0 of 3 |
| random, 100 proposals | 100 | 0 of 3 |

**The registered greedy solves these landscapes outright, at 10-16x the
registered B = 100.** That single fact is why the requirement was blocking: with
no budget enforcement H4 is unwinnable by construction, and with the planner
alone held to 100 it is unlosable.

### What a budget can buy, and what each method reaches when hard-stopped at it

| B | scan (76) affordable | complete greedy steps | greedy | stack | additive | random |
|---:|---|---:|---:|---:|---:|---:|
| 30 | **no** | 0 | 0.332 | 0.332 | 0.332 | **0.417** |
| 100 | yes | 1 | **0.542** | 0.530 | 0.488 | 0.497 |
| 300 | yes | 3 | **0.851** | 0.530 | 0.677 | 0.558 |
| 1000 | yes | 13 | **0.973** | 0.530 | 0.841 | 0.638 |
| 3000 | yes | 39 | **1.000** | 0.530 | 0.843 | 0.758 |

Fraction of the achievable gain above the wild type, mean over 3 draws. Optimum
hit rate is **0.00 for every baseline at every B <= 300**; greedy reaches 0.67 at
B = 1000 and 1.00 at B = 3000.

### The decision

**B counts every distinct sequence whose true fitness is read, for every method,
including the single-mutant scan. No exemptions.** This is not a change: it is
the glossary definition at the top of this document, now enforced and priced.
`CountingOracle(budget=...)` raises `BudgetExhausted` and every method reports the
best it measured before that fired.

Four consequences, all registered now, before H4 runs.

**1. B = 30 is reported but is NOT decisive, and the reason is measured.** At
B = 30 on a four-site, twenty-residue landscape, greedy, stack-top-k and the
additive null return the *identical* value -- 0.332 -- because all three spend the
whole budget on the first 30 of the 76 singles and therefore find the same best
single mutant. Uniform random sampling **beats all three** at 0.417. A budget at
which three distinct methods are indistinguishable by construction, and the
trivial baseline wins, cannot support a margin claim about planning. *This is
recorded against my own interest*: B = 30 is the point where a planner most
easily "wins", because the baselines cannot act at all.

**2. B = 100 stays the decisive point**, with the margin read against the best
budget-truncated baseline, which is greedy at 0.542.

**3. At B = 100 the registered hit-rate margin reduces to an absolute hit rate.**
Every baseline scores 0.00 there, so `optimum_hit_rate_margin_over_best_baseline
> 0.10` means the planner must hit the global optimum in more than one run in ten
using 100 of 160,000 sequences. Registered as-is. **Not relaxed**, and noted now
so that discovering it later cannot become a reason to.

**4. NEW reporting requirement, added against my own interest: the margin must
also be reported at B = 1000**, which is where the registered greedy actually
operates (959-1645 calls). At B = 1000 greedy reaches 0.973 of the achievable gain
and hits the optimum two times in three. If the planner cannot beat greedy at
greedy's own operating point, then "the planner beats greedy" is a claim about a
budget greedy was never run at, and the write-up must say so. This is the hardest
point on the curve for H4 and it is being added before any planner result exists.

These figures are synthetic Potts draws, not TEV, GB1 or TrpB4; they transfer as
orders of magnitude. The *counting* facts -- 76 singles, 76 calls per greedy step
-- are exact for any four-site, twenty-residue landscape.

---

## Phase 5 — two registered deviations, and the predictions, before the run

### Deviation 1: Gaussian couplings, not SLIP's alignment-fit couplings

Step 5.1 registers SLIP (google-research/slip, Apache-2.0, cloned to
`data/raw/slip`), whose Potts couplings are fit to real Pfam alignments. **Those
parameter files are not in this repository** -- `download_data.sh` fetches five
`.npz` state dicts from an S3 bucket -- and downloading them was not something to
do unattended. `PottsLandscape.from_slip_npz` reads that exact format, so the
substitution is one argument, and the loader is **untested against real files**
until then.

What this costs: the *realism* of the coupling structure. What it does not cost:
exactness of the ground truth, control of ruggedness, or knowledge of the global
optimum, which are the three properties Phase 5 depends on. Phase 5's registered
hard rule already forbids any biological claim from this phase, so the deviation
does not weaken a claim that was never available.

### Deviation 2: a binary alphabet

The sweeps use two residues per site, not twenty. This buys an **exact**
ruggedness measurement: `walsh_variance_by_order` diagonalises a complete 2^d
landscape with no model fitting and no regularisation, so the x-axis of the
sweep is measured rather than estimated. It costs the twenty-letter regime, which
is where the real assays live; the oracle-budget section above is run at 4 x 20
precisely so the *costing* is not also binary.

### Why the x-axis is not the coupling knob

`coupling_strength` does not control ruggedness tightly enough to plot against:
at a fixed knob the realised order->=2 variance fraction has sd 0.11-0.14 across
seeds, at every dimension from 4 to 10. My first explanation -- too few coupling
blocks at small d -- was wrong, and the measurement said so. `calibrated_to`
rescales each draw to hit a target fraction exactly, and that measured fraction is
the x-axis.

### Predictions, recorded before `scripts/phase5_synthetic.py` was run

| # | Prediction |
|---|---|
| 1 | **At measured epistasis 0.0 the planning margin is <= +0.02.** An exactly additive landscape is single-peaked; greedy must solve it and planning can add nothing. This is a check on my own instrument, not on planning: **a margin above +0.02 there means the harness favours the planner and the whole sweep is void.** |
| 2 | The margin rises with measured epistasis, and is positive by 0.3-0.4. |
| 3 | The margin at epistasis 0.5 is positive but **small, 0.02-0.10**. Greedy with 5 restarts on a 12-site binary landscape is strong, and 100 calls is 2.4% of a 4096-point space. I do not expect a large win. |
| 4 | In the horizon sweep the margin is **~0 at d = 4 and d = 6**, because B = 100 exceeds the whole space at d = 4 (16 sequences) and is 1.6x of it at d = 6 (64). Those two points measure nothing and I expect to report them as such. |
| 5 | The margin **peaks at intermediate d and falls by d = 16**, where 100 calls is 0.15% of the space and no method does well. |
| 6 | MCTS crosses the reciprocal-sign-epistasis valley that traps greedy, and its hit rate increases monotonically with budget. |

### The planner configuration, chosen in Phase 5 and FROZEN for Phase 6

Tuning a planner on the landscapes it will be judged on is how a negative result
gets argued away and how a positive one gets manufactured. Phase 5 exists so the
choice can be made somewhere that is neither: these landscapes are synthetic,
they are never reported as a result, and TEV, GB1 and TrpB4 are untouched.

Grid: `c_puct` x `rollout_depth` x `max_mutations`, 6 x 4 x 3, 100 runs per cell,
d = 12, epistasis 0.3, B = 100 (`scripts/phase5_tune.py`).

**Chosen and frozen: `c_puct = 0.25`, `rollout_depth = 0`.** These are now the
defaults in `biodreamer/planning/mcts.py` and may not be re-tuned on real data.

Both choices follow from the budget rather than from search theory.
`rollout_depth = 0` won by a wide margin because a rollout of depth k costs k
extra **true** fitness reads per iteration -- this implementation evaluated every
step of the walk, not just its endpoint -- so depth 2 tripled the price of an
iteration in order to buy a random triple mutant. Moving that budget to tree
nodes took the result from 0.640 to 0.776. `c_puct = 0.25`, far below the usual
1.4, is the same arithmetic: 100 reads over a 4096-point space does not pay for
breadth.

The grid spread was 0.263, so configuration is not a detail here. The tuned
planner still loses to greedy under the oracle-cost economy, 0.776 against
0.967, and that is now a *tuned* planner losing, which is the only version of
that statement worth making.

`max_mutations` is a hard ceiling rather than a tuning knob: at a cap of 2 every
one of the 24 (c_puct, rollout) cells returns exactly 0.5123, because the
reachable set is smaller than the budget and the search exhausts it. Caps of 4
and 12 are indistinguishable (0.7748, 0.7757). Phase 6's trust region sets this,
so it is left at the default of 4 and not treated as tuned.

---

Prediction 1 is the one with teeth: it can void the experiment rather than merely
score badly. Predictions 3 and 5 are deliberately unflattering to the planner,
recorded because the Phase 4 scoring came out at two of six with **every** wrong
prediction favouring the thing I had built.

---

## Phase 5's result, and the H4 prediction it registers

Recorded 2026-11-30, **before Phase 6 begins and before any held-out landscape is read**.
Full detail in `results/synthetic_planner.md`.

### The prediction

**At the registered decisive budget B = 100, on the real four-site twenty-residue assay
shape, clearing BOTH registered H4 margins requires a surrogate with Spearman ~ 0.690
against the truth.** The noise grid is coarse, so this is the conservative end of an
interval: Spearman 0.690 clears both margins and 0.430 does not, so the true requirement
lies in (0.43, 0.69]. This project's reward head measures **+0.409** (Step 2.2, our assay
list) and **+0.574** (H1 as measured), against an H1 gate of 0.55. All three are below the
requirement.

So Phase 5 registers, in advance, the expectation that **H4 will FAIL on its hit-rate
condition**. If H4 nevertheless passes, that is informative and the explanation must be
found -- the most likely candidates being that the synthetic landscapes misrepresent the
real ones (see the limitation below) or that the reward head's Spearman on the planning
assays is higher than on H1's test set.

### Why the hit-rate margin is the binding one

At B = 100 the fitness margin clears at Spearman ~0.23 while the hit-rate margin needs
~0.69. Every baseline Step 1.1 measured on the real landscapes has an optimum hit rate of
**0.00** at B = 100, so `optimum_hit_rate_margin_over_best_baseline > 0.10` reduces to an
absolute requirement: the planner must hit the global optimum in more than one run in ten,
from 100 of 160,000 sequences. Registered as-is, **not relaxed**.

### Robustness

The requirement is **insensitive to ruggedness**, which was not expected. Calibrating the
synthetic draws to each landscape's measured non-additive variance fraction
(TrpB4 0.743,
GB1 0.806,
TEV 0.952) moves it hardly at all, because the
binding constraint is rank fidelity at the very top of the distribution -- getting one
specific sequence into a top-100 list -- and that is not a ruggedness property.

The first version used 6 seeds, giving a hit-rate resolution of 1/6 = 0.167 against a
threshold of 0.10: it could not resolve its own bar. Same defect class as
`candidate_diversity_ratio` in Phase 4, caught this time before it decided anything, and
re-run at 24 seeds. **My guess about it was wrong, though**: I expected GB1's outlying 0.430
to vanish with more seeds and it did not -- the 24-seed run returns 0.430 for GB1 too. The
power problem was real; the inference I drew from it was not.

### The limitation that matters most, and it is on the primary landscape

**Matching the variance decomposition does not match the landscape.** A synthetic draw
reproduces TrpB4's real B = 100 baseline closely (0.616 against
0.583), GB1's poorly (0.626 against
0.802), and **TEV's not at all (0.644 against
0.124)**. TEV is the registered primary. A third of
its variance is read noise, only 0.42% of its variants beat the wild type, and its optimum
sits at 1.40 against a wild type of 0.414 -- a distribution a Gaussian Potts draw does not
reproduce.

The fitness margin is therefore *easier* on real TEV than this estimate implies. The
hit-rate margin is unaffected, because all real baselines score 0.00 there. Since the
hit-rate margin binds, the prediction stands -- but it is indicative for TEV, not
calibrated.

### Three ways the estimate is generous to the planner

Each means the true requirement is **higher** than stated, not lower: the planner is given
perfect search inside the model; the surrogate is equally accurate everywhere, including far
from any training data; and its error is unstructured Gaussian noise, where a real model is
wrong systematically and its top-100 can be wrong in a correlated way.

### Consequence for Phase 6, registered now

The decisive quantity for H4 is **reward-model accuracy, not planner design**. Step 6.1's
effort belongs on the surrogate's calibration rather than on its trust region, whose premise
is weak at this shape: 81% of a four-site landscape sits at the maximum Hamming distance, so
there is no "far from the training data" for a mutational trust region to exclude.

---

## Phase 6 — the protocol, fixed before any held-out landscape is read (2026-11-30)

Phase 6 spends the held-out landscapes. Every choice that could be made after seeing them
is made here instead, and the ones that cannot be made in advance are named as such.

### What the surrogate is, and what it is not

The project has no reward-head checkpoint that can score a four-site landscape: every
world-model and reward checkpoint on disk is fitted per assay, and all five landscapes are
banned from training by `splits/heldout.yaml`. So the Phase 6 surrogate is the project's
**best reward model as established by Phase 2**, refitted inside the campaign:

    GP, Kermut eq. 4:  pi * k_struct + (1 - pi) * k_seq
    mean:              m(x) = alpha * f0(x) + beta,  f0 = MSA Transformer ensemble
    k_seq:             RBF on the frozen mean-pooled 1280-d ESM-2 embedding
    k_struct:          ProteinMPNN site distributions + CA distances of the mutated sites
    hyperparameters:   marginal likelihood, Adam, as in scripts/gp_reward.py

Nothing in that specification is chosen here. `gp_composite_kernel` is the configuration
that scored highest in Step 2.4, `f0` is the prior mean fixed by the 2026-11-28 amendment,
and the implementation is the one already committed and tested. **No hyperparameter of the
surrogate or of the planner may be tuned on a held-out landscape.** The planner is frozen
at Phase 5's `c_puct = 0.25`, `rollout_depth = 0`.

### The budget allocation, fixed by symmetry rather than tuned

Step 6.3's blocking requirement was discharged with the decision that **B counts every
distinct oracle read, with no exemptions**. A campaign surrogate must therefore buy its
training labels out of B. The allocation is fixed as:

> **The surrogate trains on the complete single-mutant scan, and nothing else.** At four
> sites over twenty residues that is 76 reads plus the wild type, leaving `B - 77` reads
> for verification.

This is not a tuned choice and is deliberately not treated as one. The additive null is
*defined* on the single-mutant scan, and `StackTopK` needs exactly the same scan; giving
the surrogate a differently-shaped training set would confound training-set design with
method. Every method in the comparison therefore pays the same 77 and verifies with the
same remainder. At the registered decisive B = 100 that remainder is **23 reads**.

A second configuration, **`n_train = 0`** — the zero-shot prior alone, no label from the
landscape, all B spent on verification — is reported alongside as a declared secondary. It
is the only configuration in which the surrogate is genuinely transferred rather than
refitted, and it is the cheapest honest measurement of what the project's prior knows about
a landscape it has never seen.

### Seeds

**20 seeds, not the registered minimum of 5.** An optimum hit rate over 5 landscapes moves
in steps of 0.20 against a threshold of 0.10, so five seeds cannot resolve the bar they are
tested against. This is the third time that defect has appeared in this project
(`candidate_diversity_ratio` in Phase 4; the first Phase 5 ruggedness run at 6 seeds), and
it is now fixed in advance rather than caught afterwards. The registered `n_seeds >= 5` is
unchanged and is still what `plan.yaml` checks; 20 only makes it harder to pass by accident.

### Landscape sources, and one join verified before use

| landscape | fitness from | sequences / features from | status |
|---|---|---|---|
| GB1 | SSMuLA `GB1.csv`, wild type VDGV | ProteinGym `SPG1_STRSG_Wu_2016` cache | ready |
| ParD3 | SSMuLA `ParD3.csv`, wild type DKE | ProteinGym `F7YBW8_MESOW_*` cache | ready |
| TEV | SSMuLA `TEV.csv`, depth-filtered | `Complete Sequence` column — **not yet encoded** | blocked on an encode |
| TrpB4 | SSMuLA `TrpB4.csv`, wild type VFVS | spliced at positions 183/184/227/228 — **not yet encoded** | blocked on an encode |
| ParD2 | SSMuLA `ParD2.csv`, wild type ILK | **unavailable** — variable positions unknown | withdrawn, see below |

The GB1 join was verified **before** any surrogate was fitted: the four variable positions
of the 448-residue ProteinGym construct are 265/266/267/280, they spell VDGV in the wild
type, all 149,360 assay genotypes are present in the SSMuLA landscape, and the two fitness
columns agree at Spearman **1.000000** and Pearson **1.000000**. The firewall recorded this
pair at identity 1.000 from a homology search; it is now confirmed from the measurements.
Had the join been inexact, every GB1 number in Phase 6 would have been void, so it is
checked here rather than assumed.

**ParD2 is withdrawn as a negative control for the surrogate-based arms.** Its variable
positions are unknown (`VARIABLE_POSITIONS` in `biodreamer/eval/landscape.py` records why:
32 increasing triples of the parent spell ILK, and an alignment to ParD3 maps onto ParD2's
*maximum* rather than its wild type), so its variants cannot be spliced into a protein and
cannot be encoded. H4's `margin_on_negative_controls` is therefore read on **ParD3 and
protein-level DHFR**, and ParD3 alone until DHFR is set up. This narrows a falsification
condition, which is the wrong direction, and is recorded as such rather than quietly
dropped.

### Step 6.1 is re-ordered, and one third of its predicate cannot be built

Phase 5 registered the recommendation that Step 6.1's effort belongs on the surrogate's
calibration rather than on its trust region. That is taken: **calibration is measured
first, and the trust region second.**

The registered three-part admissibility predicate also cannot be built as written:

| component | registered as | status |
|---|---|---|
| mutational budget | distance from the nearest training sequence | **as registered** |
| model disagreement | a disagreement threshold | **GP posterior sd**, the Step 2.3 uncertainty — exact rather than ensembled, and already implemented |
| latent plausibility | the SIGReg statistic of the world-model latent | **UNAVAILABLE** |

No world model exists for any held-out landscape and none can be trained for one: every
checkpoint is per-assay, and all five landscapes are banned from training. Fitting a world
model on a landscape's own labels would make it part of the campaign surrogate rather than
an independent plausibility check, which is the opposite of what the component is for. The
substitute is the **zero-shot prior f0 as a plausibility score** — alignment-based, sees no
label from the landscape, and the only landscape-independent admissibility signal the
project has. This is a deviation, declared as one; the registered predicate is not claimed
to have been tested.

### Independence, and what reading these landscapes costs

GB1 and ParD3 are read in Step 6.1 for calibration, and GB1 is also a registered H4
landscape (secondary, explicitly not decisive). That reading costs independence and is
declared here: **GB1's Step 6.3 numbers are reported as a landscape whose calibration was
already inspected.** TEV, the primary, is **not read until the configuration above is
frozen**, and the configuration above contains no quantity that a calibration measurement
could change — the surrogate, the allocation, the planner and the seed count are all fixed
by prior phases or by symmetry.

### Predictions, recorded before the surrogate is fitted to any held-out landscape

Phase 4 scored 2 of 6 and Phase 5 scored 3 of 6, with **every** wrong prediction in both
phases favouring the thing I had built. Three of the seven below are deliberately against
the project's interest, and the scoring will say which way the errors went this time.

| # | prediction | falsified by |
|---|---|---|
| P1 | The campaign surrogate (76 singles) scores Spearman **< 0.69** on the full GB1 landscape — Phase 5's registered requirement, now on real data | >= 0.69 |
| P2 | More precisely, it lands in **[0.40, 0.60]** | outside that interval |
| P3 | The `n_train = 0` transfer surrogate — the MSA Transformer prior alone — scores **< 0.30** on GB1, because 92% of GB1 is dead and an alignment prior does not predict a floored distribution | >= 0.30 |
| P4 | The surrogate's predicted fitness for its **own top 100** exceeds their true fitness by **more than one posterior sd** — the over-optimism Step 6.1 exists to measure | <= 1 sd |
| P5 | The mutational trust region rejects **< 5%** of the landscape at any threshold that leaves the global optimum admissible, because the training set is the complete single-mutant scan and so every one of the 149,360 variants lies within Hamming 4 of a training point | >= 5% |
| P6 | GP posterior sd correlates with absolute prediction error on the top 1,000 at Spearman **< 0.3** — the uncertainty does not find its own mistakes where the planner is looking | >= 0.3 |
| P7 | The surrogate scores **higher** on ParD3 (non-additive fraction 0.148) than on GB1 (0.806): a near-additive landscape is what a singles-trained model can extrapolate | ParD3 <= GB1 |

P1 and P2 are the ones with consequences: P1 is the Phase 5 prediction carried onto real
data, and if it is wrong then Phase 5's headline is wrong and H4 is live.

### Addendum, same day: Phase 6 is blocked on a feature pipeline the plan assumed existed

Written after the join was built and before any surrogate was fitted. Four findings,
none of which is a threshold change and all of which narrow what Phase 6 can claim.

**1. The embedding cache is H1's split, not the landscapes.** `pooled_cache` holds
<= 300 order<=2 variants per assay plus every order>=3, because that is what H1's
protocol needed. A Phase 6 campaign surrogate trains on the complete single-mutant
scan, so **63 of GB1's 76 single mutants had never been encoded** — the registered
training set was precisely the part that was missing. Topped up on 2026-11-30 with a
new `phase6-features` workload that merges by sequence hash into the same per-assay
file, so it encodes the 1,867-variant gap and nothing else.

**2. GB1 must be scored in the ProteinGym construct, not the SSMuLA parent.** The
existing `landscapes` encode workload splices variants into the SSMuLA parent FASTA,
which for GB1 is the 56-residue domain; ProteinGym's `SPG1_STRSG_Wu_2016` is a
448-residue construct. Those are different proteins and their embeddings are not
interchangeable. The construct is the right choice and is not a free one: the
ProteinMPNN site matrix, the wild-type structure and the published prior are all keyed
to it, and **none of them exists for the spliced parent.**

**3. Both negative controls are unavailable, so an H4 falsification condition has no
landscape.** ParD2's variable positions are unknown, so it cannot be encoded at all.
ParD3 looked available — the firewall bans `F7YBW8_MESOW_*` at identity 1.000 — but
**neither F7YBW8 assay is SSMuLA's three-site library**: `Ding_2023` varies 10
positions and runs to order 10, `Aakre_2015` varies 4 and is sparse at every order,
while SSMuLA's ParD3 is a near-complete 20^3 over three sites. Holding out the right
protein is not the same as having encoded the right library. DHFR at protein level is
in ProteinGym as `DYR_ECOLI_*` and is likewise not encoded.

`margin_on_negative_controls <= 0.05` is a **falsification** condition — it is the
clause designated on 2026-11-29 as the consequence check for letting Step 3.2's
collapse gate fail without blocking. Losing it removes a way H4 could be shown wrong,
which is the worst direction for a missing measurement, and it is recorded here rather
than left to be noticed in the write-up. It is not waived: H4 may not be reported as
passing until at least one negative control is measured, and one of ParD3 (encode the
three-site library, positions still to be resolved) or protein-level DHFR (encode
`DYR_ECOLI_*`) must be stood up first.

**4. The registered prior mean does not exist for TEV or TrpB4, and cannot be
computed here.** `f0` was fixed on 2026-11-28 as the **MSA Transformer ensemble**,
read from ProteinGym's published score archive. That archive covers ProteinGym assays
only, and **neither TEV nor TrpB4 is a ProteinGym assay** — the firewall itself records
`TEV: []` and `TrpB4: []` under `evaluation_sources`. There is no MSA for either
protein on disk, and GEMME, EVE and TranceptEVE are blocked for the same reason.

So the surrogate that passed H1 at +0.574 **cannot be instantiated on the primary
landscape.** The options are: build alignments for two new proteins and run an MSA
Transformer ensemble (a large job, and the alignments would be ours rather than
ProteinGym's, so the prior would no longer be the published one); or substitute the
single-sequence masked-marginal prior this project can compute, which is the prior the
2026-11-28 amendment **demoted** for scoring +0.249/+0.164 against +0.442/+0.328.

**The decision, registered now: the single-sequence prior is substituted, and its cost
is measured rather than assumed.** GB1 is the one landscape where both priors exist, so
the surrogate is fitted twice there — once with the MSA Transformer prior, once with the
masked-marginal prior — and the difference is the penalty that applies to every TEV and
TrpB4 number. Reporting a TEV result without that measurement would attribute a
degraded prior's failure to the method, which is the error this project has already made
once (Step 2.2's withdrawn "the encoder is the ceiling" diagnosis).

| # | prediction | falsified by |
|---|---|---|
| P8 | Substituting the single-sequence prior for the MSA Transformer prior costs the surrogate **more than 0.05** Spearman at n_train = 76, because at 76 labels on one protein the GP leans on its mean function far harder than it did on H1's 300 | <= 0.05 |
| P9 | The two priors' own Spearman against GB1 fitness differ by **more than 0.10**, in the MSA Transformer's favour | <= 0.10, or the wrong sign |


### Addendum 2, before H4 is run: the primary landscape's H4 conditions are degenerate

Measured 2026-11-30 while wiring the H4 harness, **before any planner was run on any
held-out landscape.** It is a property of the data and the registered rules, not a
result, and it decides what H4 can mean.

TEV's registered data rule (amendment 2026-11-26) keeps variants with **reads >= the
median**, because at full depth its out-of-fold pairwise increment is +0.030 against
+0.257 filtered, and its reliability ceiling is R^2 <= 0.668. The filter is right and
it is kept. It also does this:

| landscape | n | wild type | optimum | fitness | optimum's order | does the mandatory scan find it? |
|---|---:|---|---|---:|---:|---|
| **TEV, depth-filtered (registered primary)** | 79,630 | TDHS 0.4144 | **MDHS** | 0.5373 | **1** | **YES** |
| TEV, unfiltered | 159,132 | TDHS 0.4144 | EMVC | 1.4044 | 4 | no |
| TrpB4 | 159,129 | VFVS 0.4081 | AIKG | 1.0000 | 4 | no |
| GB1 | 149,361 | VDGV 1.0000 | FWAA | 8.7620 | 4 | no |
| **ParD3 (negative control)** | 7,882 | DKE 1.0000 | **DWE** | 1.0175 | **1** | **YES** |

**On depth-filtered TEV the global optimum is a single mutant, and the best single
mutant IS the global optimum at 0.5373.** Every method in the H4 comparison buys the
complete single-mutant scan -- that is the registered allocation and the symmetry the
budget decision rests on -- so every method finds the optimum by construction, at any
budget at or above the scan. Therefore, on the registered primary landscape:

    optimum_hit_rate_margin_over_best_baseline  ==  0.00   for every method
    best_fitness_margin_over_best_baseline      ==  0.00   for every method

Both of H4's decisive conditions are **identically zero by construction**. They are
not failed by the planner; they cannot be measured. This is the same defect class as
Phase 5's finding that at B = 1000 the fitness margin is unachievable by anything --
a registered threshold the data cannot express -- arriving this time on the primary
landscape and from the other direction.

**The negative control is degenerate in the same way, and that is worse.** ParD3's
optimum DWE is also a single mutant, so `margin_on_negative_controls <= 0.05` is
satisfied at exactly 0.00 whatever the planner does. A falsification condition that
cannot fail is not a check. ParD3 was recovered on 2026-11-30 specifically to restore
this condition, and it turns out to restore it only in form.

**What is registered now, before the run.**

1. H4 is reported on depth-filtered TEV **as registered**, with both margins stated as
   0.00 and labelled **UNMEASURABLE, not FAILED**. The thresholds are not relaxed and
   the filter is not dropped to manufacture a measurable condition.
2. **Unfiltered TEV is reported as a declared sensitivity**, with the caveat that Step
   1.1 already established its deep-end signal to be largely read noise -- a third of
   its variance, with only 0.42% of variants above the wild type. A win there is not
   evidence and will not be reported as one.
3. **TrpB4 and GB1 carry the substantive comparison.** Both have order-4 optima that no
   single-mutant scan reaches, so both margins are measurable on them. They remain
   **secondary and explicitly non-decisive** per the registration; promoting them to
   decisive after discovering the primary is degenerate would be choosing the landscape
   after seeing the outcome, which is the thing this document exists to prevent.
4. The overall H4 verdict is therefore reported as **NOT DECIDABLE AS REGISTERED**,
   with the measurable evidence from TrpB4 and GB1 set out beside it. That is the
   honest reading and it is fixed here rather than argued for afterwards.

**Why this was not caught at registration.** H4's thresholds were set in October 2026
from Step 0.5's measurements, and the TEV depth filter was added in November by a
different amendment. Neither change was wrong; their interaction was never checked,
because nothing in the project recomputed the optimum's mutational order after the
filter was applied. The general lesson, registered: **a data-selection rule can void a
threshold without either being wrong, and the check is cheap -- recompute the
quantities a threshold depends on after every filter.**

| # | prediction | falsified by |
|---|---|---|
| P10 | On TrpB4 and GB1, where the margins ARE measurable, the registered planner clears neither the 0.10 hit-rate margin nor the 0.05 fitness margin at B = 100 | clearing either |
| P11 | `surrogate_exact` -- the exact top of the surrogate by enumeration, a ceiling no planner can beat inside this surrogate -- also clears neither, so the shortfall is the world model and not the search | the ceiling clearing a margin the planner misses |


### Scoring the Phase 6 predictions (P1–P9), from Step 6.1's measurements

| # | prediction | measured | verdict |
|---|---|---|---|
| P1 | campaign surrogate (the scan) scores **< 0.69** on GB1 | **+0.234** | **right** |
| P2 | …and lands in **[0.40, 0.60]** | +0.234 | **wrong** — far below |
| P3 | transfer surrogate (prior alone) scores **< 0.30** on GB1 | +0.171 | **right** |
| P4 | the surrogate's own top 100 is over-optimistic by **> 1 posterior sd** | **+15.48 sd** (ParD3), **+5.43 sd** (TEV), −0.44 sd (GB1), −0.63 sd (TrpB4) | **right on 2 of 4** |
| P5 | the mutational trust region rejects **< 5%** at any threshold leaving the optimum admissible | 0.0% at t = 3, the only such threshold | **right** |
| P6 | posterior sd correlates with \|error\| on the top 1,000 at **< 0.3** | +0.179 (GB1), −0.488 (TEV), −0.024 (TrpB4), **+0.596 (ParD3)** | **right on 3 of 4** |
| P7 | the surrogate scores **higher on ParD3 than on GB1** | +0.601 against +0.234 | **right** |
| P8 | substituting the single-sequence prior costs **> 0.05** Spearman | MSA-T +0.234, masked-marginal +0.236; cost **−0.002** | **wrong** |
| P9 | the two priors' own Spearman differ by **> 0.10** | +0.171 against +0.106; **0.065** | **wrong** |

**Five and a half of nine, and the error pattern finally breaks.** Phase 4 scored 2 of 6
and Phase 5 scored 3 of 6, with *every* wrong prediction in both phases favouring the
thing I had built. This time the errors split both ways: P2 is wrong because the
surrogate is **worse** than I predicted, while P8 and P9 are wrong in the project's
favour — the prior substitution forced on TEV and TrpB4 costs essentially nothing.

**A correction, made against my own first reading.** I initially scored P4 as simply
wrong, from GB1's inflation of −0.790. That was reading one landscape and generalising.
Per landscape the top-100 over-optimism is **+15.48 sd on ParD3 and +5.43 sd on TEV**,
against −0.44 on GB1 and −0.63 on TrpB4 — so the classic offline-MBO pathology is
severe on half the set and inverted on the other half, and P4 is right on two of four
rather than wrong. The first scoring was the convenient one, since "the failure mode
does not occur" is a tidier story than "it occurs catastrophically on two landscapes".

That last point matters more than its size. The Phase 6 addendum registered the
substitution as a deviation and required its cost to be measured rather than assumed
**precisely because assuming it would have let a degraded prior be blamed for a method's
failure** — the error Step 2.2 made and withdrew. The measurement says the deviation is
nearly free, which removes that escape route: TEV's and TrpB4's shortfall cannot be
attributed to the prior.

### Three findings no prediction anticipated

**The posterior is wildly overconfident, on every landscape.** A calibrated 1-sd interval
contains 0.683 of the truth. Measured: **0.060** (GB1), 0.046 (ParD3), 0.281 (TEV), 0.191
(TrpB4). The standardised residual's sd reaches **~5 × 10⁵** on ParD3 and TEV, meaning the
GP assigns near-zero predictive variance to variants it gets badly wrong. This is Step
2.3's quantity measured on held-out landscapes for the first time, and it bears directly
on H3, whose mechanism test is about calibration: there is almost no calibration here for
a policy ranking to track.

**The surrogate can learn a landscape — just not an epistatic one.** It reaches **+0.864**
on ParD3 at 1,127 labels and plateaus near +0.25 on all three H4 landscapes, where 28× the
registered allocation buys +0.04. Capacity and fitting are therefore not the limit. The one
landscape it learns is the near-additive negative control, which is the behaviour of an
additive model. (Confound, stated: ParD3 is 7,882 variants against 80k–150k, so the same
`n` is a larger fraction of it; at matched label counts the gap narrows but does not close,
57 labels on ParD3 beating 76 on GB1 by +0.601 to +0.234.)

**On TrpB4 the GP is worse than the prior it was built on** — +0.205 against +0.213. Adding
76 true labels to the prior makes the model worse on that landscape.


### The finding that subsumes the rest: the additive null matches the reward model

Measured 2026-11-30, **while H4 was still running and before its verdict was read.**
Both models are fitted on the same training set — the complete single-mutant scan —
and scored by Spearman against the full landscape.

| landscape | additive null | the project's surrogate | difference |
|---|---:|---:|---:|
| GB1 | **+0.246** | +0.234 | −0.012 |
| ParD3 | **+0.605** | +0.601 | −0.004 |
| TEV | +0.205 | **+0.214** | +0.009 |
| TrpB4 | +0.196 | **+0.205** | +0.009 |

The surrogate is `gp_structure_kernel`: frozen SaProt embeddings, Kermut's eq. 4
composite kernel with the ProteinMPNN site kernel, an alignment-based prior mean, and a
GP fitted by marginal likelihood. The null is **one coefficient per observed
substitution**, fitted by least squares on the same 76 labels. On these four landscapes
they are the same model to within ±0.012.

**This explains the rest of Step 6.1 rather than sitting beside it.** An additive model
saturates as soon as every substitution has been observed once, which is exactly what
the scan provides — so more labels cannot help, and the label curve is flat. A
near-additive landscape is one an additive model fits almost exactly — so ParD3 is the
best-predicted landscape and reaches +0.86. And a model that is behaving additively will
rank-correlate strongly with the explicit additive null — measured at +0.787 on TEV.

**It is also a sharper statement than H4's falsification clause can make.**
`correlation_with_additive <= 0.95` asks whether the two models' *predictions* agree; at
+0.787 it does not trip. The accuracy comparison asks whether the extra machinery buys
any *skill*, and the answer is no. H4 can pass its own anti-additivity condition while
the model it is built on is, in accuracy terms, the null.

**What it does not say.** H1 measured `margin_over_additive_null` at **+0.250** on the
ProteinGym benchmark assays, and that result stands — this is not a withdrawal of it.
The claim here is narrower and specific: **the reward model's advantage over the additive
null does not transfer to combinatorially complete four-site landscapes.** Those differ
from H1's assays in three ways at once — four sites rather than a whole protein, complete
rather than sparse coverage, and ~90% of variants below 10% of wild-type fitness — and
this measurement does not separate which of the three is responsible. Saying which would
need an experiment that is not in Phase 6.

Recorded here rather than in the write-up alone because it reframes what Phase 6 measured:
not "can a planner exploit a learned world model", but "on this landscape class the
learned world model is an additive model, so there is no epistatic structure for a
planner to exploit in the first place."

### Scoring P10 and P11, from H4's own run

| # | prediction | measured at B = 100 | verdict |
|---|---|---|---|
| P10 | on TrpB4 and GB1, where the margins ARE measurable, the registered planner clears **neither** bar | TrpB4 fitness −0.083 / hit +0.000; GB1 fitness +0.000 / hit +0.000 | **right** |
| P11 | `surrogate_exact` — the enumeration ceiling — **also** clears neither, so the shortfall is the world model rather than the search | TrpB4 −0.018 / +0.000; GB1 +0.000 / +0.000, and the ceiling matches or beats MCTS at every budget | **right** |

That puts Phase 6 at **7½ of 11**, against Phase 4's 2 of 6 and Phase 5's 3 of 6. The
two predictions with consequences were both right, and both were unflattering.

P11 is the one that settles the attribution. The ceiling is what *any* planner inside
this surrogate could achieve, since a four-site landscape is enumerable and the model is
free to query. It clears neither margin either. **So the search is not the constraint and
no better planner can rescue H4 here** — which, with the additive-null equivalence above,
is the whole result: there is nothing for a planner to find because the model it searches
is additive.

One detail worth keeping: on TrpB4 at B = 300 the tuned MCTS does beat greedy, +0.026.
It is the only positive margin anywhere in Phase 6 and it is half the registered bar, so
it decides nothing — but reporting it is the difference between a measurement and an
argument.

### A reading of H3's threshold that would have inverted its verdict

Caught 2026-11-30 while H3 was running, before its verdict was read.

H3's table lists `policy_gap_over_seed_sd` **>= 2.0** with the grounding *"to call any
difference real"*. The first version of the H3 collector treated all four conditions as
pass requirements and ANDed them, so a gap below 2.0 would have been reported as
**H3: FAIL**.

That is backwards. H3 asserts that **no policy class will dominate when uncertainty is
miscalibrated**, so a gap below 2.0 is the hypothesis being *supported*, not failed, and
`RESEARCH_PLAN.md` says so in as many words: *"If missed: report no dominance."* The 2.0
is a detection criterion for whether any observed difference is larger than seed noise,
not a bar the project has to clear.

The verdict is now reported as **NO DOMINANCE (H3 supported)** or **DOMINANCE DETECTED
(H3's headline contradicted)**, with the calibration correlation reported separately as
the mechanism test and `n_seeds` / `eta_zero_reported` as hygiene. Recorded because a
mechanically-ANDed verdict would have produced a FAIL from data that confirms the
registered claim, and nothing downstream would have caught it — the number would have
been right and the word attached to it wrong.

### A confound in my own H3 deviation, found from the data and fixed

The Phase 6 addendum registered a deviation: `spearman_calibration_vs_policy_rank`
would be read across a **miscalibration sweep** (posterior sd scaled by
c ∈ {0.25, 0.5, 1, 2, 4}) rather than across four landscapes, because four points cannot
resolve a 0.5 bar. The sweep is still the right instrument. The *statistic* read on it
was not.

With a Gaussian posterior, expected free energy ranks candidates by `mean + η·sd`. So
**scaling sd by c is algebraically the same operation as scaling η by c**, and the
quantity the addendum named — the best gain over the η > 0 grid, minus η = 0 — slides
along the same family as c changes instead of measuring anything about calibration. It is
therefore close to invariant in c by construction.

The data showed it before the verdict was read: TrpB4 returned an epistemic advantage of
**exactly +0.0112 at all five levels**. A quantity that does not move when the thing it
is supposed to depend on is varied fivefold is not measuring that thing.

**Fixed:** the mechanism test is read on `active_inference_eta1` against `eta0` — a fixed
η, so varying c genuinely varies the acquisition rather than re-indexing the same grid.
η = 1 is the registered mid-point and the only value at which "one posterior sd" means
what it says. The max-over-η figure is still reported, labelled as confounded.

This is the second H3 defect found before its verdict was read, after the
ANDed-threshold reading above. Both were in machinery I wrote for this step rather than
in the registered design, and both would have produced a publishable-looking number with
the wrong meaning attached.

### A registered H4 experiment that was NOT run: `h4_vs_published`

Step 6.3 registers a comparison against **DynaPPO, µProtein / µSearch, StructEvo and
ProSpero**. It was not run, and that is recorded here rather than left to be noticed as
a gap in the write-up.

**Why not.** Each is a separate codebase with its own environment, data preparation and
oracle convention. Reproducing four of them faithfully enough for a per-oracle-call
comparison is a project-sized task, and quoting their published numbers instead would
compare across different protocols, different landscapes and different budget
definitions — the exact error Step 2.5 was created to measure and that
`vs_literature` was promoted to a precondition over.

**Why its absence does not change H4's verdict.** H4 is a margin over *the strongest
baseline priced in the same currency*. On TrpB4, greedy with five restarts is already
stronger than the planner at every budget, and on GB1 every method ties. Adding further
published methods can only raise the baseline, so the comparison cannot turn a negative
margin positive. It is therefore moot for the verdict and would matter only for a
positive result, which this is not.

**What it would be needed for.** If a later revision of the world model cleared the
margins against the in-house baselines, this comparison becomes load-bearing and must be
run before any claim is made. Recorded as a standing debt against that branch, not as a
discharged item.

The negative controls are in the same position and were reported above: ParD2 is
permanently unavailable, protein-level DHFR is unencoded, and ParD3 — recovered for this
purpose — turns out to have a single-mutant optimum, so the falsification clause it was
meant to restore cannot fail on it.

---

## Amendments

Any change after Phase 1 begins is logged here with its date and reason. The original
threshold stays visible.

| Date | What | From | To | Reason |
|---|---|---|---|---|
| 2026-11-30 | **`zeroshot_feature_margin > 0.05`'s recorded PASS** | **PASS** at 0.0546, Step 2.4, split seed 0 | **the threshold is unchanged and the PASS is withdrawn as not reproducible across splits**: 0.046308 +/- 0.005062 over five split seeds, with **1 of 5** clearing the bar -- and the one that clears it is the registered seed | Step 7.2. Nothing was done wrong: the seed was locked in advance (`--seed`'s own help says "split seed; LOCKED to H1's 0") and 0.0546 is what seed 0 gives. But the quantity's seed noise (0.0051) is the same size as its distance from its threshold (0.0046), so a single-seed reading could not resolve the comparison it was asked to decide, and seed 0 happens to sit 1.6 sd above the five-seed mean. Re-seeding was impossible until this phase -- `h1_split` samples 300 training points from the order<=2 pool and only that one draw was ever encoded, so every other seed died on a `KeyError`. The other two H1 conditions re-seed cleanly in opposite directions and are NOT affected: `gp_margin_over_ridge` passes at 0.1338 +/- 0.0075 and `spearman_mean_gp` fails at 0.5238 +/- 0.0075 |
| 2026-11-30 | **Step 4.1's `few_step_fidelity` seed count** | recorded with no seed count, which made the gate read as a single-seed decision | **n_seeds = 3**, per-seed 0.0461 / 0.0450 / 0.0245, mean 0.0385 -- **the value is unchanged and the gate still FAILS** | Step 7.2's census. A bookkeeping defect, not a measurement one: `results/pod_ddpm_fixed/h2_ddpm_s{0,1,2}.json` held three seeds all along and the ledger stored their mean without the count. Recorded because the census is only worth running if its findings are acted on in both directions -- this one makes a gate's evidence stronger, not weaker |
| 2026-11-29 | **the DDPM arm's entire Phase 4 result, VOIDED and re-run** | the figures reported in the first Phase 4 write-up (`few_step_fidelity` -0.0079, slope +0.06425, co-primary +0.7599) | **withdrawn as void**; replaced by a from-scratch re-run on the same encode and seeds (+0.0385, +0.05064, +0.6186) | A defect in this project's own model code, not a threshold change. `_ddpm_sample` clipped `x0` -- which it must, since `_abar` is clamped to 1e-5 -- but kept the RAW `eps` for the DDIM update, breaking the identity `x = sqrt(ab)x0 + sqrt(1-ab)eps` that the update assumes for the pair it is handed. The inconsistency accumulates, so MORE steps was WORSE: on a deterministic toy, error relative to target 0.863 (K=4), 0.267 (K=16), **2.198 (K=100)** -- worse than predicting zero, which no correct DDIM sampler can be. Fixed in `a8f7b92` by recomputing `eps` from the clipped `x0`; monotone 0.963/0.335/0.300 after. H2's verdict is unchanged in every component, but the broken sampler was **flattering** the arm on the co-primary (damping the residual toward a strong identity baseline), so the corrected reading is worse than the published one. `model_a.py` was written from scratch in `4aadd4e`, NOT adapted from `protein_dreamer/legacy/`, whose posterior-mean update is immune to this by construction and was never consulted |
| 2026-11-29 | **the DDPM arm's test coverage** | two tests: a gradient exists, and the sampler does not explode | **three correctness tests**, each verified to FAIL on the reintroduced bug: recovers a deterministic residual, more steps is not worse, and the DDIM identity holds for the pair the update uses | A test-design defect that let the bug above reach a GPU run. A boundedness test is not a weak correctness test, it is a test of a different property, and it is structurally incapable of detecting a wrong-but-bounded sampler. Only the step-count test could have caught this one. General rule registered: a sampler test that does not vary K tests the training loss, not the sampler. The flow arm already had the equivalent recovery test; the asymmetry was never noticed |
| 2026-11-29 | *(refuted)* **the registered flow repair, and the claim that the instability was a scheduling problem** | `--shortcut-warmup 5` would give "no explosion, and still a failing arm" | **the prediction is WRONG and the scheduling hypothesis is withdrawn**; the flow arm is recorded as NOT SUCCESSFULLY TRAINED in this project | The repair diverged at **epoch 8**, the first epoch `sc_w` is non-zero, at `sc_w = 0.042` -- 1/24 of the registered weight -- after five epochs of finite, falling loss. `dyn` 102.65 -> 4.9e21 in one epoch. The epoch-8 confound with `w` reaching 1.00 is resolved by the no-shortcut diagnostic, which reached `w = 1.00` at the same epoch and fell monotonically to 47. So the bootstrap destabilises whenever it is active, not merely when active early. Recorded as a suspected implementation problem rather than a tuning question, since a genuine arithmetic bug was found in the sibling arm the same day; the mechanism is unbounded by construction (off-path target at `x_mid = xs + d*v1`, no Lipschitz constraint, no EMA target network). The arm is an honest limitation of this implementation and may NOT be reported as evidence about flow matching or about generative dynamics |
| 2026-11-29 | **`candidate_diversity_ratio`'s statistical power** | `>= 1.10`, applied to arm means | *no change to the threshold*; the seed noise is now reported beside it and the condition is flagged **UNDERPOWERED** | B's three seeds give 1.2577 / 0.7735 / 1.0003 -- a seed sd of **19.6% of the mean** against a 10% required gap, so the clause cannot resolve the effect it tests. Deliberately NOT relaxed: it decides as registered, and it changes nothing here because both arms score below 1.0 rather than marginally above 1.10. The flag exists for the case that did not happen -- a 1.12 would have been a registered PASS the data could not support |
| 2026-11-29 | **`few_step_fidelity`'s reference step count** | `K = 128` for every arm | **capped at the arm's own ladder** (`min(128, ddpm_steps)`, so 100 for the DDPM arm; unchanged for flow) | A defect, not a threshold change. The DDPM sampler strides a fixed ladder of 100 noise levels, so `linspace(99, 0, 128).long()` repeats indices and the reference re-noises at levels it already left -- it is not a finer traversal of the same path and so not a gold standard to compare K=4 against. The 0.95 bar is untouched. The DDPM arm's reading of -0.0065 was taken against the uncapped reference and is re-measured eval-only. `tests/unit/test_eval_h2.py` pins the cap and proves the index repetition |
| 2026-11-29 | **where the co-primary `reward_corr_vs_measured` is read** | the deepest `k` present | the deepest `k` with **>= 100 chains**, with the full k-profile and chain counts printed | A defect, not a threshold change. At the deepest k, `build_chains` finds 1-2 chains on PHOT; a correlation over one point is 0.0 by construction and over two is +-1.0. The run reported B at **0.000** and the DDPM arm at **+1.000** on exactly that basis, so the number H2's verdict rests on was noise **in A's favour**. Disclosure: the 100-chain floor was chosen after seeing n=1 produce 0.0, so the ordering is not pre-specified; it corrects an undefined statistic rather than selecting an outcome, and B leads A at every k with a real chain count. `tests/unit/test_collect_h2.py` pins all four cases |
| 2026-11-29 | **a diverged arm's verdict** | `statistics.pstdev` raised `AttributeError` on `inf`/`nan` and killed the collector, so NO arm got a verdict | **reported as `DIVERGED`, fails H2, and flagged as an optimiser instability rather than as evidence against generative dynamics**; finite arms still score | A defect. The `flow` arm diverged on all three seeds at full scale and the distinction matters more than the verdict: "A loses" and "my optimiser blew up" support completely different write-ups. The repair, the discriminating diagnostic and the prediction for the repaired arm are all registered above **before** the re-run |
| 2026-11-29 | *(rejected)* **a decodability-based replacement for the rank clause** | `rank_preserved_vs_input` mean >= 0.70, min >= 0.50 | *no change* -- the replacement is **discarded** | Proposed because effective rank measures spectral FLATNESS, not information, so a lossless rescaling can read as collapse. Registered with the condition that would kill it: admissible only if it FAILS the runs already known to have collapsed. It passed four of six, including `Q8WTC7` at latent effective rank **1.47** decoding its 1280-d input at R^2 0.892 with every leading PC recovered. Least squares is scale-blind and effective rank is not, so the registered metric is the better instrument -- a conclusion against the change I was trying to make. `tests/unit/test_collapse_probe.py` pins it |
| 2026-11-29 | **Step 3.2 recorded as a FINAL FAIL, and Phase 4 proceeds anyway** | a blocking gate | **still FAIL, not reclassified**; Phase 4 may use the model, and the claim "the latent does not collapse" is NOT available to the project | Five architecture arms were run and none passes; the measured frontier shows preserved rank is **anti-correlated** with one-step accuracy and reward fit across five configurations and two assays, so the proxy cannot be satisfied together with the capability it stands in for. Steps 3.3/3.4 measure that capability directly and pass. The objection that this is how gates are made meaningless is recorded in full at the decision, and H4's negative-control condition is designated as the consequence check: if it trips, this decision is the first explanation to test |
| 2026-11-29 | **Step 3.2's collapse gate, STRENGTHENED** | `rank_preserved_vs_input` mean >= 0.7 and min >= 0.5 | *the same*, **AND** `one_step_vs_identity` mean <= 0.25 and max <= 0.5 | The rank clauses are one-sided and a model that has learned nothing clears them: `scripts/where_rank_dies.py` measures the adapter preserving 0.71-0.79 of the input rank at RANDOM INITIALISATION on four assays. A rank number alone can be manufactured, so the gate certified that structure survived without requiring that anything was learned. The new clauses are calibrated on numbers already in hand -- the `--latent-norm` configuration measures mean 0.089 and max 0.176 across six assays -- so they are set at a level already achieved and can only make the gate HARDER. Registered before the arms that are meant to pass it were run. The registered baseline fails the new clauses outright, at CAPSD 1.000 |
| 2026-11-29 | *(withdrawn)* **the claim that 0.70 was mis-calibrated** | recorded 2026-11-28: the bar was derived from pooled input rank 6.6 and applied to per-residue rank 26-70, so ~48 directions were being demanded | *withdrawn* -- 0.70 is close to what a random projection of this data achieves (0.71-0.79) and is a reasonable bar | Withdrawn against my own interest. The argument was mine, it favoured me, and the measurement that settles it says the opposite: the untrained architecture already clears 0.70 on all four assays tested, so the threshold is reachable and the failure is optimisation, not calibration. Both the original argument and this withdrawal stay on the record |
| 2026-11-29 | **the latent LayerNorm, ADOPTED into the architecture** | a reported deviation, off by default | part of the architecture for the per-residue model | Owner's decision, taken on the seven-assay evidence: without it the registered design trains a CONSTANT reward head on four of six planning assays (GFP, Q6WV12, Q8WTC7 reward MAE 0.0 or 1e-10; CAPSD's latent diverges to ~1e12 at effective rank 1.0). It is not a tuning improvement but the difference between a model that trains and one that does not. It does NOT by itself pass Step 3.2, and that is unchanged |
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

---

## Amendment 2026-12-02 — Phase 9 and the metric it exposes

Phase 9 was added to `plan.yaml` **after** Phase 8 concluded. It is an addition rather than
a revision: no registered threshold was edited, H1–H4 are untouched, and every verdict
recorded before this date stands as recorded. It is logged here because one of its findings
bears directly on how the pre-registered gates should be read.

**What was added.** Five steps, seventeen experiments, 1,237 recorded runs, prompted by the
instruction to fix the reward model. Verdicts: 9.1 `go`, 9.2 `go`, 9.3 `rescope`,
9.4 `rescope`, 9.5 `go`.

**The finding that bears on this file.** H1's gate is **global Spearman**. Phase 9 measured
that global Spearman *selects the wrong model class* for design: on GB1 the additive model
wins on ρ by 0.196 and loses on precision@100 by 3×, reproduced on 6 of 9 real-landscape
cells, and at its most extreme on HIS3 where ρ = 0.83 coincides with precision at chance.

**This is not a reason to change H1's threshold, and it has not been changed.** A threshold
edited after seeing results is a rationalisation, and that rule has held since 2026-10-27.
H1 remains scored exactly as registered, and its `rescope` verdict stands.

What is recorded instead is a **reading instruction**: H1's pass at 0.574 and H4's failure
are not in tension, because they measure different quantities. Any future gate on a quantity
a planner consumes should be stated in **precision@k**, and Phase 9 supplies the conversion —
ρ 0.50 ≈ precision@100 0.11, ρ 0.80 ≈ 0.35, ρ 0.95 ≈ 0.67, near-invariant in the number of
sites (`results/precision_translation.md`).

**A second reading instruction, about the landscapes rather than the metric.** Every
combinatorially complete landscape registered here varies at most four protein positions,
and `results/dimension_sweep.md` locates the crossover where planning starts to pay at about
**eight**. H4's negative result is therefore scoped more narrowly than this file originally
implied: it is evidence that planning does not help *at four variable positions under this
oracle accounting*, which is not the same claim as planning not helping. The registered H4
outcome is unchanged; its interpretation is bounded.

**Predictions registered before their runs and scored afterwards**, including the three that
failed, are tabulated in `results/claim.md` §A2.4.

---

## Amendment 2026-12-02 (b) — Phase 12.1, registered before the run

Phases 10 and 11 were **not** pre-registered, and all three documents say so. This step is,
genuinely: the predictions below are committed in a commit that **precedes** the one
carrying any number from `scripts/wm_perpos.py`, and `git log --follow` on the two files
shows the order. Nothing in H1–H4 is touched.

**Why there is a step at all.** `results/wm_inv_probe_d128.md` refuted the mechanism this
project had written down for Phase 10's central negative. The replacement is a measurement,
not a story: the inverse-dynamics anchor's held-out accuracy is **at chance** — 0.034 against
1/32 = 0.031 for position, 0.054 against 1/20 = 0.050 for residue, in every seed — because
its head reads a **mean-pooled** latent and averaging over 32 sites destroys the positional
information its own task requires. The anchor contributes the gradient of an unsolvable
objective. That is a plumbing defect, and while it stands the Phase 10 negative is open to
the objection that the proposal's idea was never given a head able to express it.

**The intervention.** Give the auxiliary heads the per-position latents the encoder already
produces, and change nothing else. The reward head's mean pooling, the encoder, the
parameter budget, the data, the optimiser, the epochs and the seeds are all held fixed; the
per-position inverse head is *smaller* than the pooled one it replaces (71,189 against
79,156 parameters at d = 128), so a gain cannot be bought with capacity. Grid: 12 arms ×
{d = 64, 128} × 5 seeds = 10 independent cells per arm.

| # | Prediction | Threshold |
|---|---|---|
| **P1** | The per-position inverse head **learns its own task** | held-out position accuracy **> 0.10** (chance 0.031; ~3× chance, a judgement) in a majority of the 10 cells |
| **P2** | Given P1, the **harm is reduced** | mean Δprecision@100 (`inv-pp` − `direct`) **> −0.057**, the measured value for `inv` − `direct` |
| **P3** | **Strong form**: the anchor becomes useful | `inv-pp` beats `direct` on precision@100 in a **majority of the 10 cells** |

**How each outcome reads. Fixed now so it cannot be chosen after the fact.**

- **P1 fails** → per-position latents do not make the anchor's task learnable either. Phase
  10's negative stands and strengthens: the objective is the problem, not the plumbing.
- **P1 holds, P3 fails** → the anchor's task becomes learnable and *still* does not pay.
  This is the **strongest available form of the negative**, because the fix this project's
  own diagnostic named has been applied and measured. Phase 10's conclusion stands with its
  mechanism corrected.
- **P3 holds** → Phase 10's negative was an artifact of the auxiliary plumbing, not evidence
  against the proposal's objective. §11.1 must be relabelled, and the headline "the inverse
  anchor hurts" **withdrawn** and replaced with "the inverse anchor hurts when its head
  reads a mean-pooled latent".

**Registered secondary comparisons**, reported either way and not gating: `dyn-pp` vs `dyn`
(the dynamics head has the same defect — its delta is broadcast identically to every
position, so it cannot represent *which* position changed); `inv-pp-grad` (whether detaching
the target latent is a second culprit); and `direct-attn` / `inv-pp-attn`, a 2 × 2 with the
reward head's pooling, which asks whether a per-position anchor can pay while the reward
head still reads a mean.

**Pre-committed harness check.** Four arms (`direct`, `inv`, `dyn`, `both`) construct no
per-position module, so `torch.manual_seed(seed)` followed by `System(d)` consumes an RNG
stream identical to `wm_thesis.System(d)`. They must reproduce the committed ablation
numbers **to the digit**; `scripts/wm_perpos.py --verify` asserts it and the report prints
the table. If they do not reproduce, this experiment is not arguing with the result it
claims to be arguing with, and no conclusion above may be drawn.

### ✅/❌ OUTCOME, 2026-12-02 — Phase 12.1 scored

Run after `dacf0d6`, on an L40S, 12 arms × {d = 64, 128} × 5 seeds = 120 fits. No threshold
was edited. Full report: `results/wm_perpos.md`; narrative in `RESEARCH_PLAN.md` Phase 12.

**Harness check: 24 of 24 reproducing cells match the committed ablation to the digit**, so
the conclusions below are admissible. (The check is hardware-dependent: the same code on a
GTX 1650 returns `direct` d=128 seed=0 as 0.130 against the L40S's 0.140. The grid was
therefore run on matching hardware, and a separate local cell confirms the *pattern* rather
than the digits.)

| # | threshold | measured | verdict |
|---|---|---|---|
| **P1** | held-out position accuracy > 0.10 in a majority of 10 cells | **0.926** mean, **10/10** cells | ✅ **PASS** |
| **P2** | mean Δprecision@100 > −0.057 | **−0.037** | ✅ **PASS**, on the letter only — see below |
| **P3** | `inv-pp` > `direct` in a majority of 10 cells | **1/10**, p = 0.021 | ❌ **FAIL** |

**P2's pass carries no evidence.** It was registered against the ablation's measured −0.057
and −0.037 clears it, but the comparison it stands proxy for — the same anchor with and
without the fix — is +0.012, 6 of 10 cells, sign test p = 0.754, Wilcoxon p = 0.262. Making
the task learnable produced no detectable change in the harm. Recording this rather than
banking the pass is the point of writing the threshold down beforehand: a threshold can be
cleared by a null result, and P2's wording did not guard against that. **No edit is being
made** — the rule since 2026-10-27 is that a threshold is never changed after seeing results
— but any future restatement of this prediction should compare against the *unfixed arm*,
not against a number carried over from another grid.

**The registered reading of P1-holds-P3-fails applies, verbatim:** the anchor's task becomes
learnable and still does not pay, which is the strongest available form of the negative,
because the fix this project's own diagnostic named has been applied and measured. Phase 10's
conclusion stands; its *mechanism* is corrected for the second time, and §13.3 declines to
assert a third.

**Secondary comparisons, all registered, all reported:** `dyn-pp` vs `dyn` +0.012 (7/10,
p = 0.344) — the only arm in the grid with a positive mean against `direct`, and not
significant; `inv-pp-grad` vs `inv-pp` +0.019 (6/10, p = 0.754) — the detached target is not
a second culprit; `direct-attn` vs `direct` −0.017 (3/10) — attention pooling in the reward
head does not help; `inv-pp-attn` vs `direct-attn` −0.031 (**0/10**, p = 0.002) — the anchor
loses even when the reward head can read positions.

**Predictions registered before their runs now stand at:** three failed in Phase 9 (tabulated
in `results/claim.md` §A2.4), and here one failed (P3) and two passed (P1, P2), with P2's
pass annotated above as uninformative.

---

## Amendment 2026-12-02 (c) — Phase 13, five experiments registered before any of them runs

Phase 12 established the pattern this amendment follows: predictions committed in a commit
that contains **no results**, with the reading of every outcome fixed in advance so it cannot
be chosen afterwards. `git log --diff-filter=A` on the five result files will show them first
appearing in a **later** commit than this one. Nothing in H1–H4 is touched.

**Why these five and not the plan's six stages.** The user's `extensive_research.md` proposes
a six-stage re-investigation of the proposal's main idea. Audited against the record, four of
its six stages are already answered — mean pooling versus per-residue latents by Phase 12
(pre-registered), the latent dimension sweep and the frozen-feature question by Phases 9 and
10, precision@K over global ρ by Step 9.2, and its own final success criterion by Step 10.3.
Re-running those would spend compute to re-derive conclusions the project already holds. What
survives the audit are five questions the project **named and did not answer**. Those are
registered here. The scripts are committed alongside this amendment; only tiny smoke runs
(1–2 epochs, CPU, degenerate sizes) have been executed, and those cannot inform any
prediction below.

**One shared honesty note.** Potts couplings are exactly pairwise, so an order-2 kernel is a
**correctly specified** model of a Potts landscape. Step 11.2 established that a synthetic
benchmark of this kind cannot measure misspecification. Potts therefore appears below only as
a **control or a ceiling**, never as the primary evidence for a claim about real proteins, and
E1 carries a real-protein arm for exactly that reason.

### E1 — Does a mutation-conditioned latent model generalise to unseen mutation orders?

`results/claim.md` row 11 already names this as the one experiment that would change the
project's answer: *"a surrogate that beats ridge+count by more than +0.019 on held-out
order ≥ 3"*. Training sees orders 1–2 only; the test is stratified by order so no arm can be
credited for interpolating. **HIS3 is primary** (168 singles + 1,475 doubles to train on,
order 3–28 to predict — the real regime, and real misspecification); Potts is the control.

| # | Prediction | Threshold |
|---|---|---|
| **E1.1** | No world-model arm clears the bar the project set for itself | **no arm** beats `additive+count` by **> +0.019** in Spearman on held-out order ≥ 3 on HIS3, in a majority of 5 seeds |
| **E1.2** | Composed latent transitions degrade with order | rollout error against the **fixed** wild-type reference **increases monotonically** across the order strata 3, 4, 5–6, 7–8, 9+ |
| **E1.3** | The per-position dynamics head is no worse than the broadcast one | `dyn-pp` ≥ `dyn` in mean Spearman on order ≥ 3 |

- **E1.1 holds** → the project's own stated decisive experiment returns a negative, on a real
  protein, pre-registered. That is the strongest statement the project can make about its
  central idea, and it supersedes row 11 of `claim.md` with a measurement.
- **E1.1 fails** (some arm clears +0.019) → **the single most important result in the
  project**, and it reopens H1. The claim must be rewritten: latent dynamics buy high-order
  generalisation that ridge+count does not. Report the arm, the margin and the seed count
  prominently, and re-run at 10 seeds before claiming it.
- **E1.2 fails** (error flat or falling in order) → the transition model is not compounding
  error, which would make rollout depth cheap and contradicts Step 10.2's frontier. Diagnose
  before reporting: a flat curve is more likely a normalisation bug than a finding.

### E2 — Does the reward model recognise reciprocal sign epistasis?

Steps 5.1/5.2 showed the **planner** crosses reciprocal sign epistasis. Nothing ever asked
whether the **reward model** ranks such combinations correctly, and that is the mechanism by
which a world model could beat an additive one. Every arm trains on singles only. The metric
is recall of true RSE doubles at N = the true count, inside a set where **every** member has
both singles deleterious by construction.

**Correction made before running, from the test suite.** It was tempting to register that an
additive model scores zero here by construction. It does not: among both-deleterious pairs it
ranks the mildest singles highest and RSE doubles are enriched there, which
`test_the_additive_baseline_is_a_real_competitor_on_the_rse_metric` pins. The metric therefore
measures **lift over additive**, not lift over zero.

| # | Prediction | Threshold |
|---|---|---|
| **E2.1** | Every arm beats chance on RSE recall | `rse_lift` **> 1.5** for `direct` and for `additive`, confirming the metric is readable |
| **E2.2** | No world-model arm beats the additive baseline | **no arm** exceeds `additive+count`'s RSE recall by **> 0.05** in a majority of 5 seeds |
| **E2.3** | The anchor does not help here either | `inv-pp` ≤ `direct` on RSE recall, consistent with Phases 10 and 12 |

- **E2.1 fails** → the metric is unreadable at this landscape's RSE prevalence and **no E2
  conclusion may be drawn**. Report it as a failed measurement, raise `BD_COUPLING`, re-run.
- **E2.2 holds** → the world model does not buy the one thing an additive model structurally
  cannot do, which is the sharpest negative available about its representation.
- **E2.2 fails** → a genuine positive, and the first mechanism-level advantage found for the
  proposal's objectives. It must be replicated at 10 seeds and on a second landscape before
  it is claimed.

### E3 — Which anti-collapse mechanism, judged on prediction and rollout rather than rank?

SIGReg was never run against its alternatives under matched architecture, data, compute and
seeds. Step 7.1 measured an EMA target **once**, at +0.0893 on `rank_preserved_vs_input` —
and `results/ablations.md` flags that run as one seed, one assay, recorded in prose. Rank is
also the wrong criterion: it is the metric whose ratio form is unbounded above and that
Step 3.2 had to be re-scoped around.

**Selection rule, fixed now.** A mechanism is preferred only if it improves **one-step latent
error and rollout** and does **not** cost precision@100. Effective rank and latent variance
are diagnostics and are **explicitly not** selection criteria.

| # | Prediction | Threshold |
|---|---|---|
| **E3.1** | The `none` arm collapses | `effective_rank_ratio` for `none` **< 0.5**, the Step 3.2 gate's own bar |
| **E3.2** | Stop-gradient alone is sufficient for rollout | `sg` within **0.10** of the best arm on `rollout_k8_vs_fixed_ref` |
| **E3.3** | No mechanism pays for itself on precision | **no arm** beats `direct` on precision@100 in a majority of 10 cells |

- **E3.1 fails** (`none` does not collapse) → the anti-collapse machinery is unnecessary **in
  this architecture**, which would be a real simplification and must be stated as such rather
  than buried. Note the scope: 32 sites, 4,000 reads.
- **E3.2 fails** → one mechanism genuinely beats stop-gradient on rollout. Name it, and note
  that the proposal specified SIGReg without testing the alternatives.
- **E3.3 fails** → an anti-collapse mechanism improves the quantity a planner reads, the
  first such result in the project. Replicate before claiming.

### E4 — Does rollout fidelity decay with sequence length, holding everything else fixed?

`RESEARCH_PLAN` "What remains" item 11: nine-step rollout holds on a 118-residue protein and
collapses on a 735-residue one, at every SIGReg weight, and **not** through memorisation —
the collapsing one had 89% of its chain edges in training and the holding one 5%. Two real
proteins differ in everything at once; a synthetic sweep varies only L. The `fixed-per-site`
arm scales the training budget with L, to separate "longer" from "fewer reads per position".

| # | Prediction | Threshold |
|---|---|---|
| **E4.1** | Length alone reproduces the collapse | `reward_corr_rollout_vs_encoder` at k = 9 **falls monotonically** in L over {32, 64, 128, 256} under `fixed-budget` |
| **E4.2** | Reads per site is part of it | the fall in E4.1 is **smaller** under `fixed-per-site` than under `fixed-budget` |
| **E4.3** | One step stays accurate at every length | k = 1 correlation **> 0.9** at every L, so any decay is compounding and not a broken single step |

- **E4.1 holds** → length is sufficient to produce the real-protein observation, and item 11
  closes with a mechanism. State the scope: synthetic, pairwise couplings.
- **E4.1 fails** → length is **not** the mechanism, and the CAPSD/PHOT gap is about something
  else — alphabet usage, coupling structure, or assay noise. Item 11 stays open, re-pointed,
  and the "length is the obvious suspect" line in the plan must be withdrawn.
- **E4.2 fails** (the fall is the same or worse per-site) → length matters beyond data
  density, which is a stronger and more surprising version of E4.1.

### E5 — Is the anchor's harm carried by the encoder gradient?

Phase 12 ruled out both mechanisms this project proposed and named exactly one arm that would
separate what remains: train the inverse head on latents detached at **both** ends, so the
anchor's gradient never reaches the encoder. `test_detaching_both_ends_denies_the_encoder_the_anchors_gradient`
verifies the intervention does what it claims, for both the pooled and per-position heads.

| # | Prediction | Threshold |
|---|---|---|
| **E5.1** | Precision recovers when the gradient is cut | `inv-pp-detach` − `direct` **> −0.010** in mean precision@100 over 10 cells |
| **E5.2** | The head still learns with both ends detached | `inv-pp-detach` held-out position accuracy **> 0.5** (chance 0.031) |
| **E5.3** | The pooled detached arm also recovers | `inv-detach` − `direct` **> −0.010** |

- **E5.1 holds** → the harm travels through the encoder gradient. The anchor **reshapes the
  representation**, and "the optimiser is distracted" is refuted — AdamW is per-parameter, so
  a head receiving gradient cannot perturb the encoder's own update. Phase 12's open question
  closes, and the project can finally state a mechanism it has tested rather than asserted.
- **E5.1 fails** → the harm does **not** travel through the encoder gradient, which would be
  genuinely surprising and would leave only shared-optimiser or capacity explanations. Do not
  assert a third mechanism; report the measurement and say what it rules out. This is the
  third mechanism question in a row, and the discipline of Step 12.1 applies: describe what
  the data constrains, name the next separating arm, and stop.
- **E5.2 fails** → the arm is `direct` with extra parameters rather than an anchor with no
  encoder path, and **E5 is void**. Report as a failed experiment, not as evidence.

### What is held fixed across all five

Architecture, parameter budget, data budget, optimiser, learning rate, epoch count and seeds
are fixed within each experiment; only the named factor varies. Deltas are paired within
`(d, seed)` or `(L, seed)` cells. Significance on paired cells is a **sign test** (`binomtest`)
with Wilcoxon reported beside it, as in Phases 10–12. Five seeds per cell unless a threshold
above says otherwise, and any positive result is re-run at 10 before it is claimed.

### Addendum to E1, registered 2026-12-02 before the step-matched arms run

**A design miss in E1, found while the original grid was still running, and fixed against my
own conclusion.** E1 fixed the *epoch* count at 400. HIS3 has only 1,643 variants at order
≤ 2, so its arms take **2,800** optimiser steps while the Potts control takes **6,400** — and
the baselines they are judged against are closed-form ridge and kernel ridge, which are not
under-trained at all. Step 10.4 held optimiser steps constant for exactly this reason and E1
should have too.

The confound runs **toward** the registered conclusion: under-training makes E1.1's negative
*easier* to obtain. So the original arms are kept and reported, and a step-matched set is
added at `BD_STEPS=6400`, matching the Potts control. Both are reported side by side.

| # | Prediction | Threshold |
|---|---|---|
| **E1.4** | The negative survives equal optimiser steps | at `BD_STEPS=6400`, still **no arm** beats `additive+count` by **> +0.019** in Spearman on held-out order ≥ 3 in a majority of 5 seeds |
| **E1.5** | More steps help the arms in absolute terms | mean Spearman on order ≥ 3 is **higher** at 6,400 steps than at 2,800 for `direct` |

- **E1.4 holds** → E1.1's negative is not an artifact of under-training, and the comparison
  against a closed-form baseline is fair. This is the reading the write-up should use.
- **E1.4 fails** → the original E1.1 negative **is** an under-training artifact and must be
  withdrawn, with the step-matched numbers replacing it as the headline.
- **E1.5 fails** (more steps do not help) → the arms were already converged at 2,800 steps,
  which also disposes of the confound, by a different route. Report which.

### Addendum to E2, registered 2026-12-02 before the larger-budget arms run

**The same class of confound as E1's, found the same way.** Training on singles only is what
makes every test double unseen, and that is the design — but it leaves the neural arms with
**608 reads**, a regime where Phase 9 already established that one-hot ridge wins on
everything. A loss there reads as *data-starved* as much as *cannot represent sign reversal*,
and only the second is interesting.

So a larger-budget set is added: `BD_RSE_EXTRA=3392` appends labelled **random sequences**
(uniform over the space, as `wm_thesis` trains) to the training set, for 4,000 reads total —
the budget every other experiment in Phase 13 uses. No double is ever added, at any budget;
`test_the_extra_training_data_never_contains_a_test_double` enforces it by filtering draws at
Hamming distance ≤ 2 from the wild type. The singles-only arms are kept and both are reported.

| # | Prediction | Threshold |
|---|---|---|
| **E2.4** | The negative survives a matched data budget | at 4,000 reads, still **no world-model arm** exceeds `additive`'s RSE recall by **> 0.05** in a majority of 5 seeds |
| **E2.5** | The extra data helps the arms in absolute terms | `direct`'s RSE recall is **higher** at 4,000 reads than at 608 |

- **E2.4 holds** → the world model does not buy the one thing an additive model structurally
  cannot do, and it is not for want of data. That is the form the write-up should use.
- **E2.4 fails** → E2.2's negative **is** a small-data artifact and must be withdrawn in
  favour of the 4,000-read numbers, with the arm and margin named.
- **E2.5 fails** → the arms were not data-starved at 608 reads after all, which disposes of
  the confound by the other route. Report which one happened.

**A note on the baseline, recorded now because it affects how E2 reads.** On this test set
`additive+count` is *identical* to `additive`, to every digit: every member is order 2, so the
mutation-count feature is a constant and carries nothing. `results/claim.md`'s "+0.019 over
ridge+count" framing therefore does not transfer to E2, and the comparison here is against a
plain additive model.

**Scope narrowing to E1.4, declared 2026-12-02 before those arms ran.** The step-matched
arms run at **d = 128 only**, not at both widths. At 6,400 steps each fit costs 2.3× the
original, and measured from the in-flight rate (~19 min per fit under 13-way contention) both
widths would not have finished inside the window available. d = 128 is the proposal's own
dimension and the one Phase 12 reported. **All five seeds are kept**, so E1.4's threshold — a
majority of 5 seeds — is unchanged; only the per-seed mean is taken over one width instead of
two. The original E1.1 arms keep both widths.

### Second addendum to E2, registered 2026-12-02 before the local-neighbourhood arms run

**E2.4 failed, and the registered consequence is that E2.2's negative is withdrawn. This
addendum is registered to establish what replaces it, and it is registered before the arms
run precisely because the obvious reading favours my own prior conclusion.**

The measured facts, all from the committed shards: at 4,000 reads a world-model arm
(`sig0.1` in four seeds, `dyn-pp` in one) exceeds `additive`'s RSE recall by +0.050 to +0.114
in **5 of 5 seeds**, so E2.4's threshold is crossed. But **every arm's recall fell** when the
extra data was added — `additive` 0.238 → 0.030, and the six world-model arms by 0.003 to
0.045 — so the crossing is produced by the baseline degrading five times further than the
worst neural arm, not by any arm improving. E2.5, registered at the same time as E2.4,
predicted that more data would help `direct` in absolute terms; it fell 0.078 → 0.071, so the
arms were not data-starved at 608 reads. The test set is identical between the two runs
(`n_rse`, `rse_chance` and `epistatic_fraction` match per-seed to four decimals).

That leaves exactly one thing undetermined: whether `additive`'s collapse is caused by the
**volume** of extra data diluting the single-mutation coefficients, or by its **distribution**
— uniform draws sit at Hamming distance ≈ L(1−1/R) ≈ 30 of 32, where a strongly-coupled Potts
landscape is largely floored, while the RSE test set is doubles. `BD_RSE_LOCAL=5` draws the
same 3,392 extra sequences from Hamming distance ∈ [3, 5] instead: same budget, same guard
(no double can enter, by construction rather than by filtering), local distribution.

| # | Prediction | Threshold |
|---|---|---|
| **E2.6** | The collapse is distributional, not volumetric | with 4,000 **local** reads, `additive`'s RSE recall stays **within 0.05** of its singles-only 0.238 |
| **E2.7** | At a matched budget *and* a matched distribution, the negative holds | still **no world-model arm** exceeds `additive`'s recall by **> 0.05** in a majority of 5 seeds |

- **E2.6 and E2.7 both hold** → the 4,000-read flip is a distribution artifact. E2.2's
  withdrawal is then **narrowed**: the negative stands at a matched budget and is withdrawn
  only for uniform-random extra data, which is named as the condition.
- **E2.6 fails** (`additive` collapses on local data too) → the dilution is volumetric, the
  flip is not an artifact of where the data came from, and **E2.2's withdrawal stands in
  full**.
- **E2.7 fails** → a world model genuinely beats the additive baseline at a matched budget
  and distribution on the one task an additive model structurally cannot do. That is a
  **positive** result, it is the first in this line of work, and it becomes the headline of
  E2 with the arm and per-seed margins named.

**Recorded now so it cannot be claimed later as a prediction:** the budget-free statement
that survives both of E2's addenda regardless of how E2.6/E2.7 land is that the best RSE
recall reached by anything in E2 is `additive` on singles (0.238), and the best reached by any
world model at any budget is `sig0.1` at 0.127. Whether that comparison is *admissible* —
the two are trained on different data — is exactly what E2.7 decides, and it is not being
asserted here.

### Amendment 2026-12-03 — the HIS3 diagnostic, registered before it runs

**Why.** HIS3 is the only assay in the equal-read study on which model-guided selection loses to
honestly charged screening, and **every explanation this project offered has been eliminated**:
variable-region size (withdrawn at a standardised coefficient of −0.058), pool-size-over-budget
(losses span ratios 3.26 to 833), library size (PHOT at 167,529 variants wins, HIS3 at 496,137
loses), and mutation-order composition (PHOT has a *higher* mean order and wins; CAPSD shares
HIS3's maximum order of 28 and wins; Q8WTC7 at order 43 wins). `crossover_real.md`'s stated
mechanism, that a pairwise model cannot reach order-28 epistasis, is contradicted by its own
CAPSD and Q8WTC7 cells.

So the paper currently reports an unexplained outlier. This diagnostic tests the one hypothesis
the existing record points at and has never measured directly.

**The hypothesis.** On HIS3 the model is not failing to learn the landscape. It is failing at
the *tail*. Two facts already on record motivate this: HIS3's model reaches a global Spearman
near +0.76 while its precision@100 sits near chance, and `his3_mlp.md` records ρ = 0.83 with
precision at chance. A model whose global ranking is good and whose top-100 precision is at or
below random selection has a ranking that is uninformative *specifically about the top of the
distribution*, which is what a design campaign reads.

**What is measured.** For HIS3 and four controls that the model wins on (PHOT, CAPSD, Q8WTC7,
Olson), on the identical candidate pools the equal-read protocol uses:

| # | Prediction | Threshold |
|---|---|---|
| **H1** | The failure is tail-specific, not global | HIS3's model **global Spearman ≥ 0.5** while its **precision@100 ≤ 1.2× the random-selection rate**, and no control assay shows that combination |
| **H2** | The top of HIS3's distribution is not separated from the bulk | HIS3's top-100 sits **fewer standard deviations above the pool median** than every control's, measured on per-assay standardised fitness |
| **H3** | Feature co-observation does not explain it | HIS3's median order-2 feature co-observation count is **not the lowest** of the five, so sparsity of the pairwise design is not the discriminator |

- **H1 holds** → the finding is that the model learns HIS3 and cannot rank its tail, which is a
  statement about the assay's top end rather than about epistasis or library size. The paper
  reports a located cause rather than an open question, and the eliminations above become the
  argument for it.
- **H1 fails** (global ρ is also poor) → the model simply does not learn HIS3 at all, and the
  question stays open. Report it as open.
- **H2 holds** → gives H1 a mechanism: a thin, poorly separated tail is what a precision@100
  metric cannot recover, and this is measurable in any assay before a campaign starts.
- **H3 fails** (HIS3 *is* the sparsest pairwise design) → sparsity is back as a candidate and
  must be reported as a competing explanation rather than excluded.

**Registered before the arms run.** No diagnostic number existed when this amendment was
committed; `git log --diff-filter=A` on `results/his3_diagnostic.md` and
`data/processed/his3_diagnostic.json` is the evidence. The script
`scripts/his3_diagnostic.py` is committed with this amendment and contains no results.

**Stated in advance:** this runs on CPU against data already on disk. No pod is needed, so there
is no compute argument for preferring any particular outcome.

### Amendment 2026-12-03 (b) — three experiments, registered before any of them runs

**A correction to the third item before it is registered.** It was proposed as "re-running the
headline crossover cells on a clean tree removes the 334-unreadable-provenance caveat". **It
does not, and the proposal was wrong.** The 334 runs with unreadable provenance are tracker
rows from Phases 0 to 9. `results/tracking.db` contains **no run from Phases 10, 11 or 12** —
its rows stop at step 9.5 — so the crossover study was never in the tracker and re-running it
cannot clear a caveat about rows it does not have. What a clean re-run *does* buy is a verified
reproduction of the paper's own headline table, which is what a reviewer wants for a main
result, so it is worth doing on that basis and is registered as such.

#### E-A. Does the metric inversion hold across the benchmark, or only on GB1?

Contribution: the rank-correlation metric these benchmarks report orders model classes
oppositely to the design metric. Currently demonstrated on one landscape. Every one of the 68
assays already carries both Spearman ρ and precision@100 for both the additive (`order1`) and
pairwise (`order2`) model class, so this is a query over committed data and needs no new fits.

| # | Prediction | Threshold |
|---|---|---|
| **A1** | The inversion is the common case, not an exception | the additive class scores **higher ρ** and **lower precision@100** than the pairwise class in a **majority** of the 68 assays |
| **A2** | The inversion is not an artifact of ties or near-ties | in the inverted assays, the median absolute ρ gap and the median absolute precision gap are both **> 0.02** |

- **A1 holds** → the claim becomes a statement about the benchmark rather than about GB1, and it
  is the paper's strongest result. Report the count and the distribution.
- **A1 fails** → GB1 is unrepresentative. The inversion is reported as a case study with the
  count stated, and it stops being a headline.

#### E-B. Does tail separation predict whether modelling beats screening?

The HIS3 diagnostic found that HIS3's top 100 sits 0.89 standard deviations above its pool
median against 1.63 to 2.68 for four controls. **Those four controls were chosen after knowing
HIS3 was the loser**, so the comparison is post-hoc and proves nothing on its own. This computes
the same model-free statistic for **all 68 assays** and asks whether it predicts the outcome.

| # | Prediction | Threshold |
|---|---|---|
| **B1** | Tail separation predicts the model's advantage | Spearman correlation between an assay's top-100 separation and its mean model-minus-screening precision@100 margin is **> +0.30** across the 68 assays |
| **B2** | HIS3 is genuinely extreme, not merely low | HIS3's separation falls in the **bottom decile** of the 68 |
| **B3** | Assays that lose have thinner tails | mean separation among assays with at least one losing cell is **below** the mean among assays with none |

- **B1, B2 and B3 all hold** → tail separation is a pre-campaign diagnostic that predicts
  whether modelling will pay, computable from fitness values before any model is fit. That is
  the paper's most useful contribution and should lead the Results.
- **B1 fails** → HIS3's thin tail is a coincidence of a post-hoc comparison. The tail-geometry
  explanation is **withdrawn**, HIS3 returns to being an unexplained outlier, and the paper says
  so. This is the outcome the registration exists to make reportable.
- **B2 fails while B1 holds** → the relationship is real but HIS3 is not the extreme case, which
  means something else also distinguishes it. Report both.

#### E-C. Do the headline numbers reproduce from a clean tree?

Re-run `scripts/crossover_real.py` at its default configuration to `BD_TAG=_repro`, leaving the
committed results untouched, and compare every (assay, pool, budget, seed, method, model) row
present in both.

| # | Prediction | Threshold |
|---|---|---|
| **C1** | The study reproduces exactly | every row present in both copies matches to **6 decimal places**, since the pipeline is seeded and deterministic |
| **C2** | The working tree is clean for the reproduction | `git status --porcelain` is empty at launch, and the commit hash is recorded with the output |

- **C1 holds** → the paper's main table has a verified clean-tree reproduction and says so.
- **C1 fails** → **this is the most important possible outcome of the three and takes priority
  over the paper.** A seeded pipeline that does not reproduce means at least one headline number
  is not what it claims. Stop and find out why before writing anything further.

**Registered before any of the three ran.** `scripts/metric_inversion.py`,
`scripts/tail_separation.py` and the reproduction invocation are committed with this amendment
and contain no results.
