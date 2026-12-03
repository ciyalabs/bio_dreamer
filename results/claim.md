# Step 8.1 — the claim, Step 8.3 — the rescope, Step 8.2 — the venue

**Hand-written, not generated.** Every number below names the file it comes from, and every
one was read from the committed record rather than from memory. Written **2026-12-01, while
the SIGReg weight sweep's last 15 cells were still running and unread** — for the same
reason the sweep's prediction and Phase 8's execution plan were written before their
results existed. An addendum at the end records whether the sweep changed anything. It is
dated separately so that it can be checked.

---

# Part 1 — Step 8.1: what this paper claims

## 1.1 The registered decision table has no row for what happened

`RESEARCH_PLAN.md` Step 8.1 registered five outcome branches. The observed outcome set
matches none of them.

| hypothesis | registered branches assume | observed | source |
|---|---|---|---|
| **H1** (2.2) | ✓ or ✗ | **re-scoped** | `bdtrack show 2.2`; `data/processed/h1_verdict_step25.json` |
| **H2** (4.2) | ✓ or ✗ | **✗** | `bdtrack show 4.2`; `results/h2_dynamics.md` |
| **H3** (6.2) | *not in the table at all* | **✗** | `bdtrack show 6.2`; `results/h3_policy.md` |
| **H4** (6.3) | ✓ or ✗ | **not decidable as registered**, ✗ where measurable | `bdtrack show 6.3`; `results/h4_planning.md` |
| **no-collapse** (3.2) | *not in the table at all* | **✗** | `results/pooled_vs_residue_gate.md` |
| Step 1.1 | rescope-or-not | **not rescoped** — headroom confirmed | `bdtrack show 1.1` |

Two of the five registered rows are unreachable because they are keyed on H2 and H4
*together with* an H1 that passed cleanly, and H1 did neither. The branch that fits best,
`H1 ✗ → do not write the paper`, is wrong, because H1 did not simply fail: the completed
pipeline clears all four of its clauses. Rounding to it would discard a result.

**So the table gains a sixth row rather than being bent to fit:**

| Outcome | Paper |
|---|---|
| **H1 re-scoped, H2 ✗, H3 ✗, H4 ✗/undecidable, no-collapse ✗, headroom ✓** | **The surrogate, not the search.** The benchmark and the pre-registered ledger are the contribution; the negative result has a mechanism and an upper bound, and the mechanism is located in the fitness model rather than in the planner. |

This is an honest amendment, not a post-hoc threshold change: no threshold was edited at
any point in this project, and the amendment adds a row for an outcome the original table
failed to anticipate rather than moving a bar that a result failed to clear.

## 1.2 The claim, in one sentence

> On real combinatorial protein landscapes, the planning advantage that model-based design
> is supposed to deliver is bounded by **surrogate fitness accuracy**, not by search — and
> the standard planner-versus-baseline comparison cannot tell the two apart.

## 1.3 Why that is a claim and not a shrug

It is bracketed from both sides, by two measurements neither of which is the usual
planner-beats-baseline table.

**The planner is not broken.** On synthetic Potts landscapes it crosses reciprocal sign
epistasis — the exact structure that defeats greedy hill climbing. Step 5.1 `go`, Step 5.2
`go`, 5/5 registered experiments. `results/phase5_synthetic.json`,
`results/phase5_real_ruggedness.json`.

**The search is not the limit.** Step 6.3 priced an enumeration ceiling,
`surrogate_exact`, which bounds *any* planner operating inside the learned surrogate.
**It clears neither decisive H4 bar either.** `optimum_hit_rate_margin_over_best_baseline`
0.00 against a bar of > 0.1 and `best_fitness_margin_over_best_baseline` 0.00 against
> 0.05, over 16 variants. A perfect optimiser inside this surrogate does not beat the
baselines, so no planner can. `results/phase6_h4.json`, `results/h4_planning.md`.

Those two together move the finding from *"our planner did not win"* to *"nothing that
searches this surrogate can win"*. And the surrogate's own accounting says why:

| what was added to the fitness model | margin | registered bar | source |
|---|---:|---|---|
| the whole 266k reward head over `RidgeCV(pooled_embedding ++ mutation_count)` | **+0.019**, and it **loses on median** | — | `RESEARCH_PLAN.md` §2.2; `data/processed/h1_benchmark.json` |
| published MSA-Transformer alignment prior | **+0.096** | > 0.05 **PASS** | `data/processed/gp_reward_zs-msa-transformer.json` |
| ProteinMPNN site/structure kernel (Kermut eq. 1–2) | **+0.021** | > 0.05 **FAIL** | `data/processed/gp_reward_zs-msa-transformer_structkern.json` |
| ProteinMPNN as a scalar mean term | **−0.002** | — | Step 2.4 |

**61% of the reward head's +0.409 was a mutation counter** (within-order ρ +0.161 against
the composite GP's +0.417). The project's own learned representation contributes +0.019 to
a pipeline whose decisive component is a published alignment prior.

And one detail that has to be in the paper because leaving it out would be the dishonest
version: **the single configuration that clears all four H1 clauses contains a component
that failed its own pre-registered threshold.** `gp_structure_kernel` reaches
`spearman_mean` **0.5741** and `frac_assays_beating_null` **0.9091** (10 of 11 assays),
clearing every H1 bar — while `structure_kernel_margin`, the threshold registered to decide
whether that very kernel was worth including, measured **+0.0209** against a bar of > 0.05
and **failed**. The registered primary, `gp_zeroshot_mean`, reaches 0.5247 and misses the
0.55 bar. Source: `data/processed/h1_verdict_step25.json`, `bdtrack show 2.5`.

