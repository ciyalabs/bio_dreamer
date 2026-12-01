# Study guide — what to read, in what order, to understand this project deeply

Every path below was checked to exist on 2026-12-01. Sizes are line counts, so you can
budget. Read **top to bottom**: each tier assumes the one above it.

If you only have an hour, read the five files marked ⭐.

---

## Tier 0 — the 30-minute orientation

| file | lines | why |
|---|---:|---|
| ⭐ `PROJECT_REPORT.md` | 242 | **Start here.** What the project is, what it found, what remains. Written to be read first. |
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
| `results/RESULTS.md` | 786 | — | **generated** — every step, verdict and run. Do not edit by hand; `bdtrack export` regenerates it. |

**The two that carry the argument** are `results/synthetic_planner.md` (the planner is not
broken) and `results/h4_planning.md` (the search is not the limit). Read them back to back —
the claim lives in the gap between them.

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

**Half a day:** `PROJECT_REPORT.md` → `results/claim.md` → `results/synthetic_planner.md` →
`results/h4_planning.md` → skim `PREREGISTRATION.md`'s threshold tables.

**Two days:** add Tier 1 in full, all of Tier 2, and `world_model/model.py` +
`eval/baselines.py`.

**A week, to extend the work:** add Tier 3 in full, then `RESEARCH_PLAN.md` phase by phase
alongside each result document, and run `bdtrack status` / `bdtrack show <step>` as you go.
