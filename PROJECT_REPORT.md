# ProteinDreamer — project report

**Compiled 2026-12-01** from the committed record: `bdtrack status`, `results/RESULTS.md`,
and the result documents named inline. Every number cites where it came from. Nothing here
is from memory.

---

## 1. Is the project done?

**The research is done. The paper is not written.** Those are different things, and the
ledger reads `19/34 steps complete`, which is neither.

| | state |
|---|---|
| **All four registered hypotheses decided** | ✅ H1 re-scoped, H2 ✗, H3 ✗, H4 ✗/undecidable |
| **The claim chosen** | ✅ Step 8.1 `go` — `results/claim.md` |
| **Venue chosen** | ✅ Step 8.2 `go` — ICLR 2027 workshop track |
| **Rescope decided** | ✅ Step 8.3 `rescope` — benchmark + pre-registered negative result |
| **Reproducibility package** | ✅ Step 8.4 `done` — `RELEASE.md` |
| **The paper itself** | ❌ **not written** |
| **Open gates** | ✅ **0** |

So there is no scientific question left hanging and no gate blocking anything. What is left
is writing, plus a short tail of bookkeeping and genuinely-skipped work (§8).

**Why 19/34 and not 34/34.** Three different reasons, and only the third is a gap:

1. **Registered experiments deliberately not run, with the deviation recorded.** Step 3.4
   reads 2/4 because `rollout_2step_gb1` and `rollout_his3` were replaced — GB1 is inside
   the leakage firewall and World Model B is per-protein, so neither could be run as
   written. The substitution is dated and registered in `plan.yaml`.
2. **Steps that failed or re-scoped and are closed.** 2.4, 2.5, 4.1, 4.2, 6.2, 6.3 carry
   recorded verdicts. A `no-go` is a completed step, not an unfinished one.
3. **Actual gaps.** Step 2.1's `trainability_screen` was never run. Step 3.1 shows **0 runs**
   although World Model B plainly exists and was trained 18 times on 2026-12-01 — that is a
   ledger gap, not missing work, and it is the one number in the tracker that currently
   misrepresents reality.

---

## 2. What the project set out to do

Apply model-based RL — a learned latent **world model** plus planning "in imagination" — to
protein fitness landscapes, so that a designer can simulate mutation trajectories before
spending real experiments. Architecture: JEPA-style encoder → latent state, a dynamics
predictor, a reward head, and a planner over the latent. See `README.md`, `proposal.tex`.

The project was pre-registered before any model existed: **33 thresholds across 34 steps,
9 of them gates**, fixed on 2026-10-27 in `PREREGISTRATION.md`, with the machine-checkable
form in `plan.yaml`. **No threshold was edited at any point.**

---

## 3. What it found

> **On real combinatorial protein landscapes, the planning advantage that model-based design
> is supposed to deliver is bounded by surrogate fitness accuracy, not by search — and the
> standard planner-versus-baseline comparison cannot tell the two apart.**

This is a **negative result with a mechanism and an upper bound**, which is the only kind
worth publishing. It is bracketed from both sides:

- **The planner is not broken.** On synthetic Potts landscapes it crosses reciprocal sign
  epistasis — exactly the structure that defeats greedy hill climbing. Steps 5.1 and 5.2
  both `go`, 5/5 experiments. (`results/synthetic_planner.md`)
- **The search is not the limit.** Step 6.3 priced `surrogate_exact`, an **enumeration
  ceiling** that bounds *any* planner operating inside the learned surrogate. It clears
  neither decisive H4 bar: `optimum_hit_rate_margin` **0.00** against >0.1, and
  `best_fitness_margin` **0.00** against >0.05, over 16 variants. A perfect optimiser inside
  this surrogate does not beat the baselines, **so no planner can.**
  (`results/h4_planning.md`)

Together those move the finding from *"our planner did not win"* to *"nothing that searches
this surrogate can win"* — and the surrogate's own accounting says why.

### Where the accuracy actually came from

| added to the fitness model | margin | registered bar | |
|---|---:|---|---|
| the whole 266k-parameter reward head over `RidgeCV(pooled_embedding ++ mutation_count)` | **+0.019** | — | *loses on median* |
| published **MSA-Transformer** alignment prior | **+0.096** | > 0.05 | **PASS** |
| ProteinMPNN site/structure kernel | **+0.021** | > 0.05 | **FAIL** |
| ProteinMPNN as a scalar mean term | **−0.002** | — | |

**61% of the reward head's +0.409 was a mutation counter** (within-order ρ +0.161 against
the composite GP's +0.417). The project's own learned representation contributes **+0.019**
to a pipeline whose decisive component is a published alignment prior. This is the finding
the additive-null accounting was built to catch, and it caught it.