## 1.4 The contributions, in the order the paper should make them

1. **The decomposition.** Exact enumeration inside the learned surrogate as an upper bound
   on any planner, paired with a synthetic landscape on which the same planner provably
   succeeds. Neither half is informative alone; together they localise the failure. This is
   the methodological contribution and it is cheap to adopt.
2. **The trajectory benchmark and its leakage firewall.** 7 leaks found and excluded, **3 of
   them unanticipated**; 23 firewall tests; 0 residual sequence-level leaks across the
   210-assay training split. The field has no shared way to test whether planning helps;
   this supplies one. `bdtrack show 0.3`.
3. **A pre-registered ledger reported in full.** **33 thresholds across 34 steps, 9 of them
   gates**, read as registered — including the ones that failed, and the ones that turned out
   to be *unreadable* (Step 6.3's depth-filtered TEV optimum is a single mutant, so the
   mandatory scan every method pays for finds it and both decisive margins are identically
   0.00 for everything). Reporting an unreadable threshold as unreadable rather than as a
   pass is itself a finding about how these benchmarks are built.
4. **Negative results with mechanisms, not just failures.**
   - *Latent collapse, and its cause.* At the registered SIGReg weight the latent falls to
     effective rank **1.00–13.96** from inputs of **53.9–90.2**, deterministically across
     seeds (rank sd 0.0001 on CAPSD). **A 30× weight sweep recovers it monotonically**
     — spearman(λ, rank) **+1.000**, 244 seed sd of movement — so the collapse is a
     hyperparameter failure, not an architectural one. See the addendum.
     `results/pooled_vs_residue_gate.md`, `results/sigreg_sweep.md`.
   - *The metric's own confound.* `rank_preserved_vs_input` is a ratio, and mean-pooling
     collapses its denominator 2.97× while raising its numerator only 1.63×. Pooled PHOT
     scores **1.2166** — above 1.0, crediting a latent with more effective rank than its own
     input has. A quantity that can exceed 1 by shrinking its reference is not measuring
     preservation. Both of the project's earlier single-assay readings of this were wrong,
     in opposite directions, and both are reported.
   - *Additive-null accounting on every claim*, which is what caught the +0.019.
5. **The open framework.** Code, configs, seeds, data manifests with hashes, and
   `PREREGISTRATION.md`. See Step 8.4 and `RELEASE.md`.

## 1.5 What the paper must not claim

- **No wet-lab validation exists in this project.** Nothing here is a biological claim.
- **No evidence that a latent world model helps.** H1's pass belongs to GP + published
  prior + structure kernel; the world-model representation's own contribution is +0.019.
- **H2's "B is sufficient" means only "A is not better."** World Model A fails few-step
  fidelity at **0.0385** against a 0.95 bar; B wins by default, not on merit.
- **"Planning does not help" is scoped to this surrogate, these landscapes, and B ≤ 100
  oracle calls** — with the caveat already on the record that the registered greedy baseline
  costs order 10³ calls, so the budget comparison is not symmetric and is reported as such.
- **One encoder (SaProt), ESMFold structures rather than ProteinGym's AlphaFold2 ones**, and
  ProteinMPNN run with `--unconditional_probs_only` where Kermut averages ten decodes. All
  three are deviations from the published setups being compared against, and all three are
  already recorded at the top of `scripts/structure_kernel.py`.

## 1.6 Outline

| § | Content | Backed by |
|---|---|---|
| 1 | The question, and why planner-vs-baseline cannot answer it | — |
| 2 | Related work: the Visani and Wittmann critiques; Kermut; **MULTI-evolve** (*Science*, 19 Feb 2026, DOI 10.1126/science.aea1820) succeeds by *measuring* pairwise epistasis experimentally and extrapolating, reaching the same conclusion from the wet-lab side; **StructEvo** (arXiv 2609.39048) overlaps our GB1/GFP/AAV benchmarks and is not peer-reviewed | §1.6 note below |
| 3 | The benchmark and the leakage firewall | `bdtrack show 0.2 0.3 0.5` |
| 4 | Pre-registration: 33 thresholds, 9 gates, before any model | `PREREGISTRATION.md`, `plan.yaml` |
| 5 | **Is there headroom?** Yes — nonadditive variance fraction up to **0.9723**, greedy optimum hit rate down to **0.00** | `data/processed/epistasis_audit.json` |
| 6 | **Can the surrogate see it?** The accounting of §1.3 | `data/processed/gp_reward*.json` |
| 7 | **Do the latent dynamics hold?** 3.2's collapse at 3 seeds, 4.1's 0.0385 few-step fidelity, and the SIGReg weight sweep | `results/pooled_vs_residue_gate.md`, `results/sigreg_sweep.md` |
| 8 | **Does planning help?** Synthetic ✓ (5.1/5.2), real ✗ (6.2 ρ 0.2443 vs 0.5; 6.3 margins 0.00; 6.4 **0 of 24** horizon cells) | `results/phase5_*.json`, `results/phase6_*.json`, `results/longer_horizon.md` |
| 9 | **The decomposition**: `surrogate_exact` clears neither bar either | `results/phase6_h4.json` |
| 10 | Threats to validity — §1.5 in full, plus the pooled-vs-residue batch-size confound (512 vs 24–128, forced by memory) and the 334 dirty-tree runs | `results/pooled_vs_residue_gate.md`, `RELEASE.md` |
| 11 | What would change the answer: a surrogate that beats ridge+count by more than +0.019 on held-out order ≥ 3 — **run 2026-12-02, pre-registered, and the answer is no.** Best world-model arm is **0.072 behind** `additive+count` on HIS3 (+0.437 vs +0.509), clearing the bar in **0 of 5 seeds**; still 0 of 5 at matched optimiser steps, closest seed +0.016 | `results/wm_order.md`, `PREREGISTRATION.md` Amendment (c) + E1 addendum |

