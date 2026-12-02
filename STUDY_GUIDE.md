# Study guide — what to read, in what order, to understand this project deeply

Every path below was checked to exist on 2026-12-01. Sizes are line counts, so you can
budget. Read **top to bottom**: each tier assumes the one above it.

If you only have an hour, read the five files marked ⭐.

---

## Tier 0 — the 30-minute orientation

| file | lines | why |
|---|---:|---|
| ⭐ `RESEARCH_PLAN.md` | 3,919 | **Start here**, at "Where the project stands": what the project is, what it found, the four hypotheses as decided, and what remains. Then read it as the plan it is — every phase, step, experiment and dated verdict in one document. (It absorbed `PROJECT_REPORT.md` on 2026-12-02; that file is gone and its content is here.) |
| `README.md` | 172 | The original pitch: world models for biological design, the three-module vision, the JEPA backbone. Read it to see what was *intended* — then notice how much §3 of the report differs. |
| ⭐ `results/claim.md` | 382 | **The single most important document.** What the paper claims, why that is a claim and not a shrug, the contribution order, and an explicit list of what the paper must *not* claim. Hand-written, every number citing its source. |

> Reading `README.md` against `results/claim.md` is the fastest way to understand this
> project: it is the gap between an ambitious architecture and what survived measurement.

---

## Tier 1 — the method, which is the real contribution

Read these before any result. They are what make the results mean anything.

| file | lines | why |
|---|---:|---|
| ⭐ `PREREGISTRATION.md` | 2155 | H1–H4 with every threshold fixed **before any model existed** (2026-10-27), each grounded in a prior measurement rather than chosen for convenience. **No threshold was ever edited.** Skim the tables; read the rationale for H4. |
| `plan.yaml` | 859 | The machine-checkable form of the same thing. `bdtrack` evaluates every logged metric against it. Read the Phase 3 block to see how a registered **deviation** is recorded (Step 3.4). |
| `DATA_REGISTER.md` | 559 | Every data source, licence, and what it can and cannot train. Opens with **three corrections to the proposal** that the audit forced — e.g. ProteinGym is 72% multi-mutant, not "predominantly single mutants". A good model of how this project handles being wrong. |
| `biodreamer/data/firewall.py` | 262 | The leakage firewall: 7 leaks found, **3 unanticipated**, 23 tests. This is contribution #2 and it is small enough to read in full. |

---

## Tier 2 — the results, in dependency order

Each is self-contained and states its own verdict up front.

| file | lines | step | verdict |
|---|---:|---|---|
| `results/reward_benchmark.md` | 256 | 2.2 — H1 | re-scoped |
| `results/world_model_B.md` | 577 | 3.1–3.2 — the world model and its collapse | — |
| `results/pooled_vs_residue_gate.md` | 113 | 3.2 — **why the collapse metric is broken** | — |
| ⭐ `results/sigreg_sweep.md` | 97 | 3.2 — the 90-cell weight sweep: collapse was a **hyperparameter**, not architecture | rescope |
| ⭐ `results/rollout_B.md` | 67 | 3.3 + 3.4 — the final run, λ ∈ {1,10,30} × 6 assays | 3.3 `go`, 3.4 `rescope` |
| `results/h2_dynamics.md` | 310 | 4.2 — H2, generative vs deterministic dynamics | ✗ |
| `results/synthetic_planner.md` | 494 | 5.1–5.2 — **the planner works**, on synthetic Potts landscapes | go |
| `results/trust_region.md` | 183 | 6.1 — trust region, calibration measured first | go |
| `results/h3_policy.md` | 147 | 6.2 — H3, policy classes | ✗ |
| `results/h4_planning.md` | 231 | 6.3 — H4, **the enumeration ceiling** | ✗ / undecidable |
| `results/longer_horizon.md` | 108 | 6.4 — no advantage at any horizon 4→9 | go |
| `results/ablations.md` · `results/seeds_variance.md` | 179 · 101 | 7.1–7.2 | go |
| `results/RESULTS.md` | 786 | — | **generated** — every step, verdict and run **up to step 9.5**; Phases 9–12's own runs are not in it (see `RESEARCH_PLAN.md`, "Tracking this plan"). Do not edit by hand; `bdtrack export` regenerates it. |