---

## 4. The four hypotheses, as decided

| | question | verdict | the number that decided it |
|---|---|---|---|
| **H1** (2.2) | does the reward head beat the literature and the additive null? | **re-scoped** | `spearman_mean` **0.44** vs bar 0.55; but the *completed* pipeline (`gp_structure_kernel`) reaches **0.5741** and beats the null on **10 of 11** assays |
| **H2** (4.2) | does generative dynamics (A) beat deterministic (B)? | **✗ no-go** | `few_step_fidelity` **0.0385** against a 0.95 bar. B wins **by default, not on merit** |
| **H3** (6.2) | does any policy class dominate when uncertainty is miscalibrated? | **✗ no-go** | headline *contradicted* — dominance detected, but the mechanism test `spearman_calibration_vs_policy_rank` = **0.2443** vs bar 0.5 |
| **H4** (6.3) | does multi-step planning beat the strongest baseline? | **✗ / not decidable as registered** | TEV's optimum is a **single mutant**, so the mandatory single-mutant scan finds it and both margins are identically **0.00 for every method** |

**H1's awkward detail, which belongs in the paper.** The single configuration that clears
all four H1 clauses contains a component that **failed its own pre-registered threshold**:
`gp_structure_kernel` passes every H1 bar while `structure_kernel_margin` — the threshold
registered to decide whether that very kernel was worth including — measured **+0.0209**
against >0.05 and failed. Leaving that out would be the dishonest version.

**H4's non-decidability is itself a result.** A benchmark whose optimum is reachable by the
scan every method already pays for cannot discriminate between methods. Reporting that as
*unreadable* rather than as a pass is a finding about how these benchmarks are built.

---

## 5. Phase 3 — the world model, and the last piece of work

Phase 3 built the deterministic world model (B) and nearly killed it twice. Both scares
turned out to be **measurement defects, not model defects**, and that is the phase's story.

**The collapse.** At the registered SIGReg weight the latent fell to effective rank
**1.00–13.96** from inputs of **53.9–90.2**, deterministically across seeds (rank sd 0.0001
on CAPSD). It looked architectural.

**It was a hyperparameter.** A 30× weight sweep (90 cells, 6 assays, 5 arms, 3 seeds)
recovers rank **monotonically**: spearman(λ, rank) = **+1.000**, with 244 seed-sd of
movement, and SIGReg's own statistic falling monotonically as weight rises. The term was
**outvoted, not inert.** The registered λ = 1 was ~30× too small.
(`results/sigreg_sweep.md`)

**But the metric that says so is broken.** `rank_preserved_vs_input` is a ratio and is
**unbounded above**: at λ = 30 two assays read over 1.0 (CAPSD at **2.5668**). A latent
cannot preserve 2.57× what it was given, so above 1.0 the statistic reads "pass" both for a
latent that preserves its input and for one that inflates it. It cannot certify **absence of
collapse**, which is the only thing a collapse gate is for. Step 3.2 is therefore `rescope`.

**The final run (2026-12-01)** re-measured Steps 3.3 and 3.4 at every weight in play —
18 cells, λ ∈ {1, 10, 30} × 6 planning assays, 5.1 h, $3.29 — with the predictions
registered *before* it ran. Two of the five were wrong:

| | registered | measured | |
|---|---|---|---|
| **P1** | latent error rises ~1.7× / ~1.9× | 1.66× / 1.95× | ✅ |
| **P2** | reward correlation falls on ≥4 of 6 assays at λ=30 | **1 of 6**; mean *unchanged* 0.9876 → 0.9877 | ❌ |
| **P3** | 3.4's ratio stays flat in k *because the baseline degrades* | flat, and the stated reason verified | ✅ |
| **P4** | k=9 degrades more at higher λ | true against a stale reference, **0.0057 against the in-pass control** | ⚠️ void |
| **P5** | **no λ gives both readable rank and λ=1's accuracy** | **λ = 10 gives both** | ❌ |

**P5 wrong was registered in advance as the better outcome**, and it is. λ = 10 preserves
rank at 0.6852 with every per-assay figure readable, and holds mean reward correlation at
0.9859 against λ = 1's 0.9876. What λ costs is one-step latent error — 1.66×, landing at
0.1519 against its own 0.25 ceiling. **All three arms clear both one-step clauses.** So Step
3.2's `rescope` narrows to the metric defect alone; the feared rank-versus-rollout trade is
measured and **is not there**. Step 3.3 is `go`. (`results/rollout_B.md`)