**Literature re-check, discharged 2026-12-01** (cross-cutting item 16, which this project
records as having cost it two of its four original contributions):

- **MULTI-evolve** — Tran, Nemeth, Bartie, Chandrasekaran, Fanton, Moon, Hie, Konermann,
  Hsu. *Science*, issue of 19 Feb 2026, DOI `10.1126/science.aea1820`. Lab-in-the-loop: a
  PLM ensemble proposes beneficial mutations, **pairwise combinations are then physically
  measured**, and 5–7-mutation combinations are extrapolated from the measured epistasis.
  It does not predict the epistatic landscape; it measures a slice of it. That is the same
  conclusion this project reached computationally, arrived at from the opposite direction,
  and it is the strongest available support for the claim in §1.2.
- **StructEvo** — arXiv `2609.39048`, structure-aware RL for directed evolution, evaluated
  on GB1, PhoQ, GFP and AAV. **Preprint; no peer-reviewed venue found as of 2026-12-01.**
  Benchmark overlap with this project is substantial and should be cited as concurrent.
- **Cerebra-Epistasis** — *"From single-sequence structure prediction to protein fitness
  landscape through a composable, epistasis-aware mutation atlas"*, bioRxiv
  `2026.09.24.753701`. **Verified against the preprint's own Results text, not from
  memory** (read 2026-12-01). Two things follow, and they pull in opposite directions.

  **First, it confirms this project's pre-registration.** `PREREGISTRATION.md` grounds H1's
  0.55 bar on a published band of *"ProteinNPT 0.56, MULTI-evolve 0.61, Kermut 0.62,
  Cerebra 0.65"*. The preprint reports exactly that band — 0.65 for itself against 0.62
  Kermut, 0.61 MULTI-evolve, 0.56 ProteinNPT — on its **Low-N 1M/2M → 3M+ benchmark**,
  which it describes as following the low-data higher-order extrapolation setting of
  MULTI-evolve: fewer than 300 single and double mutants for training, unseen higher-order
  combinations for test. That is `PREREGISTRATION.md`'s protocol verbatim. **So the bar
  this project failed was grounded in a band that is traceable to primary sources** — one
  of which, Kermut, this project also reproduced independently at **+0.631** against its
  published **+0.614**. A pre-registered threshold whose grounding and whose nearest
  baseline both check out is the strongest form the negative result can take.

  **Second, the field moved again while this project ran.** Cerebra-Epistasis is a
  published epistasis-aware atlas that does higher-order extrapolation well, and on a
  held-out-2M epistasis benchmark the preprint reports 0.55 against 0.35 for Kermut and
  0.19 for MULTI-evolve. Contribution 1, *"first latent world model for protein
  engineering"*, was already gone; this closes the gap on the positive-result version of
  the claim as well, and is a further reason the benchmark-plus-negative-result paper is
  the right one rather than a consolation prize.

  Two caveats to carry into the write-up. The comparison is across **different assay
  lists** — ours is 11 assays, the Low-N benchmark's is reportedly 10 ProteinGym assays —
  and this project has already measured that matched-list offset at **0.12–0.27** (it was
  quantified and then deliberately not applied, because 0.55 clears unadjusted). And the
  preprint's competing-interests section mentions a **patent application** on the Epistasis
  work, with no licence statement located; that is not a dependency of this release, but it
  matters to anyone who would build on it. Code is listed at
  `xulab-research/Cerebra-Epistasis` with weights at `GongLab-THU/Cerebra-Seq`.

  *Not verified:* the per-assay counts and the held-out-2M figures sit in supplementary
  sections that were not read in full. They are marked here rather than asserted.

---

# Part 2 — Step 8.3: the rescope decision

The registered trigger is a bad Phase-1 result. **Phase 1 was not bad** — Step 1.1 `go`,
headroom confirmed. The trigger that actually fired is downstream: H1 re-scoped and
H2/H3/H4 all failed, with 3.2's gate closed against the project. The registered options
were written for the Phase-1 trigger, and they are still the right three options, so they
are read against the outcome that did occur.

### **(a) Benchmark + pre-registered negative result — TAKEN**

The registered description is *"the honest paper if epistasis headroom is small."* Headroom
is **not** small (0.9723 nonadditive variance fraction), so (a) is taken for a different
reason than registered, and that difference is the result: **the headroom is real and the
surrogate cannot reach it.** Recording the reason the option was taken, rather than only
that it was taken, is what makes the next decision checkable.

### **(b) Pivot to the distribution/library formulation (RQ5) — NOT TAKEN**

It inherits the bottleneck. (b) changes the *objective* — propose a library rather than a
sequence — while keeping the same learned surrogate underneath. §1.3 bounds that surrogate
from above: exact enumeration inside it already fails. A distribution-valued objective over
a fitness model that buys +0.019 over ridge+count hits the same wall, and would do so after
another full phase of work. (b) becomes worth doing *after* a surrogate exists that clears
the §1.6 §11 condition, and not before. It is a next project, not a rescope of these
results.

### **(c) Pivot to MolDreamer or CellDreamer — NOT TAKEN**

The registered rationale is sound — in those domains the dynamics are genuinely temporal,
so a world model has more to predict than a frozen encoder's response to a substitution,
which is precisely the weakness §1.3 measures. But it shares no data, no encoder, no
firewall and no results with this project. It needs its own pre-registration, and taking it
now would abandon a completed, reportable result in exchange for starting over. Recorded as
**the recommended next project**, not as this one's rescope.