**The two that carry the argument** are `results/synthetic_planner.md` (the planner is not
broken) and `results/h4_planning.md` (the search is not the limit). Read them back to back —
the claim lives in the gap between them.

---

## Tier 2b — the 2026-12-01 reward-model investigation

Seven experiments run in one day on cached data, no GPU. They are the sharpest
self-contained argument in the repository and the best entry point to what the project
actually learned, so read them before Tier 3.

| file | lines | the finding |
|---|---:|---|
| ⭐ `results/surrogate_fidelity.md` | 124 | **The axis is precision@k, not Spearman.** A surrogate whose top-100 holds 5–10 of the true top-100 beats greedy and the additive null; global ρ saturates. The project's GP sits at 0.047. |
| ⭐ `results/reward_precision.md` | 71 | **The bar is reachable with no neural network.** Pairwise one-hot ridge hits 0.227 on GB1. And global ρ *selects the wrong model class* — the additive model wins on ρ by 0.196 and loses on precision by 3×. |
| `results/representation_precision.md` | 34 | **The 650M encoder adds exactly zero** to pairwise one-hot (0.227 → 0.227), and the MSA prior scores 0.000 at the top. |
| `results/cross_protein_precision.md` · `results/proteingym_transfer.md` | 22 · 19 | **Transfer fails**: mean precision 0.002 across seven assays, negative ρ on three. |
| `results/epistasis_transfer.md` · `results/epistasis_adapter.md` | 20 · 43 | A registered prediction — that epistasis *would* transfer, being affine-invariant — **tested and found wrong**. +0.052 against a +0.414 within-protein ceiling; a trained adapter adds +0.017. |
| ⭐ `results/path_constrained.md` | 52 | **The benchmarks are too small to answer the question.** A greedy step costs 76 reads at four sites, so brute force wins; TEV's and ParD3's optima are single mutants, so every method ties. |
| ⭐ `results/dimension_sweep.md` | — | **Where the crossover is.** Potts landscapes scaled past the point enumeration dies: greedy's steps collapse as sites grow while a planner's do not. |

> Read `surrogate_fidelity.md` then `path_constrained.md` then `dimension_sweep.md` in that
> order. The first says what accuracy is for, the second says why the benchmarks cannot
> measure it, and the third says where the regime the project was built for actually starts.

The scripts that produced them are `scripts/surrogate_fidelity_sweep.py`,
`reward_precision_probe.py`, `representation_precision.py`, `cross_protein_precision.py`,
`proteingym_transfer.py`, `epistasis_transfer.py`, `epistasis_adapter.py`,
`path_constrained_design.py` and `dimension_sweep.py`. Each docstring states what it
refuses to infer, and several record a wrong first version rather than deleting it.

## Tier 2c — the 2026-12-02 overnight work: the world model, and re-pricing the field

Two phases run in one night on one rented L40S. Phase 10 tests the proposal's own
architecture for the first time; Phase 11 re-prices published methods and ends by
overturning two conclusions reached earlier the same night. **Neither phase is
pre-registered** — the steps were written alongside the runs — so read them as exploratory.
`plan.yaml` says so in each phase's `honesty:` field.