**And a limit that is not about SIGReg at all.** Rolled out nine steps, CAPSD's reward
correlation collapses **0.9886 → 0.7240** while PHOT's holds at 0.9747 — an order of
magnitude, moving by at most 0.0077 across the three weights. It is **not memorisation**,
and in the direction that rules memorisation out: CAPSD had **89%** of its chain edges in
training and collapses; PHOT had **5%** and holds. They differ by 735 vs 118 residues.
**World Model B is not nine-step rollout-capable on the longest protein at any SIGReg
weight.** Step 3.4 is `rescope`.

---

## 6. What makes this project unusual

The methodology is the contribution at least as much as the result.

1. **The decomposition.** Exact enumeration inside the learned surrogate as an upper bound
   on any planner, paired with a synthetic landscape where the same planner provably
   succeeds. Neither half is informative alone; together they **localise the failure** to
   the fitness model rather than the search. Cheap to adopt.
2. **The leakage firewall.** 7 leaks found and excluded, **3 of them unanticipated**;
   23 firewall tests; 0 residual sequence-level leaks across the 210-assay training split.
   (`biodreamer/data/firewall.py`, Step 0.3)
3. **A pre-registered ledger reported in full** — including thresholds that failed and
   thresholds that turned out *unreadable*. `bdtrack` records every run with its git SHA and
   flags runs made from a dirty tree, so irreproducible runs are visible rather than quiet.
4. **Additive-null accounting on every claim**, which is what caught the +0.019.
5. **Corrections are recorded, not overwritten.** Several headline readings in this project
   were wrong and were withdrawn in place with the reason: the DDPM arm's first numbers
   (broken sampler, re-run from scratch), the Step 3.2 "overshoot" overclaim (disproved by
   clipping arithmetic — 0.9342 against a 0.70 bar), and two opposite single-assay
   misreadings of the rank metric. The history stays visible.

---

## 7. What the paper must not claim

- **No wet-lab validation exists.** Nothing here is a biological claim.
- **No evidence that a latent world model helps.** H1's pass belongs to GP + published prior
  + structure kernel; the world model's own representation contributes +0.019.
- **H2's "B is sufficient" means only "A is not better."** A fails its fidelity bar at 0.0385
  against 0.95; B wins by default.
- **"Planning does not help" is scoped** to this surrogate, these landscapes, and a budget of
  ≤ 100 oracle calls.
- **The λ re-read does not move the claim.** H2/H3/H4 were measured on the **GP surrogate**,
  and `surrogate_exact` bounds search inside that GP. Nothing in Phase 3 routes through
  World Model B's latent.

---

## 8. What remains

**To publish:**
1. **Write the paper.** The claim, outline, contribution order and venue are all decided in
   `results/claim.md`; the writing has not started.
2. **7 Dec 2026** — ICLR 2027 publishes its accepted-workshop list. Only then is it known
   whether a biomolecular/protein-design workshop exists to submit to. A one-time scheduled
   task is armed to check. Workshop papers due ~1 Feb 2027; notification 26 Feb 2027 AoE.

**Bookkeeping and genuine gaps:**
3. **Step 3.1 shows 0 runs** although World Model B exists and was trained 18× on
   2026-12-01. A recorder should backfill it, as was done for Phases 4–7.
4. **Step 2.1's `trainability_screen`** was never run.
5. **Step 2.3** (uncertainty calibration) sits at 1/3.
6. **412 runs recorded from a dirty tree** are flagged as not reproducible. They are old and
   the flag is honest, but the paper should either re-run the headline ones clean or state
   the limitation.

**Open scientific questions this project generated but did not answer:**
7. Why does nine-step rollout hold on a 118-residue protein and collapse on a 735-residue
   one, at every SIGReg weight? Length is the obvious suspect and is untested.
8. Both Phase 3 metrics share one defect — a ratio against a baseline that moves
   (`rank_preserved_vs_input` unbounded above; `latent_vs_identity` normalised by a baseline
   that grows with k). A collapse/compounding metric that does not have this property is
   worth designing before the next world model is built.

---

## 9. Reproducing it

```bash
.venv/bin/bdtrack status          # the whole plan tree, every threshold, every verdict
.venv/bin/bdtrack show 3.3        # every run and variant for one step
.venv/bin/bdtrack export          # regenerate results/RESULTS.md + summary.json
```

`RELEASE.md` is the reproducibility package (Step 8.4, `done`). `DATA_REGISTER.md` records
every source with its licence and hashes; `data/` itself is gitignored and rebuilt with
`scripts/audit_landscapes.py`. GPU work ran on rented A40s — `RENTAL_PLAN.md`.

`STUDY_GUIDE.md` is the ordered reading list for understanding the project in depth.