---

# Part 3 — Step 8.2: venue

The registered guidance is a workshop first, then a full conference with the benchmark as
the anchor, and an explicit ceiling: no wet lab means no Nature-family venue. All three
still hold, and the ceiling is now confirmed from the outside — MULTI-evolve reached
*Science* **with** wet-lab validation on APEX, dCasRx and an anti-CD122 antibody. This
project has none.

| target | deadline | status | source |
|---|---|---|---|
| **ICLR 2027 workshop** — primary | **1 Feb 2027** (suggested); mandatory accepted-paper notification **26 Feb 2027, 11.59pm AoE**; workshops **29–30 Apr 2027** | **CHOSEN.** 9 weeks out. Fast feedback, correct audience, low cost for a negative result — exactly the registered first target | `iclr.cc/Conferences/2027/CallForWorkshops`, read 2026-12-01 |
| **MLCB 2027** — archival home for the benchmark | not yet published. 2026: submissions **3/5 July 2026**, meeting **16–17 Nov 2026** → expect ≈ July 2027 | **QUEUED.** 8-page full-paper track with an opt-in to a PMLR section (MLCB2025 = PMLR v311); 2-page abstracts are not PMLR-eligible | `mlcb.org`, `mlcb.org/submit`, read 2026-12-01 |
| ICML 2027 | abstract **14 Jan 2027**, paper **22 Jan 2027** AoE; Rio de Janeiro, 31 Jul – 6 Aug 2027 | **REJECTED.** 7 weeks, and the main track is the wrong first venue for a pre-registered negative result | `icml.cc` call for papers / Dates, via search 2026-12-01 |
| ICLR 2027 main track | abstract **18 Sep 2026**, paper **25 Sep 2026** | **PASSED** before this decision was reachable | `iclr.cc/Conferences/2027/Dates` |
| MLSB (NeurIPS 2027) | ≈ Sept 2027 by the 2025 pattern (26 Sep 2025); non-archival | **FALLBACK** if the ICLR workshop route misses | 2025 call, via search |
| Nature-family | — | **OUT OF REACH**, as registered. No wet lab | `RESEARCH_PLAN.md` §8.2 |

### The one open action with a date on it

**ICLR 2027's accepted-workshop list publishes 7 December 2026** — six days from this
writing. The list is not out yet, so the specific workshop cannot be named. ICLR 2026 ran
*Integrating Generative and Experimental Platforms for Biomolecular Design*
(`iclr.cc/virtual/2026/workshop/10000794`), which is the natural target if a 2027 analogue
is accepted. **Action: read the list on or after 7 Dec 2026 and pick the workshop. If no
biomolecular-design workshop is accepted, fall back to MLCB 2027 as primary** — which moves
the deadline from February to roughly July and makes ICML 2027 irrelevant either way.

~~Both chosen targets also accept work that is under review elsewhere or non-archival, so
taking the ICLR workshop slot does not spend the MLCB PMLR option.~~

**Corrected 2026-12-03, from the venue's own pages.** Two errors above.

**There is no MLCB 2027.** `mlsb.io` now reads "MLCB & MLSB ARE JOINING FORCES", with MLCB
and MLSB "coming together as one meeting" as **MLBio**, next edition **2027**. No dates,
call or format rules are published; the site says they will be announced on the MLBio
Google Group. The MLCB row above describes a venue that no longer exists in that form, and
the ~July 2027 estimate is now unanchored. The audience also changes: a merged MLCB + MLSB
room is half structural biology.

**And the PMLR reasoning is wrong.** `mlcb.org/submit` states that the workshop accepts
papers "that are under review or have been recently published in a conference or a journal"
and that "**Such submissions are not eligible for publication in PMLR.**" Accepting such
work is not the same as preserving its archival eligibility. The conclusion only survives
because the workshop paper and the benchmark paper are **different papers**; routing any
single paper through a workshop first would cost that paper the PMLR track. So the rule to
follow is: **do not submit the benchmark paper anywhere before MLBio.** Preprints are
explicitly permitted and carry no such penalty.

---

# Addendum — the SIGReg sweep, read 2026-12-01 07:20 UTC

The 90 cells landed, md5-verified against the pod before it was stopped. **The claim in
§1.2 is unchanged. One of its supporting bullets is not, and it changes in the direction
that makes it stronger.**

## What the sweep found

The control was checked before the curve, as registered. λ = 1 at three seeds reads
**0.3375 / 0.2419 / 0.0929** against the 2026-11-29 single-seed **0.354 / 0.279 / 0.089**,
so the dose-response is about λ and nothing else moved.

| λ | `rank` mean | `rank` min | `one_step` mean | `one_step` max | latent eff. rank | SIGReg stat |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0.3375 | 0.2419 | 0.0929 | 0.2423 | 22.28 | 0.0569 |
| 3 | 0.4383 | 0.3504 | 0.1228 | 0.2505 | 28.38 | 0.0400 |
| 10 | 0.6852 | 0.5860 | 0.1624 | 0.2736 | 43.54 | 0.0239 |
| **30** | **1.2121** | **0.7931** | **0.1801** | **0.2551** | **78.15** | 0.0135 |
| 1 + EMA | 0.4653 | 0.3283 | 0.1242 | 0.1937 | 29.96 | 0.0346 |

**SIGReg was outvoted, not inert.** Spearman(λ, rank) = **+1.000**, rank moves **0.8746**
across the sweep — **244 seed sd** — and SIGReg's own statistic falls monotonically
(spearman −1.000). The registered weight of 1.0 was roughly **30× too small**.