| file | the finding |
|---|---|
| ⭐ `results/wm_objectives.md` | **The inverse-dynamics anchor is what hurts.** −0.057 precision@100, 0 of 6 independent cells positive, p = 0.031. The full objective stack loses at every SIGReg weight across three decades, so the negative survives the "you did not tune it" objection. Capacity does not rescue it at d = 32…256. |
| ⭐ `results/wm_rl.md` | **Imagination works; the thing it makes cheap is not worth doing.** An actor trained on imagined latent rollouts matches one trained on re-encoded states at a fraction of the compute — and loses to exact greedy hill-climbing, which is cheaper still. Random screening given the actors' own training budget beats the imagined actor. |
| ⭐ `results/wm_planning.md` | **No planning arm improves on the variant it started from** (+5.038 against +5.089), and none comes near the best of a fresh 20,000-variant draw (+5.461) — yet every arm reports `pct of ref` ≥ 0.998, which is the figure a paper would quote. Also: latent rollout beats exact search on the same model at 1/75 the cost, and **beam-8 is worse than greedy** at 7× the cost, 0 of 5 seeds positive — Goodhart's law with a number on it. |
| `results/wm_real.md` | The same arms on HIS3, because retiring a proposal's central idea on a synthetic Potts landscape is too weak a test. |
| ⭐ `results/mlde_baselines_small.md` · `_kern.md` | **Equal reads changes the ranking.** One-hot beats PLM embeddings 3–6×; adaptive rounds beat the published one-shot protocol **4.9×** at identical total reads; honestly charged directed evolution needs ~400 reads to take one step. |
| `results/mlde_baselines_his3.md` · `_his3fact.md` | The same at 171 positions, where the additive and factorised model classes both fail. |
| ⭐⭐ `results/crossover_real.md` | **The headline.** At equal oracle reads — with screening charged the model's real cost of B + 100 — model-guided selection beats random screening in **91 of the 92 multi-mutant cells**, across every one of the twenty ProteinGym assays with more than one substitution per variant, from 4 to 237 variable positions. The single exception locates the crossover: screening wins once it can measure a third of the pool. Variable-region size, the field's usual proxy for difficulty, predicts difficulty weakly and tier-dependently and the *advantage* hardly at all (−0.060 standardised against pool-to-budget's +0.250); pool-to-budget, library composition and model class are what govern it. Read the tiering first: of 68 ProteinGym assays above 5,000 variants, **48 are single mutants only** and cannot test a claim about design at all. |
| `results/assay_composition.json` | The mutation-order census behind that tiering. 48 single-mutant, 10 double, 10 genuinely combinatorial. The reason the headline is not "68 assays". |
| `results/crossover_decomposition.md` | The synthetic control, and why it cannot answer the question: Potts couplings are exactly pairwise, so an order-2 kernel is a *correctly specified* model and wins at every size tested. |

> Read `crossover_real.md` first — it is the strongest single document in the repository —
> then `wm_objectives.md`, then `claim.md` Addendum 3, which withdraws the amendment
> Addendum 2 had made to the project's central claim.

**Three of my own conclusions were overturned in this one night**, each by a measurement
run specifically to test it:

| claimed | refuted by |
|---|---|
| "at 171 variable positions, random screening beats every model-guided method" (cb4ac0b) | the model class was additive; the pairwise kernel reverses it |
| the advantage is governed by the size of the variable region | 20 multi-mutant assays, 4 to 237 positions, 91 of 92 cells favouring the model; standardised coefficient −0.058 |
| the advantage is governed by pool size | at fixed L the Potts ratio moves the *other* way |

The scripts are `scripts/wm_thesis.py`, `wm_planning.py`, `wm_rl.py`, `wm_real.py`,
`mlde_baselines.py`, `crossover.py` and `crossover_real.py`, with mergers `wm_report.py`,
`wm_planning_report.py`, `wm_rl_report.py`, `crossover_report.py` and
`crossover_real_report.py`. Two of them record a bug that changed a conclusion before it
was published: the degenerate latent beam in `wm_planning.py`, and the `crossover*.json`
glob that was folding real assays into the synthetic control's table.

## Tier 2d — the fix the probe named (Phase 12.1, pre-registered)

**Read `results/wm_perpos.md`, then `RESEARCH_PLAN.md` Phase 12.** This is the shortest route
into how the project handles a mechanism it got wrong twice, and the only phase since the
early ones that is genuinely pre-registered — the predictions are in commit `dacf0d6`, which
contains no results.

Phase 10's negative rested on the inverse-dynamics anchor, and §11.6's probe had traced it to
a plumbing defect: the anchor's head reads a mean-pooled latent, so its own task is
unlearnable. That left the negative open to the objection that the proposal's idea was never
given a head able to express it. Step 12.1 gives the auxiliary heads per-position latents and
changes nothing else.

| what to notice | |
|---|---|
| the anchor's task becomes solvable | held-out accuracy 0.031 → **0.926**, 10/10 cells |
| and it still does not pay | `inv-pp` loses to `direct` in **9 of 10** cells, p = 0.021 |
| the harm scales with λ while the task stays solved | −0.007 at λ=0.1, −0.037 at λ=1, −0.101 at λ=10 |
| the pre-committed harness check | **24 of 24** reproducing cells match the ablation to the digit — and only on matching hardware |
| a threshold cleared by a null result | P2 passed; the comparison it stood proxy for is p = 0.754. The pre-registration says so rather than banking the pass |

Both mechanisms the project proposed for this finding are now ruled out, and §13.3 declines
to assert a third — it names the one arm that would separate what remains. The scripts are
`scripts/wm_perpos.py` and the merger `wm_perpos_report.py`, with the premise itself pinned
as a unit test in `tests/unit/test_wm_perpos.py`: on frozen latents the per-position head
recovers the mutated position perfectly and the pooled head stays at chance.

**That one arm was run — see Tier 2e.**

## Tier 2e — the proposal's own ideas, tested directly (Phase 13, pre-registered)

**Read `RESEARCH_PLAN.md` Phase 13, then `results/wm_order.md` and `results/wm_detach.md`.**
Phases 9–12 priced the project's methods against honest baselines. Phase 13 tests the
proposal's central ideas on the terms the proposal set, in five experiments with
**twenty-one** predictions registered in `PREREGISTRATION.md` Amendment 2026-12-02 (c) and
its three addenda — each committed before the arms it governs ran.

| what to notice | |
|---|---|
| **the project's own decisive test, answered** | `claim.md` row 11 asked for +0.019 over ridge+count on held-out order ≥ 3. Best arm lands **0.072 behind**, 0 of 5 seeds, and 0 of 5 again at matched optimiser steps |
| the anchor's harm is located exactly | cut its gradient to the encoder and precision is **numerically identical** to `direct` in 10 of 10 cells. Not reduced — identical |
| a prediction failed in the opposite direction | rollout correlation **rises** with sequence length, 0.63 → 0.91. "Length is the obvious suspect" is withdrawn |
| the anti-collapse machinery is unnecessary here | the do-nothing arm does not collapse (0.598 against Step 3.2's own 0.5 bar) |
| **a vacuous pass refused** | E4.2 compares the size of a fall that did not happen; the scoring code labels it `VACUOUS` instead of banking it |
| **two addenda registered against the registered conclusion** | E1 and E2 each carried a confound that made their negative *easier*. Both were corrected, re-registered before the new arms ran, and reported side by side |
| **a registered threshold that broke** | E2.4 failed. A third addendum was registered to establish what replaces it rather than to explain it away |

The five scripts are `wm_order.py`, `wm_rse.py`, `wm_anticollapse.py`, `wm_length.py` and
`wm_detach.py`, merged by `wm_phase13_report.py`, with 15 unit tests in
`tests/unit/test_wm_phase13.py` pinning the premises — that the test strata are disjoint from
the training orders, that every RSE-set member has both singles deleterious, that detaching
both ends really denies the encoder the gradient, and that the extra training data never
contains a test double at any budget.

**If you read one thing in Phase 13**, read the structural reading at its end: in sequence
design the transition function is known exactly and costs nothing, so a learned latent
transition approximates something already free — and composing it nine times is **worse than
not moving the latent at all**.

---

## Tier 3 — the code

13,372 lines of Python. Read in this order; the first four are the ones that matter.

### The model
| file | lines | what |
|---|---:|---|
| `biodreamer/world_model/model.py` | 352 | **World Model B** — per-residue latents, SIGReg, inverse-dynamics head. The model the whole project turns on. |
| `biodreamer/world_model/collapse.py` | 151 | The collapse metrics, including `rank_preserved_vs_input` — **read this knowing it is the defective one** (unbounded above). |
| `biodreamer/world_model/rollout.py` | 194 | k-step rollout; source of Step 3.4's numbers and of the *second* ratio-against-a-moving-baseline defect. |
| `biodreamer/world_model/transitions.py` | 261 | How transition graphs are built from assay data — explains why some assays reach k=9 and others stop at k=2. |
| `biodreamer/world_model/model_a.py` | 326 | World Model A (flow matching / DDPM). Failed H2; included because the failure is documented. |

### Reward and planning
| file | lines | what |
|---|---:|---|
| `biodreamer/reward/head.py` | 205 | The 266k-parameter reward head that beat `RidgeCV` by **+0.019**. |
| `biodreamer/planning/mcts.py` | 240 | The planner. |
| `biodreamer/planning/policies.py` | 239 | Policy classes compared in H3. |

### Evaluation — unusually important here
| file | lines | what |
|---|---:|---|
| `biodreamer/eval/potts.py` | 416 | Synthetic Potts landscapes with controllable ruggedness — where the planner provably succeeds. |
| `biodreamer/eval/baselines.py` | 266 | The baselines, including the **additive null** that caught the +0.019. |
| `biodreamer/eval/decompose.py` | 277 | Epistasis decomposition / headroom audit (Phase 1). |
| `biodreamer/eval/campaign.py` | 426 | Campaign harness — budgeted oracle calls, the H3/H4 comparison loop. |
| `biodreamer/eval/landscape.py` · `metrics.py` · `hypercube.py` | 350 · 254 · 242 | Landscape loading, metrics, hypercube construction. |

### The tracker
| file | lines | what |
|---|---:|---|
| `biodreamer/tracking/store.py` | 315 | The ledger: every run with its git SHA, dirty-tree flag, variant hash. |
| `biodreamer/tracking/cli.py` | 366 | `bdtrack status / show / compare / verdict / export`. |

> **`biodreamer/protein_dreamer/legacy/`** (5,998 lines) is pre-revision code kept for
> provenance. `ARCHITECTURE_DELTA.md` classifies every module in it. **Do not read it to
> learn the current architecture** — read it only if you need the history.

---

## Tier 4 — reproduction and operations

| file | lines | what |
|---|---:|---|
| `RELEASE.md` | 333 | The reproducibility package (Step 8.4, `done`). |
| `RENTAL_PLAN.md` | 193 | GPU rental discipline — the project's compute ran on rented A40s. |
| `scripts/phase3_lambda_rollout.sh` | 212 | The final run's launcher. Its header carries the **predictions registered before it ran** — a good example of the project's method. |
| `scripts/write_lambda_rollout_report.py` | 192 | Turns the 18 eval JSONs into `results/rollout_B.md`. Its docstring names two things it **refuses to infer**. |
| `scripts/write_sigreg_sweep_report.py` | 405 | Same for the 90-cell sweep; it *computes* the clipped-mean check rather than asserting it. |
| `scripts/` | 97 files | Phase runners (`phase*_pod.sh`), recorders (`record_phase*_tracking.py`), report writers (`write_*_report.py`). |

---

## Tier 5 — the long one

| file | lines | what |
|---|---:|---|
| `RESEARCH_PLAN.md` | 2752 | **The project's spine and its diary.** Every step, its rationale, its verdict, and — the reason to read it — the places where a verdict was later **corrected in place with the reason**. Do not read front to back. Jump to a phase after reading that phase's result document. |
| `proposal.tex` | 1068 | The original proposal. Useful mainly as a baseline for how much the audits changed. |

---

## Three things worth noticing while you read

1. **Corrections are recorded, never overwritten.** The DDPM arm's first numbers were
   withdrawn (broken sampler, re-run from scratch); the Step 3.2 "overshoot" verdict was
   corrected by arithmetic that disproved it; the rank metric was misread twice, in opposite
   directions, and both are reported. Search for "Corrected", "Withdrawal", "a second read".
2. **Thresholds that could not be read are reported as unreadable**, not rounded to a pass.
   H4 is the case: TEV's optimum is a single mutant, so every method scores identically 0.00.
3. **The same defect appears twice, in two different metrics**, and was caught the second
   time because it had been caught the first: a ratio against a baseline that moves. See
   `results/pooled_vs_residue_gate.md` then `results/rollout_B.md`.

---

## A suggested path

**Half a day:** `RESEARCH_PLAN.md` ("Where the project stands") → `results/claim.md` → `results/synthetic_planner.md` →
`results/h4_planning.md` → skim `PREREGISTRATION.md`'s threshold tables.

**Two days:** add Tier 1 in full, all of Tier 2, and `world_model/model.py` +
`eval/baselines.py`.

**A week, to extend the work:** add Tier 3 in full, then `RESEARCH_PLAN.md` phase by phase
alongside each result document, and run `bdtrack status` / `bdtrack show <step>` as you go.