**The prediction registered in `scripts/phase3_sigreg_sweep.sh` was wrong.** It said the
frontier would not pass through the corner where both clauses hold. At λ = 30 all four
registered clauses pass at 3/3 seeds. It is recorded as wrong rather than reinterpreted.

**And the pass does not mean what the gate meant.** `rank_preserved_vs_input` is latent
effective rank over input effective rank, so 1.0 is "carries exactly what it was given". At
λ = 30 the mean is **1.2121**, and two assays exceed 1.0 — **CAPSD at 2.5668** and Q6WV12 at
1.1006. A latent cannot preserve 2.57× what it was given.

**Corrected on a second read.** The first draft of this section said the clause was
"satisfied by overshoot, not by preservation", which implies the pass depends on the
overshoot. It does not: clip every per-assay ratio at 1.0 and the mean is **0.9342**, still
over the 0.70 bar, and the `min` clause passes untouched at 0.7931. **The frontier passes
through the gate's corner robustly.** What the overshoot breaks is *readability*: a statistic
unbounded above reads "pass" both for a latent that preserves its input and for one that
inflates it 2.57×, so it cannot certify **absence of collapse**, which is the only thing a
collapse gate is for. This project already recorded the same pathology from the other
direction, where pooling inflated the ratio by collapsing its denominator; the metric fails
whichever term moves.

Step 3.2 is therefore recorded **`rescope`**: the gate is answerable and the registered
weight was wrong, and the metric that answers it stops meaning what it was written to mean
exactly where it starts passing.

**Followed up 2026-12-01, and it narrows this.** The `rescope` above could have rested on a
second claim — that rank is bought at a cost in rollout not yet measured, since Steps 3.3
and 3.4 were both measured at λ = 1. All 18 cells (λ ∈ {1, 10, 30} × 6 planning assays) were
re-run to measure it. **That cost is not there.** Raising λ costs 1.66× on one-step latent
error, landing at 0.1519 against its own 0.25 ceiling, and costs nothing on the reward axis
— mean reward correlation 0.9876 → 0.9877, mean reward *error* improving 0.2843 → 0.2448.
The operating point is **λ = 10**, the strongest weight whose every per-assay rank figure
stays under 1.0. So this `rescope` stands on readability alone, and the defect is in the
metric rather than the model. Full result in `results/rollout_B.md`.

**The same follow-up found a limit that is not about SIGReg at all.** Rolled out nine steps,
CAPSD's reward correlation collapses from 0.9886 to **0.7240** while PHOT's holds at 0.9747
— and across the three weights that gap moves by at most 0.0077. It is not memorisation
(CAPSD had 89% of its chain edges in training and collapses; PHOT had 5% and holds). World
Model B is not nine-step rollout-capable on the longest protein at any SIGReg weight. This
does not touch §1.2 or §1.3 for the same reason the rest of Phase 3 does not — H2/H3/H4 were
measured on the GP surrogate — but it is the honest ceiling on what B's latent supports.

## What this changes in the claim, and what it does not

**Unchanged — §1.2, and the whole of §1.3.** H2, H3 and H4 were measured on the **GP
surrogate**, not on World Model B's latent. `surrogate_exact` bounds search inside that GP
and is untouched by anything in this sweep. The bracket in §1.3 still closes.

**Changed — §1.4's fourth contribution, the "latent collapse" bullet.** It said the collapse
is "a property of the architecture at this scale, not bad luck". That is now **wrong**, and
the replacement is a better result:

> The registered deterministic world model's latent collapses at the registered SIGReg
> weight, and the collapse is a **hyperparameter failure, not an architectural one**. A
> 30-fold weight sweep recovers rank monotonically, 244 seed sd of movement, with the
> regulariser's own statistic falling in step. What the sweep also shows is that the gate
> written to detect collapse becomes unreadable at the weight that fixes it: above 1.0 it
> reports "preserved" and "inflated 2.57x" identically — so the finding is about both the
> model and the measurement.

That is a stronger contribution than a failure: a diagnosed error with an intervention curve
behind it, plus a metric defect demonstrated rather than asserted.

**Also changed — it resolves a conflict the plan left open.** Step 3.4 recorded `GO` on its
own criterion and then noted: *"this does not override the Step 3.2 FAIL; the two measure
different things and the conflict is the owner's to resolve."* The sweep resolves it. Step
3.3 found one-step dynamics add no error — reward correlation through the *predicted* latent
versus the *true* one agrees to within **0.015 on all six assays** — and Step 3.4 found error
does not compound, PHOT reaching **0.977 after nine composed steps** on chains whose edges
are **96% unseen in training**. Meanwhile 3.2's gate failed. Both readings were correct, and
the sweep says why they can be: **at λ = 1 the latent is low-rank and still supports accurate
one-step dynamics.** Rank preservation and predictive accuracy are not the same property, and
this project measured them separately and got different answers — which is an argument for
measuring both, not for trusting whichever one passed.

**Not changed — the venue and the rescope.** §§2–3 stand. A world model whose latent needed
a 30× weight correction does not convert this into a positive-result paper, and the reason is
§1.3 rather than Phase 3: H4 fails with an *exact* optimiser inside the GP surrogate, so a
better latent in World Model B does not reach the result that would need to change.

## The honest note about order

This addendum was written after the sweep; everything above it was written before, and
committed before, the last 15 cells existed. The claim did not move. The bullet that moved
is named, and the prediction that failed is recorded as failed.

---

# Addendum 2 — Phase 9, the evaluation methodology (2026-12-02)

**Written after seventeen experiments run on 2026-12-01/02, registered in `plan.yaml` as
Phase 9 and recorded in the ledger as 1,237 runs.** They were prompted by one instruction —
*fix the reward model* — and they did not fix it so much as establish that the project, and
the benchmarks it inherited, were measuring the wrong quantity and cannot measure the right
one. Everything below names the file it came from.

## A2.1 What changes in the claim

**§1.2 stands, and gains a second clause.** *The planning advantage is bounded by surrogate
fitness accuracy, not by search* is correct and **under-scoped**. The bound has a second
term the claim does not state: the **size of the variable region**. Planning only pays from
about **eight variable positions** (`dimension_sweep.md`), because a greedy step costs
`n × 19` oracle reads — a 2,000-read budget buys 26 steps at four sites and **one** at
sixty-four. Every combinatorially complete landscape this project holds varies at most
**four**. A negative result measured only there cannot distinguish *planning does not help*
from *planning was not given anything to do*.

**§1.4's contribution list gains one, and it is the strongest.** The field's benchmarks are
biased against the planner by construction. Restricting evaluation to variants somebody
already measured flatters the naive baseline, and it does so **four separate ways**:

| | what the restriction does | evidence |
|---|---|---|
| 1 | makes brute-force greedy cheap (12 reads/step on HIS3 where a real campaign pays 3,249) | `path_constrained.md` |
| 2 | holds the variable region at 3–4 sites, where planning has nothing to sell | `dimension_sweep.md` |
| 3 | makes random *selection* competitive | `his3_active_full.md` |
| 4 | makes random *generation* competitive — a 2× effect reported as exactly zero | `potts_proposal.md` |

The fourth is the cleanest demonstration: the same question gives **1.7–2.2×** on Potts,
where any sequence can be evaluated, and **nothing** on HIS3, where candidates must come
from a measured list. Only the evaluation changed.

**§1.5 gains a line.** Global Spearman — the quantity H1 was gated on — **selects the wrong
model class**. On GB1 the additive model wins on ρ by 0.196 and loses on precision@100 by
**3×** (`reward_precision.md`), reproduced on 6 of 9 real-landscape cells
(`real_landscape_factorisation.md`), and at its most extreme on HIS3 where ρ = 0.83 comes
with precision **at chance** (`his3_mlp.md`). **This is how H1 passes at 0.574 while
`surrogate_exact` finds nothing** — they are different quantities, and the paper should say
so rather than treating the gap as a puzzle.

## A2.2 What does not change

**The H4 result.** `surrogate_exact` still bounds any planner inside the GP and still clears
neither bar. Phase 9 explains *why that was inevitable* on these landscapes; it does not
overturn it.

**The rescope.** This is still not a positive-result paper about a world model. The one
clearly positive finding — adaptive sampling reaching the 6th-best variant of 496,137 where
random reaches the 83rd (`his3_active_full.md`) — is about **choosing what to measure**, not
about a latent world model, and it is demonstrated with an MLP rather than the proposal's
architecture.

**No wet-lab validation**, and the positive results are on synthetic landscapes —
necessarily, since their unmeasurability on real benchmarks is the argument.

## A2.3 What the paper should now claim

The amended one-sentence claim:

> On real combinatorial protein landscapes the planning advantage is bounded by surrogate
> accuracy **and by the size of the variable region** — and the benchmarks the field uses
> hold the second at a value where the first cannot be tested, while scoring the first with
> a metric that ranks models backwards for design.

That is a stronger paper than the original negative result, because it generalises past this
project's models: the metric critique and the four-way baseline flattery apply to anyone
publishing planner-versus-baseline comparisons on ProteinGym-style data.

**What would make it main-track rather than workshop.** Re-evaluate two or three *published*
MLDE methods under honest oracle accounting. The artefact is currently demonstrated with
this project's own baselines, which a reviewer may read as a broken benchmark rather than a
field-level finding. Showing a published advantage shrink or invert is the difference.

## A2.4 Predictions registered and scored

Recorded because three of the five failed, and because the failures moved the conclusion
more than the successes did.

| registered | outcome |
|---|---|
| Raising λ costs one-step accuracy ~1.7×/1.9× | ✅ 1.66× / 1.95× |
| Reward correlation falls at λ = 30 on ≥4 of 6 assays | ❌ 1 of 6; the mean does not move |
| Step 3.4's ratio is flat in k *because the baseline degrades* | ✅ including the stated reason |
| Epistasis transfers where fitness does not (affine-invariant) | ❌ +0.028 against a +0.414 ceiling |
| No λ gives both readable rank and λ = 1's accuracy | ❌ λ = 10 gives both |

And four claims made *during* Phase 9 that its own later experiments killed: planning loses
to greedy (unspent budgets), no dataset is large enough (HIS3 is 171 positions and was
already in the repository), DHFR is a nine-position protein landscape (nine *nucleotides*,
as `DATA_REGISTER.md` already warned), and the limit is model class (an any-order MLP fails
identically).

---

# Addendum 3 — Phases 10 and 11, read 2026-12-02

Two things happened overnight. The item A2.3 named as *"what would make it main-track
rather than workshop"* was done. And the claim A2.3 amended is wrong in the clause it
added, which this addendum withdraws.

## A3.1 Withdrawal: "and by the size of the variable region"

A2.3 amended the claim to:

> On real combinatorial protein landscapes the planning advantage is bounded by surrogate
> accuracy **and by the size of the variable region** — [...]

**The bolded clause is withdrawn.** It rested on `dimension_sweep.md`, where planning's
advantage grew with the number of variable sites on Potts landscapes, and on the
observation that every public benchmark holds that number at 3–4. Both are still true. The
inference that variable-region size *governs* the advantage is not.

`results/crossover_real.md` runs the equal-read protocol on every ProteinGym substitution
assay large enough to support it, with the candidate pool held at a fixed size so the
scoring task is identically sized in every row, and screening charged the model's true cost
(B + 100 reads, since its nominations are unmeasured).

The assays must be split by mutation order before any of it counts as evidence about
design. Of the 68 with at least 5,000 variants, **48 contain single mutants only** — no
epistasis to model, a pairwise kernel reduced to additive, and precision@100 that measures
variant-effect ranking rather than design. Ten are doubles; **ten are genuinely
combinatorial**. Across every assay with more than one substitution per variant — the ten
combinatorial and the ten double-mutant, spanning **4 to 237 variable positions** —
model-guided selection beats honest screening in **91 of the 92 cells measured** (51/52
combinatorial, 40/40 double), and the advantage is uncorrelated with the position count. The
single exception locates the crossover: HIS3 at a 20,000 pool and B = 6,144, where screening
has measured 31% of the pool and wins 0.310 to 0.170. The single-mutant tier, 48 assays
varying 266 to 1,368 positions, is variant-effect ranking rather than design and goes the
same way at 129 of 144. Spearman of absolute precision@100, over all cells:

| | vs variable positions | vs pool/budget |
|---|---:|---:|
| the model's p@100 | −0.095 | **−0.606** |
| random screening's p@100 | −0.031 | **−0.877** |

~~What governs it is the **ratio of candidate-pool size to measurement budget**, which
degrades both methods and degrades screening nearly twice as fast; the **mutation-order
composition of the library**, which sets the ceiling the model can reach at all; and the
**model class**, which matters everywhere except at HIS3's full library, where nothing
matters.~~

**Corrected 2026-12-03. The second of those three is withdrawn and the first is re-scoped.**
Pool-to-budget degrades **both** methods, correlating −0.606 with the model's precision@100 and
−0.877 with screening's, so it governs how hard a cell is and **not** the advantage — the
multi-mutant losses span ratios from 3.26 to 833. Mutation-order composition is refuted by the
data in `results/crossover_real.md`: the model wins **46 of 49** cells at maximum order ≥ 10
across 8 assays, `CAPSD` shares HIS3's maximum order of 28 and wins, `Q8WTC7` reaches order 43
and wins, and `PHOT` has a *higher mean order* than HIS3 and scores 0.530 against HIS3's 0.113
at a matched pool and budget. Library size does not separate them either. **Every explanation
this project has offered for the HIS3 exception is eliminated**, variable-region size included.

What survives is the **model class** — an exact pairwise kernel more than doubles the additive
one-hot ceiling — and the observation that **HIS3 is a single unexplained outlier**, on which
the model's precision runs 0.003 to 0.295 across all twelve of its cells while screening
performs normally. The one hypothesis still standing, that the failure is tail-specific rather
than structural, is registered in `PREREGISTRATION.md` Amendment 2026-12-03 and tested in
`results/his3_diagnostic.md`. There, every method sits on the floor: across additive one-hot, rank-32
factorised and the exact pairwise kernel, at budgets from 96 to 6,144, precision@100 spans
0.000 to 0.016 — nought to one-and-a-half variants out of a hundred. The two independent
runs of the pairwise kernel there disagree by 0.005 (half a variant), which is the scale of
the differences being compared. **So "random screening beats every model-guided method at
171 positions" should not be restated as its opposite either.** The correct reading is that
at a pool/budget of 323 no method, model-based or not, finds anything, and the ordering
among them is noise. The regime, not the ranking, is the finding. GB1-Olson
(55 positions) holds global ρ at +0.92 → +0.90 while its pool grows 16× and its
precision only falls 0.943 → 0.673; HIS3 (171 positions, orders 1–28) sits at ρ +0.77 and
falls 0.110 → 0.017 over the same range.

I reached for the variable-region explanation twice and the measurement refused it twice.
The second refusal mattered more: having assumed pool size was the driver instead, I found
the Potts sweep moving it the *other* way, because Potts couplings are exactly pairwise and
so an order-2 kernel is a correctly specified model that wins at every size tested. **A
synthetic benchmark whose generative process matches the model class cannot measure
misspecification**, which is worth saying plainly about synthetic benchmarks.

## A3.2 The main-track item, and what it found

A2.3's condition was to re-evaluate published methods under honest oracle accounting. Done
in `results/mlde_baselines_small.md`, `_his3.md` and `_kern.md`, with every method given
the same budget of **distinct** reads, charged 100 extra reads when its nominations are
unmeasured, and directed evolution charged for every neighbour it evaluates.

The published advantage did not shrink. It **grew**, and the ranking changed:

- one-hot beats PLM embeddings on precision@100 in **21 of 24** matched (landscape, method, budget) cells, **median 2.5×** *(corrected 2026-12-03: this read "3–6×", which is a range over favourable cells. Across all 24 matched cells the median is 2.54× and the spread is 0.05× to 26×; the 26× cell is 0.052 against 0.002 and is a small-denominator artefact. The win rate is the honest statistic and is the stronger claim, because it covers every cell instead of a chosen few)*;
- adaptive rounds beat the one-shot protocol **4.9×** at identical total reads (0.710
  against 0.146 on GB1 at B = 1,536, exact pairwise kernel);
- the exact pairwise kernel more than doubles the additive one-hot ceiling (0.710 vs 0.320);
- on TrpB4 the zero-shot prior with **zero measurements** beats every method given
  96 *when they use additive one-hot* (0.100 against at best 0.072) — but not when
  they use the pairwise kernel, where `ftmlde` reaches 0.174. The prior-beats-
  measurement reading was a property of the weak regressor, and is withdrawn;
- honestly charged directed evolution reaches ~~0.931~~ **0.9717** `pct` at B = 96 on GB1 — one
  76-read step and a bit — against the 0.9995+ every model-based method reaches there.

  *(Corrected 2026-12-03. The 0.931 figure was wrong in three ways at once and appears in no
  backing file: it is `best_true` — a raw fitness value, not a percentile — on **TrpB4**, at
  budgets 384 and 1,536. GB1's directed-evolution `pct_of_library` at B = 96 is **0.9717**
  over 5 seeds in both `mlde_baselines_small.json` and `_kern.json`. The point the line makes
  survives the correction, with a smaller gap: 0.9717 against 0.9995 for `mlde onehot` and
  0.9997 for `ftmlde onehot`. This is the second figure found in a committed document with no
  source in any result file; the first was `PROJECT_REPORT.md`'s singles tier. Both were
  caught by checking values against their backing files rather than by review.)*

~~So the field-level finding is not "published methods are worse than claimed". It is that
**the published protocol is mispriced and leaves a large margin on the table**: it spends
its whole budget before learning anything, prefers embeddings to the better model class,
and compares itself to a directed-evolution baseline that was never charged honestly.~~

**WITHDRAWN 2026-12-03. The mispricing finding is not ours.** A prior-art check before
drafting found **Li, Yang, Johnston, Gürsoy, Yue and Arnold, *Evaluation of Machine
Learning-Assisted Directed Evolution Across Diverse Combinatorial Landscapes*, Cell Systems
2025, `10.1016/j.cels.2025.101387`** — from Arnold's lab, the group that published the ftMLDE
protocol this project set out to re-price. Their Methods already define the accounting:
`n_total = n_sample + n_test`, with `n_sample = 19 × n_site + 1` **for all strategies** and
`n_test = 96` for MLDE, ftMLDE, ALDE and top96-recomb DE. That is equal distinct reads, the
confirmation charge for unmeasured nominations, and directed evolution charged for every
neighbour it evaluates. They also compare adaptive against one-shot at matched totals, and
report one-hot in the main text with ESM-2 and ESM-2 fine-tuning in the supplement.
**SinhaRoy, Tauber and Künze, bioRxiv `10.64898/2026.11.24.769005`** (25 Nov 2026) likewise
compare 557,143 campaigns at matched total assay budgets. Honest accounting is established
practice in this literature, not a contribution.

**What survives, and it is narrower.** Every landscape in both studies is a combinatorial
library of **three or four** simultaneously mutated sites, so the candidate pool never grows
large relative to the budget and no crossover can exist in their designs. Li et al.'s own
Discussion names the gap — *"the real test of generalization lies in applying these approaches
to a broader range of landscapes"* — and conjectures that for mutations dispersed across a
protein *"we expect simple additive models to be competitive with more complicated
frameworks"*. This project tests that conjecture across 4 to 237 variable positions and up to
496,137 measured variants, and finds the advantage holds in 91 of 92 multi-mutant cells but is
governed by **candidate-pool size over measurement budget** rather than by landscape
attributes, vanishing at a ratio of about **3.3**. It adds that 48 of the 68 usable assays
contain single mutants only, so most of the benchmark cannot address the question, and that
the field's ranking metric **inverts** the ordering of model classes on the design task, which
is why the model-class effect is easy to miss.

So the field-level finding is an **extension with a scope condition**, built on Li et al.
rather than aimed at them. `paper/mlbio2027/PRIOR_ART_ALERT.md` records the quotes and the
full comparison.

## A3.3 The claim, restated

> At equal oracle reads — screening charged the model's own cost of confirming its
> nominations — model-guided selection beats random screening in **91 of the 92 cells** across
> every ProteinGym assay with more than one substitution per variant, from 4 to 237
> variable positions — the single loss locating the crossover at pool/budget ≈ 3.3 — and the advantage is **largest at the smallest budgets**, which is
> the regime a real campaign is in. What bounds it is the ratio of candidate-pool size to
> measurement budget, the mutation-order composition of the library, and the model class —
> **not** the size of the variable region, which predicts absolute difficulty weakly and
> tier-dependently (−0.345 within the combinatorial tier, +0.024 among single mutants
> varying 266 to 1,368 positions) and predicts the *advantage* hardly at all, because both
> methods degrade with it together — and not the architecture.
>
> The benchmarks the field uses obscure every part of this, four times over: by scoring
> with a metric that ranks model classes backwards for design; by charging methods
> unequally for the reads they consume, so that a directed-evolution baseline "given 100
> evaluations" has taken one 76-read step; by scoring against entire measured libraries
> rather than the synthesisable ones a campaign actually ranks, which is the only regime in
> which nothing works; and by drawing conclusions about *design* from assays that contain
> single mutants only — **48 of the 68** large enough to use, where there is no epistasis
> for any model to exploit.

## A3.4 What Phase 10 did to the proposal's own architecture

Separately, and for the first time, the proposal's world model was tested rather than
assumed. See `results/wm_objectives.md`, `wm_planning.md`, `wm_rl.md` and `wm_real.md`.
Those results are reported in `RESEARCH_PLAN.md` Phase 10; the short version is that the
inverse-dynamics anchor costs precision, the full objective stack loses at every SIGReg
weight across three decades, and an actor trained on imagined latent rollouts reaches the
same policy as one trained on re-encoded states at a fraction of the compute — but loses to
exact greedy hill-climbing, which is cheaper still.
