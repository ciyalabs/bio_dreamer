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

So there is no *registered* question left hanging and no gate blocking anything. What is
left is writing, plus a tail of bookkeeping and genuinely-skipped work (§8).

**That paragraph was written before Phases 9, 10 and 11, and it is now too comfortable.**
Three phases have been added since, none of them pre-registered, and between them they
changed what the project's central claim should say (§10, §12), tested the proposal's own
architecture for the first time and found against it (§11), and opened new questions
including a one-experiment fix that has not been run (§8, items 7–9). The registered
ledger is closed; the research is not finished in any stronger sense than that. The venue
row above also needs revisiting — see §8, item 2.

**Why 19/34 and not 34/34.** Three different reasons, and only the third is a gap:

1. **Registered experiments deliberately not run, with the deviation recorded.** Step 3.4
   reads 2/4 because `rollout_2step_gb1` and `rollout_his3` were replaced — GB1 is inside
   the leakage firewall and World Model B is per-protein, so neither could be run as
   written. The substitution is dated and registered in `plan.yaml`.
2. **Steps that failed or re-scoped and are closed.** 2.4, 2.5, 4.1, 4.2, 6.2, 6.3 carry
   recorded verdicts. A `no-go` is a completed step, not an unfinished one.
3. **Actual gaps.** Step 3.1 shows **0 runs** although World Model B plainly exists and was
   trained 18 times on 2026-12-01 — that is a ledger gap, not missing work, and it is the
   one number in the tracker that currently misrepresents reality. (Step 2.1's
   `trainability_screen`, listed here as never run, was run in 51e8382.)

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

## 8. What remains (revised 2026-12-02, after Phases 10 and 11)

**To publish:**
1. **Write the paper.** Still not started, and the claim it should make has changed: see
   `results/claim.md` Addendum 3, which withdraws the amendment Addendum 2 made and
   restates the contribution around equal-read accounting, the three factors that govern
   the advantage, and the benchmark-composition finding.
2. **7 Dec 2026** — ICLR 2027 publishes its accepted-workshop list, so only then is it
   known whether a biomolecular/protein-design workshop exists. Workshop papers due
   ~1 Feb 2027. **Phases 10 and 11 change the calculus**: the equal-read re-pricing, the
   three-factor decomposition and the mutation-order census are a methods contribution
   that stands on its own, independent of this project's own models, and that is a
   main-track argument rather than a workshop one. The world-model negative is then a
   second, smaller paper or a section.
3. **State the pre-registration status prominently.** Phases 10 and 11 are **not**
   pre-registered — the steps were written alongside the runs and some results were read
   before the phase was recorded. `plan.yaml` says so in each phase's `honesty:` field and
   all three documents repeat it. A paper must too; the pre-registered claims are the
   Phase 1–8 ones and they are unchanged.

**Bookkeeping and genuine gaps:**
4. ~~**Step 3.1 shows 0 runs**~~ **Closed.** The backfill happened: `results/tracking.db`
   holds 18 `completed` runs under `step_id='3.1'`, stamped 2026-12-01T18:48Z. The item was
   already stale when this section was revised.
5. **The dirty-tree count was wrong here, and smaller than stated.** This item said 412
   runs; the ledger now carries 1,810 runs of which 417 are flagged dirty. But face value is
   the wrong reading, and `RELEASE.md` §2.2 already established why: before `9f5757b`
   (2026-11-30 16:23 UTC) a clean tree returned an empty string that `collect()` read as
   `None` and scored as dirty, so `git_dirty` was `True` for every run ever recorded. Split
   at that commit: **334 runs before, all flagged dirty and all unreadable** — the flag
   cannot say either way — and **1,476 after, of which 83 are genuinely dirty and 1,393
   clean**. So the real caveat is 334 runs with unreadable provenance plus 83 known-dirty,
   not 417 dirty. The paper should state it that way or re-run the headline ones clean.
5b. **Phases 10, 11 and 12 are absent from the run ledger.** `results/tracking.db` holds
   1,810 runs and its step ids stop at **9.5** — there are no 10.x, 11.x or 12.x rows, and
   `results/RESULTS.md` and `results/summary.json`, the committed substitute for the
   gitignored ledger, were last exported 2026-12-02T03:23 and stop at 9.5 too. Every run of
   the last two days — the Phase 10 world-model ablation, Phase 11's 92 landscape cells and
   Phase 12.1's 120 fits — was produced by standalone scripts writing JSON into `results/`.
   Their provenance is real but of a different kind: result JSON, the shard logs under
   `results/shard_logs/`, and commit order. **The most load-bearing results in the project
   are the ones the recorder never saw**, and §9 now says so. Either backfill them or state
   the boundary in the paper; do not describe the ledger as the record of the whole project.
6. **`wm_real` was cut to fit the GPU.** It ran one budget (8,000), three seeds and four
   arms, because five experiments were sharing one L40S. The dynamics and reconstruction
   arms were never tested on a real protein, and the budget sweep registered in Step 10.4
   was dropped.

**Open scientific questions, including three this phase created:**
7. ~~**The probe names a fix that is untested.**~~ **Closed 2026-12-02 by Phase 12.1
   (§13), pre-registered.** Per-position latents make the anchor's task learnable — 0.031 →
   **0.926** held-out accuracy — and do **not** turn it into a regulariser: it still loses to
   the reward loss alone in 9 of 10 cells. The negative is now the strongest version of
   itself, and *both* mechanisms the project proposed for it are ruled out. What remains open
   is narrower and is one arm: detach the anchor's latents at both ends, so its gradient never
   reaches the encoder, to separate "the encoder is reshaped" from "the optimiser is
   distracted" (§13.3).
8. **SIGReg at λ ≈ 0.1 helps on a real protein** (0.010 → 0.023, three of three seeds) and
   sits inside the noise synthetically. That is the one positive signal in Phase 10 and it
   has three seeds behind it on one protein at one budget.
9. **The singles tier is a separate paper-shaped result.** Thirty-six single-mutant assays
   varying 341 to 1,368 positions, where model-guided selection under equal reads beats
   screening 101 of 108 — that is the standard ProteinGym task, re-priced, and nobody has
   done it. It is reported here as a control, not developed.
10. Why does nine-step rollout hold on a 118-residue protein and collapse on a 735-residue
    one, at every SIGReg weight? Length is the obvious suspect and is untested.
11. Both Phase 3 metrics share one defect — a ratio against a baseline that moves
    (`rank_preserved_vs_input` unbounded above; `latent_vs_identity` normalised by a
    baseline that grows with k). A collapse metric without that property is worth designing
    before the next world model is built.

**Resolved since this section was first written:** Step 2.1's trainability screen was run
(51e8382), Step 2.3's uncertainty calibration completed (bd3ee05), and
`results/his3_scale.md` — a Step 9.4 output that plan.yaml had listed without the file ever
existing — was finally produced.

---

## 9. Reproducing it

```bash
.venv/bin/bdtrack status          # the whole plan tree, every threshold, every verdict
.venv/bin/bdtrack show 3.3        # every run and variant for one step
.venv/bin/bdtrack export          # regenerate results/RESULTS.md + summary.json
```

**The ledger's coverage ends at step 9.5.** `tracking.db` is a local working store and is
gitignored by design; the committed record is `results/summary.json` + `results/RESULTS.md`
from `bdtrack export`, last run 2026-12-02T03:23. Both stop at **9.5**, so none of the three
commands above show Phase 10, 11 or 12. Those phases ran as standalone scripts and their
record is the result JSON in `results/`, the shard logs in `results/shard_logs/`, and the
commit history — for Phase 12.1 specifically, the pre-registration commit `dacf0d6` preceding
every result file (§8 item 5b).

`RELEASE.md` is the reproducibility package (Step 8.4, `done`). `DATA_REGISTER.md` records
every source with its licence and hashes; `data/` itself is gitignored and rebuilt with
`scripts/audit_landscapes.py`. GPU work ran on rented A40s — `RENTAL_PLAN.md`.

`STUDY_GUIDE.md` is the ordered reading list for understanding the project in depth.

---

## 10. The reward-model investigation (2026-12-01/02)

Eleven experiments run after the report above was written, prompted by one instruction:
*fix the reward model, it is the weak part.* They cost **$1.72 + ~$1** of rented GPU and
changed what the project's central negative result means. Everything below cites a file in
`results/`; `STUDY_GUIDE.md` Tier 2b lists them in reading order.

### 10.1 The project was scored on the wrong quantity

H1's gate is **global Spearman**. A planner only ever reads the **top** of the list. These
are not the same, and choosing between models on the first one *inverts* the answer:

| GB1, same data | global ρ | precision@100 |
|---|---:|---:|
| additive | **0.495** | 0.077 |
| pairwise | 0.299 | **0.227** |

Reproduced four times: on GB1/TrpB4 (`reward_precision.md`), across six feature sets
(`representation_precision.md`), on 6 of 9 real-landscape cells
(`real_landscape_factorisation.md`), and most starkly on HIS3, where ρ = 0.83 came with
precision **at chance** (`his3_mlp.md`). **That single substitution explains how H1 passed
at 0.574 while `surrogate_exact` found nothing.** They were measuring different things.

### 10.2 What accuracy planning needs, and what it costs

`surrogate_fidelity.md` dialled a synthetic surrogate's quality and found that a model
whose top-100 contains **5–10** of the true top-100 beats both greedy and the additive
null. The planner's own GP sat at **0.047**. A pairwise interaction model — no neural
network — reaches **0.227** on GB1 and **0.503** at 8,000 measurements.

`dimension_sweep.md` then found planning only pays once the variable region is large
enough: greedy costs `n × 19` reads per step, so a 2,000-read budget buys 26 steps at four
sites and **one** at sixty-four. Translated into the right currency by
`precision_translation.md`, planning needs **precision@100 ≈ 0.35**, which GB1 and TrpB4
exceed.

### 10.3 The encoder is not carrying the reward model

Adding the frozen 1280-d SaProt embedding to pairwise one-hot moves precision@100 by
**exactly zero** (0.227 → 0.227). The registered MSA-Transformer prior — the strongest
single component Phase 2 found, worth +0.096 on H1 — scores **0.000** at the top.
Cross-protein transfer scores **0.002** with *negative* ρ on three of seven assays.

### 10.4 The real ceiling is combinatorial, and nothing architectural moves it

HIS3's top-100 carry **5–9 simultaneous mutations** across 171 positions. There are
**7.5 × 10¹¹** order-7 position combinations against **32,000** measurements. An MLP that
can represent interactions of any order reaches ρ = 0.83 and finds the top 100 at about
**three times chance** — the same as an additive model. Not the encoder, not the model
class, not the data budget: **random sampling cannot cover the interaction space.**

This also explains the four-site successes rather than contradicting them. GB1 has 2,400
pairwise terms against 8,000 samples, so its interaction space is *fully observable*. The
small landscapes were never evidence that the approach scales.

### 10.5 What does work: choosing what to measure

160 campaigns on HIS3, 10 seeds (`his3_active_full.md`). Measured as how many of 496,137
variants beat the best one found — lower is better:

| budget | random | exploit | ucb-1 |
|---:|---:|---:|---:|
| 2,000 | 165 | 122 | 66 |
| 4,000 | 90 | **8** | 27 |
| 8,000 | 33 | **6** | 13 |
| 16,000 | 30 | **6** | 4 |

Three results the earlier three-seed version could not give. Adaptive sampling needs a
**minimum budget** — at 2,000 it wins on 5–6 of 10 seeds, a coin flip, and from 4,000 on
it wins 8–9 of 10. **Pure exploitation beats information-seeking** at every budget but the
largest, which is against the usual intuition and retires an earlier "UCB found the
optimum" reading as variance. And **random barely improves with budget** (33 → 30 from
8,000 to 16,000) while adaptive sits at 6.

> **Ranking a landscape requires covering it. Finding a good variant does not** — each
> round only has to be right about where to look next, and the next measurement corrects
> the error. That is why a model whose precision@100 is near chance still drives a
> campaign to the 6th-best variant out of half a million, and it is the first result in
> this project that *supports* the proposal's architecture rather than narrowing it.

### 10.6 What this changes in the paper

**The claim is right and under-scoped.** "The planning advantage is bounded by surrogate
accuracy, not by search" holds. The bound has a second term the paper does not state: the
**size of the variable region**, which every landscape used holds at three or four. A
negative result measured only there cannot distinguish *planning does not help* from
*planning was not given anything to do*.

**A methodological finding worth its own section.** Restricting evaluation to measured
variants makes brute force artificially cheap: on HIS3 a greedy step costs 12 oracle reads
on the benchmark and would cost 3,249 in a real campaign, because the neighbours would have
to be synthesised. Published planner-versus-baseline comparisons are biased against the
planner by construction.

**And the train–propose–test–retrain loop stops being a convenience.** It is the mechanism
that makes an uncoverable landscape searchable, and §10.5 prices it.

### 10.7 Claims of mine that these experiments killed

Recorded because the commits contain the wrong versions, and because the pattern is the
point: five of the day's conclusions were mine and did not survive contact with the next
measurement.

| claim | what killed it |
|---|---|
| "Planning loses to greedy even in its own regime" | budgets were unspent; both walks stopped for unrelated reasons |
| "No dataset is large enough" | HIS3: 496,137 variants, 171 positions, already in the repo |
| "DHFR is a 9-position protein landscape" | nine *nucleotides*; `DATA_REGISTER.md` already said so |
| "Low-rank factorisation is refuted" | Potts-specific; the gap vanishes on real proteins |
| "The limit is model class" | an any-order MLP fails identically |

Four bugs of mine also produced numbers that were reported before being caught: a noise
model that inverted its own axis, a landscape loaded without its registered depth filter, an
unbounded walk that spun for 16 minutes, and a greedy baseline that could not read its own
measurements.

## 11. The world model, finally tested (2026-12-02)

Phase 10 of `plan.yaml`, and the gap the user named: *"one thing which i did not saw in you
plan is training a full model (world model with reinforcement learning to generate
proteins) ... thats actually was the main idea behind the initial proposal."* It was a fair
charge. Phases 1–9 never tested the proposal's own architecture, because every experiment
used a **frozen** encoder — so the representation could not improve — or no encoder at all.

**Not pre-registered.** These steps were written on 2026-12-02 alongside the runs, some
results were read before the phase was recorded, and no threshold was set in advance.
Nothing in §11 may be cited as a confirmatory test. `PREREGISTRATION.md` is untouched.

The encoder is a transformer by necessity. With a per-residue lookup table the next latent
is the current one with a single row swapped, so dynamics prediction is trivial and the
inverse anchor has nothing to learn — the test would pass vacuously. A transformer makes a
substitution change the representation globally, which is the regime the proposal's frozen
PLM is in and the only one where a dynamics head has a job.

### 11.1 Which objective is responsible

A first sweep ran the proposal's own weighting (λ_dyn = 1, λ_inv = 1, λ_sig = 10) and the
world-model arm lost by 0.027 precision@100, Wilcoxon p = 0.038. **That was not
reportable.** Phase 3's central finding was that a registered SIGReg weight had been 30×
too small, so concluding from one untuned weighting would have repeated this project's own
mistake at full volume. So the objectives were ablated separately and the SIGReg weight
swept across three decades (`results/wm_objectives.md`):

| arm | λ_dyn | λ_inv | λ_sig | mean Δ p@100 | cells > 0 | Wilcoxon p |
|---|---:|---:|---:|---:|---:|---:|
| `inv` | 0 | 1 | 0 | **−0.057** | 0/6 | **0.031** |
| `all-sig10` | 1 | 1 | 10 | −0.053 | 0/6 | 0.031 |
| `all-sig1` | 1 | 1 | 1 | −0.048 | 1/6 | 0.062 |
| `dyn+inv` | 1 | 1 | 0 | −0.042 | 1/6 | 0.062 |
| `all-sig0.1` | 1 | 1 | 0.1 | −0.037 | 1/6 | 0.094 |
| `wm` (the original weighting) | 1 | 1 | 10 | −0.024 | 3/13 | 0.035 |
| `dyn` | 1 | 0 | 0 | −0.010 | 1/6 | 0.438 |
| `sig0.1` | 0 | 0 | 0.1 | +0.017 | 4/6 | 0.312 |
| `sig1` | 0 | 0 | 1 | +0.010 | 3/6 | 0.438 |
| `sig10` | 0 | 0 | 10 | −0.008 | 2/6 | 0.656 |

**These cell counts were larger until the duplicates were found.** `fit()` seeds per arm,
so re-running a (width, seed, arm) configuration is deterministic and returns the identical
number. The capacity sweep re-ran the ablation's own configurations at d = 64 and d = 128,
and the merger — keying its dedup on the shard tag — counted each of those twice. `inv`
read 0 of **15** at p = **0.001** that way; the honest figure over independent cells is 0 of
6 at p = 0.031. The merger now keys on (width, seed, arm, measured value), which separates
a duplicate from a legitimate repeat, and the capacity sweep's genuine contribution turns
out to be only its d = 32 and d = 256 columns.

**The inverse-dynamics anchor is responsible.** It is the largest single effect, it never
helps in 6 independent cells, and p = 0.031.

The obvious mechanism is that making the substitution decodable from a latent pair forces
the encoder to retain which-residue-where information, competing for the same dimensions as
fitness structure. **That story is wrong**, and §11.6 reports the probe that refutes it:
the anchor halves precision without making the mutated position any more decodable, because
its own task is unlearnable once the latent is mean-pooled. The harm is gradient noise from
an unsolvable objective, not competition for capacity. **That replacement is also wrong**,
and §13 reports the pre-registered experiment that refutes it: given per-position latents
the head reaches 0.93 held-out accuracy and the harm does not move (+0.012, p = 0.754). The
anchor hurts for a reason neither story captures; §13.3 says what the data still constrains
and declines to assert a third.

The full stack loses at **every** SIGReg weight across three decades, so the negative now
survives the "you did not tune it" objection that made the first sweep unreportable. SIGReg
alone is a non-significant positive and is not claimed either way.

Two honesty notes. Deltas are paired within each (shard, width, seed) cell, so every number
compares two runs differing only in the loss. And `sigreg` draws its projection directions
from the same generator as the epoch's `randperm`, so a SIGReg arm's batch ordering diverges
from `direct`'s after its first batch; `dyn`, `inv` and the reconstruction arms consume no
randomness and share `direct`'s ordering exactly. The harmful finding rests on `inv` and
`dyn+inv`, which are the strictly paired arms.

### 11.2 Capacity does not rescue them

The proposal fixed d = 128 from a single measurement on a frozen encoder. If the auxiliary
objectives were a regulariser that a small encoder needs and a large one does not, the
penalty should shrink with width. It does not:

| arm | d=32 | d=64 | d=128 | d=256 |
|---|---:|---:|---:|---:|
| `direct` (absolute) | 0.070 | 0.113 | 0.120 | 0.076 |
| `inv` (Δ) | −0.043 | −0.063 | −0.058 | +0.000 |
| `dyn` (Δ) | −0.017 | −0.010 | −0.012 | +0.000 |
| `all-sig0.1` (Δ) | −0.010 | −0.048 | −0.042 | −0.040 |
| `sig0.1` (Δ) | +0.007 | −0.003 | +0.030 | +0.060 |

The inverse anchor and the full stack cost precision at every width tested. SIGReg alone
trends positive as the encoder widens, reaching +0.060 at d = 256, but that column rests on
one or two cells and is not claimed. A d = 512 sweep was launched and abandoned: it was
consuming a third of the GPU for the least informative cells.

A reconstruction-decoder arm was added afterwards, because what makes a Dreamer latent
informative in the original formulation is a decoder, and the proposal names dynamics,
inverse and SIGReg but not that — leaving it out invites the obvious reply. Its weight is
swept across three decades for the same reason the SIGReg weight was, and it reproduces
SIGReg's shape exactly:

| arm | λ_rec | mean Δ p@100 | cells > 0 |
|---|---:|---:|---:|
| `rec0.1` | 0.1 | **+0.017** | 2/3 |
| `rec` | 1 | −0.010 | 1/3 |
| `rec10` | 10 | −0.007 | 1/3 |
| `dyn+rec` | 1 | −0.010 | 0/3 |
| `all+rec` | 1 | −0.037 | 0/3 |

So across 16 arms and 158 runs the pattern is consistent. **Every auxiliary objective at the
weight the proposal specifies costs precision.** The two with *learnable* targets — isotropy
and reconstruction — help slightly at about a tenth of that weight, behaving as weak
regularisers. The inverse anchor helps at no weight tested. And adding the decoder to the
full stack does not rescue it (`all+rec`, 0 of 3 cells). §11.6 explains why that split falls
where it does.

### 11.3 Does the dynamics model buy search breadth?

The ablation asks whether the objectives improve the reward head. That is not the only
thing a world model could be for. The other claim is that latent dynamics lets you
**plan** — roll candidates forward in latent space instead of encoding each one.

The thing to notice before measuring is that latent rollout **cannot win on information**.
The dynamics head approximates what the encoder computes exactly, so reading
`reward(dyn(z, a))` is strictly worse-informed than reading `reward(enc(S'))`. Its only
possible advantage is compute: a dynamics step costs about **1/104** of an encoder pass at
d = 128, counted from module parameter shapes. So the question is whether rollout error
compounds faster than the extra breadth pays, and the answer is a frontier, not a number
(`results/wm_planning.md`).

Rollout fidelity decays gracefully — Pearson between the reward a rollout predicts and the
reward the encoder assigns the sequence actually reached falls from **0.94 at one
substitution to 0.62 at eight**. Three things follow from the frontier.

**Latent search beats exact search on the same model, at 1/75 the cost.** Given a
dynamics-trained encoder, rolling forward in latent space produces better designs than
encoding every neighbour exactly. That is the proposal's compute argument working as
advertised, and it is the one place in Phase 10 where the world model is straightforwardly
the right tool.

**But nothing here beats doing nothing.** Every arm starts from the best of the 4,000
measured variants, whose true fitness averages **+5.089**. The best arm returns **+5.038**.
*No planning arm improves on the variant it started from*, and none comes within 0.42 of
the best of a fresh 20,000-variant random sample (+5.461).

Every arm still lands in the top 0.1% of that reference sample — `pct of ref` ≥ 0.998 for
all of them — which is the figure a paper would normally report, and which is exactly why
it is the wrong figure. At this scale the whole top sliver is reachable by accident;
"beats 99.9% of a random sample" describes the sliver, not the method. I had first written
this section around which arm won, which is reporting the ordering inside a set of arms
that all lose to leaving the library alone.

Rollout fidelity was never the binding constraint: the latent model tracks the encoder
closely enough to plan with. The constraint is that there is nothing to plan *for* once a
4,000-variant draw has already found a variant in the top sliver.

**And searching harder makes designs worse.** Beam-8 on the exact model is *consistently*
worse than greedy at seven times the cost. The beam finds sequences the model scores higher
and the landscape scores lower. That is Goodhart's law with a number on it, and it is a
practical warning for anyone scaling search against a learned reward: with an imperfect
model, search strength is not free, and the cheap shallow search was also the better one.

One bug is worth recording because it changed a conclusion before it was published. The
latent beam was initially degenerate — every member starts from the same seed sequence, so
taking the top `beam` scores returned `beam` copies of one move and the arm silently
reduced to greedy at eight times the cost. The broken version reported `latent-greedy`,
`latent-look2` and `latent-beam8` returning numerically identical designs on every seed,
which reads exactly like "extra latent search buys nothing". Selection now deduplicates on
the resulting sequence, and the shards were re-run from the fixed file.

### 11.4 An actor trained inside the latent model

This is the thing the proposal actually names and the project had never built: a
Dreamer-style agent whose policy is trained on **imagined** rollouts — latent trajectories
produced by the dynamics model, never decoded to sequences, never scored by the oracle.

Isolating imagination means comparing that actor against the same actor trained on
re-encoded real states, with everything else held fixed and **deployment decoded in both
arms**, so only training differs. Start latents are cached once in both arms, as a replay
buffer would hold them; charging the start encode per update would hide the effect behind a
constant both arms pay. Three seeds at d = 64 (`results/wm_rl.md`):

| arm | true fitness | cost (encoder-equivalents) |
|---|---:|---:|
| `actor-latent` (imagined) | +4.829 | **3,614** |
| `actor-decoded` (re-encoded) | +5.042 | 307,712 |
| `actor-direct` (reward-only model) | +4.903 | 307,712 |
| `search-greedy-dyn` | **+5.953** | 4,873 |
| `search-greedy-direct` | +5.482 | 4,873 |
| `random-screen` | +5.098 | 20,000 |

**The proposal's mechanism works.** Imagined training costs 85× less than re-encoded
training and gives up 0.213 true fitness — 0.43 of the spread across these arms and seeds.
Nearly the same policy for a fraction of the compute is exactly what a world model is for,
and that is a positive result for the architecture.

**And it is not worth having.** Exact greedy hill-climbing on the reward model reaches
+5.482 at 4,873 encoder-equivalents — better *and* cheaper than any actor. Worse for the
RL framing, random screening given the actors' own training budget reaches +5.098 and beats
all three, while being *under-credited*: it is entitled to ~206,000 draws and the reference
sample holds only 20,000, so the cap binds in every cell and its true number can only be
higher.

So the honest summary is that the world model delivers its promise and the promise is not
worth collecting. On a 32-site landscape the action space is small enough to evaluate
exactly, and a policy that must be *trained* cannot beat a search that simply looks.

Two integrity checks, because the same objection I raised against the first SIGReg sweep
applies to a negative RL result.

**The stopping rule was not the cause.** `exact_greedy` halts at a local optimum while the
actor was forced through all eight substitutions and judged on its final state, so any
downhill move late in a rollout counted against it — an asymmetry running in the direction
of my own conclusion. Re-run keeping the best state along the actor's trajectory by the
model's own belief, which costs no oracle read, the numbers barely move: `actor-latent` and
`actor-decoded` are identical to three decimals and `actor-direct` gains 0.016. The trained
actors essentially never walk downhill after their best step, which is what they were
optimised not to do. Greedy search still wins.

**Under-training is the remaining candidate.** REINFORCE over a 640-action space is
sample-hungry, so a 4× longer run (1,200 updates against 300) was launched for exactly that
reason; it was still fitting when the GPU was released, and its first cell matches the
300-update result.

### 11.5 Does the verdict hold on a real protein?

Everything above is measured on synthetic Potts landscapes, whose couplings are exactly
pairwise. Real epistasis is not, and retiring a proposal's central idea on a synthetic
landscape is too weak a test. So the arms run again on HIS3
(`HIS7_YEAST_Pokusaeva_2019`): 496,137 measured variants over **171 positions**, mutation
orders 1 to 28, held-out 20,000. Nothing about the objectives is synthetic — latent
dynamics and the inverse anchor are self-supervised on (sequence, substitution,
sequence′) triples and need no fitness label — so they transfer unchanged.

Three seeds, d = 128, 8,000 measured variants, equal optimiser steps
(`results/wm_real.md`):

| arm | precision@100 | global ρ | Δρ vs `direct` | cells > 0 |
|---|---:|---:|---:|---:|
| additive-ridge (reference) | 0.010 | +0.797 | — | — |
| factorised-r32 (reference) | 0.010 | +0.745 | — | — |
| `direct` | 0.010 | +0.789 | — | — |
| `inv` | **0.003** | **+0.469** | **−0.319** | 0/3 |
| `sig0.1` | **0.023** | +0.779 | −0.010 | 1/3 |
| `all-sig0.1` | 0.010 | +0.703 | −0.086 | 0/3 |

**Read ρ here, not precision.** precision@100 is quantised at 0.01 on this landscape — one
variant in a hundred — so with three seeds a paired delta can only land on a multiple of
0.01 and anything smaller is invisible. Global Spearman has no such floor.

**The synthetic verdict replicates, and the inverse anchor's damage is worse here than on
Potts.** On the synthetic landscape it cost precision while leaving global Spearman roughly
intact; on a real protein it costs **0.32 of ρ**, collapsing it from +0.789 to +0.469 — the
representation is degraded everywhere, not merely at the top. Three of three seeds. The full
stack costs 0.086 of ρ, also 3/3. That is the strongest single piece of evidence in Phase
10, because it is the one measured where the model class is genuinely misspecified against
the true landscape — which is exactly what a Potts benchmark cannot provide.

SIGReg at λ = 0.1 is the one arm that helps, and it helps more clearly here (0.010 → 0.023,
three of three seeds) than it did synthetically, where it sat inside the noise. A weak
isotropy penalty on a real, badly-conditioned landscape is doing something a synthetic
pairwise landscape does not reward.

Two cautions on reading the absolute numbers. They are small — 0.01 to 0.02 — because HIS3
is hard: `results/his3_scale.md` puts additive and factorised models at 0.003 to 0.013
against the 0.35 bar that `results/precision_translation.md` sets for planning to beat
measuring. And the references come from one seed, since the later seeds were run without
them to save GPU time while five experiments shared the card. The *comparisons* between arms
are paired within seed and budget and do not depend on either.

### 11.6 Why the anchor hurts — not for the reason I gave

§11.1 offered a mechanism: the anchor forces the encoder to retain which-residue-where
information, competing with fitness structure for the same dimensions. It was plausible,
it was written down, and it is wrong. `results/wm_inv_probe_d128.md` fits two models per seed,
identical but for λ_inv, and reads three quantities off **held-out** single-substitution
transitions:

| arm | precision@100 | inverse-head accuracy (position) | position probe |
|---|---:|---:|---:|
| `direct` | 0.120 | 0.032 | 0.032 |
| `inv` | **0.070** | 0.033 | 0.030 |
| chance | — | 0.031 | 0.031 |

Two things are true at once. Precision halves — and the mutated position is **no more
decodable** from the latent than it was without the anchor, by a linear probe that is the
standard way to ask what a representation encodes. The anchor is not crowding anything out,
because it never put anything in.

The same table says why. **The inverse head never learns its own task**: its accuracy on
held-out transitions sits at chance for both the position and the residue. That is not
under-training, it is structural. The reward head reads a *mean-pooled* latent, so the
encoder is optimised to produce one, and averaging over 32 positions destroys exactly the
positional information the inverse task needs — the head is asked to recover which position
changed from two averages that differ by one thirty-second of one row.

So the anchor contributes gradient noise from an objective that cannot be solved in this
architecture, and the noise is what costs precision. That is a more useful finding than the
story it replaces, for two reasons.

It names a fix: give the inverse head the per-position latents rather than the pooled
vector. The proposal's formulation pools before the auxiliary heads, and that single choice
is what makes its own anchor unlearnable.

> **That fix was applied and measured — see §13.** It works on its own terms: the head goes
> from chance to **0.926** held-out position accuracy. It does not recover the precision
> (1 of 10 cells, p = 0.021), so the paragraph below is too clean and the account in this
> section is incomplete. The pooled latent is what makes the anchor *unlearnable*; it is not
> what makes the anchor *harmful*.

And it explains the shape of the whole ablation. SIGReg and reconstruction have learnable
targets, and they behave like regularisers — mildly positive at λ ≈ 0.1, harmful at λ ≥ 1.
The inverse anchor has an unlearnable target, and it is harmful at **every** weight tested,
0 of 6 cells positive. A learnable auxiliary task at a small weight is a regulariser; an
unlearnable one is noise at any weight. That distinction is the actionable content of
Phase 10, and it only became visible because the mechanism was measured instead of asserted.

*Withdrawn 2026-12-02 by §13.* The generalisation in the preceding sentence does not hold.
Made learnable, the anchor reaches 0.93 accuracy and is still harmful at λ = 1 (1/10 cells)
and at λ = 10 (0/10), and only approximately free at λ = 0.1 — so learnability is not what
separates a regulariser from a liability here. What survives is the measurement, not the
rule drawn from it.

## 12. Re-pricing the methods, and what actually limits them (2026-12-02)

Phase 11 of `plan.yaml`. Prompted by the one item on the earlier remaining-work list that
would move this from workshop to main track: re-evaluate published methods under honest
oracle accounting. It ended somewhere else — overturning a conclusion of mine from earlier
the same night, twice.

### 12.1 Equal reads changes the ranking

MLDE papers and directed-evolution baselines are not compared in the same currency. MLDE
spends its budget on one training set and then ranks the full library for free. One greedy
DE step on a four-site library over 20 residues measures 76 neighbours, so a DE baseline
"given 100 evaluations" has taken one step and a bit. `CountingOracle` was written for this
in Step 1.1 and had never been pointed at the literature.

Every method now gets the same hard budget of **distinct** reads, nominates 100 variants,
and is scored on what those 100 are worth. Nominating is not free either: a method
returning unmeasured candidates needs 100 more reads to deliver a protein, and that is
charged. GB1 and TrpB4, 5 seeds, precision@100 at B = 1,536
(`results/mlde_baselines_small.md`):

| method | features | GB1 | TrpB4 |
|---|---|---:|---:|
| active-16r | onehot | **0.320** | **0.444** |
| active-16r | emb | 0.124 | 0.112 |
| ftmlde | onehot | 0.172 | 0.288 |
| mlde (the published one-shot protocol) | onehot | 0.088 | 0.068 |
| mlde | emb | 0.106 | 0.046 |
| directed evolution, honestly charged | — | 0.174 | 0.182 |
| random screening | — | 0.010 | 0.006 |
| the zero-shot prior, **zero reads** | — | 0.000 | 0.100 |

Three findings, none of them kind to the published protocol. **One-hot beats PLM
embeddings by 3–6×** — at four sites one-hot pairwise has 2,480 parameters and is simply
the better model class, which this project found three times before. **Adaptive rounds beat
one shot by 3.7×** at identical total reads; the published protocol spends everything
before it has learned anything. And on TrpB4 **the zero-shot prior with no measurements at
all** scores 0.100, higher than every method given 96 measurements — though that last one
does not survive a better model class: `ftmlde` with the exact pairwise kernel reaches
0.174 at B = 96. So "a prior beats measurement" was an artefact of the additive one-hot
regressor, not a property of the benchmark, and it is reported here as a refinement of my
own first reading rather than as a finding.

`pct of library` saturates above 0.99 for every method at every budget. At four sites
"beats 99% of the library" is trivial, so a paper reporting it is reporting that its
library is small. Only precision@100 separates anything.

Adding the exact pairwise kernel raises the ceiling sharply. On GB1 at B = 1,536
(`results/mlde_baselines_kern.md`):

| method | additive one-hot | order-1 kernel | order-2 kernel |
|---|---:|---:|---:|
| active-16r | 0.320 | 0.270 | **0.710** |
| active-4r | 0.152 | 0.202 | 0.558 |
| ftmlde | 0.172 | 0.182 | 0.228 |
| mlde (one-shot) | 0.088 | 0.080 | 0.146 |

So the published protocol's ceiling was understated more than twice over, and the
adaptive-beats-one-shot gap widens to **4.9×** (0.710 against 0.146) once both are given
the better model class. The pairwise kernel is affordable only in the dual: for one-hot
sequences the Gram entries are *m* and *m* + *m*(*m*−1)/2 in the number of matching
positions, so pairwise needs no design matrix. Building one at 171 positions would take
5,817,420 columns.

### 12.2 A conclusion of mine, and two refutations of it

On HIS3 — 171 positions, 496,137 variants — the same protocol put random screening ahead
of every model-guided method, and I committed that as a headline. It does not survive.

I first assumed the driver was **the number of variable positions**. The Potts sweep in
`results/crossover_decomposition.md` runs L = 4 to 256 with the pool held at 20,000: the
advantage declines, 11.6× → 13.0× → 16.0× → 8.8× → 6.8× → 3.1× → 2.4×, and never crosses
1. Variable-region size alone does not reproduce the inversion.

I then assumed the driver was **pool size**, since a larger library makes the top 100 a
rarer target. At fixed L the ratio moves the *other* way: at L = 32, B = 1,536 it goes 8.8×
→ 12.0× → 73.0× as the pool grows 20k → 80k → 320k. Not because the model improves — it
falls 0.584 → 0.320 → 0.243 — but because random screening falls faster, 0.066 → 0.027 →
0.003. The 73× rests on a denominator of 0.003 and is flagged as the artefact it is.

So no Potts cell reproduces the inversion. That is not surprising once stated plainly:
**Potts couplings are exactly pairwise, so the order-2 kernel is a correctly specified
model of the true landscape**, and a synthetic benchmark whose generative process matches
the model class cannot measure what happens when it does not.

### 12.3 What actually predicts the advantage

So the measurement had to be made on real assays. `results/crossover_real.md` runs the
equal-read protocol on every ProteinGym substitution assay large enough to support it, with
the pool held at a fixed size so the scoring task is identically sized in every row, and
one-hot kernel ridge as the model class throughout. The denominator is **screening given
B + 100 reads** — what a model really spends once its 100 unmeasured nominations are
confirmed — because comparing at B alone quietly favours the model, and at B = 96 it hides
a doubling of its true cost.

**The assays have to be split by mutation order first.** Of the 68 assays with at least
5,000 variants, 48 contain **single mutants only**: there is no epistasis in them to model,
a pairwise kernel reduces to additive, and precision@100 over them is variant-effect
ranking rather than combinatorial design. Ten carry double mutants, and only **ten are
genuinely combinatorial**. Treating all 68 as evidence about design would inflate the
sample more than fivefold with assays that cannot test the claim — the same
benchmark-composition artefact this project has been documenting since Phase 9, which I
nearly reproduced. So the headline rests on the combinatorial tier, and the others are
reported beside it, labelled:

| pool | tier | assays | cells won | variable positions |
|---:|---|---:|---:|---|
| 5,000 | **combinatorial (order > 2)** | 10 | **30/30** | 4 – 237 |
| 20,000 | **combinatorial (order > 2)** | 8 | **21/22** | 4 – 237 |
| 5,000 | **double mutants (order = 2)** | 10 | **30/30** | 34 – 187 |
| 20,000 | **double mutants (order = 2)** | 5 | **10/10** | 55 – 187 |
| 5,000 | single mutants only (*not design*) | 48 | 129/144 | 266 – 1,368 |

**Model-guided selection beats honest screening in 91 of the 92 multi-mutant cells**, across
every one of the twenty assays ProteinGym contains at this size with more than one
substitution per variant.

**The one exception locates the crossover, and it is where it ought to be.** HIS3 at a
20,000 pool and B = 6,144: the model gets 0.170 and screening 0.310, because screening has
measured **31% of the pool**. Pool-to-budget there is 3.3. The advantage exists because a
model lets you rank what you cannot afford to measure, so it has to vanish once you can
afford most of it — the only surprising result would have been its surviving. Combined with
§12.3's budget trend (4.9× at B = 96 falling to 2.1× at B = 6,144), that gives the whole
frontier: modelling pays whenever your library is more than a few times your budget, which
is every real campaign, and stops paying exactly when screening becomes affordable.

The singles-only tier is not a design task, but it carries the variable-position point far
beyond where the design tiers can reach: those 48 assays vary **266 to 1,368 positions** and
the model still wins 129 of 144. If position count governed the difficulty of using a model,
that is where it would show.

The per-assay numbers at a 20,000 pool, **combinatorial tier only**, with screening
charged the model's true cost of B + 100 reads:

| assay | positions | order mean/max | B=384 | B=1536 |
|---|---:|---:|---:|---:|
| `SPG1_STRSG_Wu_2016` | 4 | 3.8/4 | 49.3× | 9.9× |
| `CAPSD_AAV2S_Sinai_2021` | 28 | 4.7/28 | 6.0× | 6.7× |
| `PHOT_CHLRE_Chen_2023` | 118 | 8.0/15 | 78.0×† | 6.8× |
| `HIS7_YEAST_Pokusaeva_2019` | 171 | 7.0/28 | 2.2× | 1.5× |
| `Q6WV12_9MAXI_Somermeyer_2022` | 221 | 2.7/13 | 6.7× | 7.0× |
| `GFP_AEQVI_Sarkisyan_2016` | 233 | 3.9/15 | 1.9× | 3.1× |
| `D7PM05_CLYGR_Somermeyer_2022` | 234 | 3.0/23 | 7.0× | 4.3× |
| `Q8WTC7_9CNID_Somermeyer_2022` | 237 | 3.1/43 | 19.4× | 9.0× |

Four variable positions to 237, mutation orders reaching 43, and all 18 cells above 1. The
dagger marks a cell whose denominator is under 0.01, where the ratio is a
small-denominator artefact and the absolute numbers are what to read.

Each ratio is a **ratio of means**, not a mean of ratios. With a handful of seeds, one cell
whose denominator lands on 0.010 — a single variant in a hundred — dominates an average of
ratios and reports an effect that is not there. HIS3 at B = 384 is exactly that case: its
two seeds give 1.0× and 8.0×, so the mean of ratios reads 4.5× and the ratio of means
reads 2.2×. I had the first number in this table before noticing.

Over the whole set, a sign test rather than a tally: the best model-guided method beats
honest screening in **227 of 246** (assay, pool, budget) cells, p = 1 × 10⁻⁴⁶. The 19 it
does not win are named individually in `results/crossover_real.md`; all but three are
single- or double-mutant assays, and the three in the combinatorial tier are all HIS3 — two
on the floor at pools of 80,000 and above, and one real defeat at a 20,000 pool and
B = 6,144 where screening had measured a third of it.

A standardised regression of the log advantage ratio on all three candidate explanations at
once (R² = 0.55) puts pool-to-budget at **+0.254**, the
model's own ranking quality at **+0.210**, and the variable-position count at
**−0.058** — the smallest of the three.

### 12.4 So what was the HIS3 result?

A measurement of the wrong regime. Scoring against 496,137 variants asks a model to rank
half a million candidates from 1,536 measurements; at that pool/budget nothing works, the
model reaching 0.01 and screening 0.000. The earlier "random screening wins" was a
comparison between two methods that both found nothing. But no campaign has that task: you
rank a library you can synthesise, not every variant someone once measured. Hold HIS3's
pool at a synthesisable 20,000 and it behaves like every other assay, the model winning
5.2×.

This matters for the project's central claim, which Addendum 2 of `results/claim.md`
amended to include "and by the size of the variable region". **That amendment is wrong and
should be withdrawn.** The variable region is not what governs it.

### 12.5 Eight claims of mine that Phases 10–12 killed

The same table §10.7 keeps, for the same reason: the order in which these fell is the most
instructive thing in the three phases, and four of them were already written into a committed
report before the measurement that refuted them. Two are successive explanations of the
*same* finding, which is why §13 declines to offer a third.

| I claimed | what killed it |
|---|---|
| "At 171 variable positions, random screening beats every model-guided method" (commit `cb4ac0b`) | the model class was additive; at a synthesisable pool the model wins, and at the full library *nothing* works so the ordering is noise |
| the advantage is governed by the size of the variable region | 20 multi-mutant assays from 4 to 237 positions, 91 of 92 cells favouring the model; standardised coefficient −0.058 |
| …so it must be governed by pool size instead | at fixed L the Potts ratio moves the *other* way, because an order-2 kernel is correctly specified there |
| "variable positions carry no signal" | too strong: within the combinatorial tier they correlate −0.345 with absolute difficulty. They carry no signal for the *advantage*, which is a narrower claim |
| the inverse anchor hurts by forcing the encoder to retain which-residue-where information | a linear probe: the position is no more decodable (0.032 → 0.030) while precision halves. Its own task is unlearnable under mean pooling |
| …so the harm is gradient noise from an unsolvable objective (the replacement story, §11.6, written into a committed report) | a pre-registered fix made the task solvable — 0.031 → **0.926** held-out accuracy — and the harm did not move (+0.012, 6/10, p = 0.754). Both mechanisms the project proposed are now ruled out (§13.3) |
| on TrpB4 a zero-shot prior with no measurements beats every method given 96 | true with additive one-hot, false with the pairwise kernel, where `ftmlde` reaches 0.174 |
| HIS3's advantage is 4.5× at B = 384 | a mean of ratios over two seeds, one with a 0.010 denominator. Ratio of means: 2.2× |

Four bugs of mine also produced numbers before being caught: a latent beam search that
returned `beam` copies of one move and so reported "extra search buys nothing"; a
`crossover*.json` glob that folded real assays into the synthetic control's own table; a
regression that looked up each cell's position count *by pool size* rather than by assay,
scrambling the one coefficient the finding turns on; and an `ARMS` tuple grown from four
elements to five, which crashed every arm of the real-protein run.

## 13. The fix the probe named, applied and measured (2026-12-02)

Phase 10's negative turned on one term: the inverse-dynamics anchor, 0 of 6 cells positive,
p = 0.031. §11.6 then refuted the mechanism §11.1 had asserted for it and replaced it with
a measurement — the anchor's head never learns its own task, because it reads a mean-pooled
latent and averaging over 32 sites destroys the positional information the task needs. That
left the negative resting on a plumbing defect, and a reader was entitled to say that the
proposal's own idea had never been given a head able to express it. **A negative result has
to survive the strongest version of the thing it is negating.** This is that test.

**It is pre-registered**, unlike Phases 10 and 11. P1–P3 and the reading of every outcome
are in `PREREGISTRATION.md` Amendment 2026-12-02 (b), committed in `dacf0d6`, which contains
no results. The commit order is the evidence, and it is the first phase since the early ones
to carry `honesty: PRE-REGISTERED`.

**The intervention.** The encoder already emits `(batch, sites, d)` and every auxiliary head
collapses it with `.mean(1)` first. The per-position inverse head reads the uncollapsed
latent, emits one position logit per site and pools the residue readout by position
attention; the per-position dynamics head produces a delta *per position* instead of one
delta broadcast to all 32, which is what made the pooled version unable to represent *which*
position changed. The reward head keeps its mean pooling, so precision@100 is measured on
exactly the quantity Phase 10 measured. The per-position inverse head is **smaller** than
the pooled one it replaces, 71,189 parameters against 79,156 at d = 128, so a gain could not
be bought with capacity. 12 arms × {d = 64, 128} × 5 seeds = 120 fits.

**The harness check passed, and it was pre-committed.** Four arms construct no extra module,
so `manual_seed(seed)` then `System(d)` consumes an RNG stream identical to
`wm_thesis.System(d)`; **24 of 24 cells reproduce the committed ablation to the digit.**
That check is only meaningful on matching hardware — the same code on a GTX 1650 returns
`direct` d=128 seed=0 as 0.130 against the L40S's recorded 0.140, floating-point divergence
compounded over 6,400 optimiser steps — which is why the grid was re-run on an L40S rather
than locally.

### 13.1 The task becomes solvable, and nothing else changes

| | held-out inverse accuracy (pos / res) | Δprecision@100 vs `direct` | cells |
|---|---:|---:|---:|
| `inv` (pooled, Phase 10) | 0.032 / 0.057 — **chance** | −0.049 | 0/10, p = 0.002 |
| `inv-pp` (per-position) | **0.926 / 0.901** | −0.037 | 1/10, p = 0.021 |

**P1 passes decisively**: the anchor's own task goes from chance to 0.93 held-out accuracy
in 10 of 10 cells. The head can now express exactly what the proposal asked of it.

**P3 fails**: `inv-pp` still loses to the reward loss alone in 9 of 10 cells.

**P2 passes on the letter of its threshold and should be read as carrying no evidence.** It
was registered against the measured −0.057 and −0.037 clears it, but the comparison it is a
proxy for — the same anchor with and without the fix — is **+0.012, 6 of 10 cells, sign test
p = 0.754, Wilcoxon p = 0.262**. Making the anchor's task learnable produced no detectable
change in the harm.

This is the registered reading of P1-holds-P3-fails, written down before the run: **the
strongest available form of the negative.** The fix this project's own diagnostic named has
been applied, it worked on its own terms, and the result did not move.

### 13.2 The harm is dose-dependent at weights where the task is solved

| λ_inv | inverse accuracy (pos / res) | Δprecision@100 | cells won | p |
|---:|---:|---:|---:|---:|
| 0.1 | 0.943 / 0.944 | −0.007 | 4/10 | 0.754 |
| 1.0 | 0.926 / 0.901 | −0.037 | 1/10 | 0.021 |
| 10.0 | 0.763 / 0.398 | −0.101 | 0/10 | 0.002 |

At λ = 0.1 the anchor is solved to 0.94 and is approximately free. At λ = 10 it costs 0.101
and its own accuracy degrades, because the two objectives are competing. **There is no
weight at which the anchor helps**; the best available case is harmless.

### 13.3 Both proposed mechanisms are now ruled out

**Mechanism A** — *the anchor forces the encoder to retain which-residue-where, competing
with fitness structure* (asserted in §11.1, withdrawn in §11.6) — is refuted a second time
and more strongly. The position probe sits at chance in **every** arm: `direct` 0.0319,
`inv` 0.0293, `inv-pp` 0.0313, `inv-pp0.1` 0.0321, against chance 0.0312. The per-position
head solves the inverse task *without the pooled latent ever encoding the position*, because
it reads the uncollapsed latents and bypasses the mean. The encoder never spends pooled
capacity on recording substitutions, at any weight, in any arm.

**Mechanism B** — *the task is unlearnable, so the anchor is gradient noise* (§11.6's
replacement) — predicts that making the task learnable removes the harm. The task went from
chance to 0.93 and the harm did not move. **Mechanism B does not account for the residual**,
and §11.6's closing generalisation — "a learnable auxiliary task at a small weight is a
regulariser; an unlearnable one is noise at any weight" — is too clean: the per-position
anchor is learnable at λ = 1 and harmful there anyway.

**What the data constrains, without a third story.** The harm is monotone in λ and present
at weights where the auxiliary task is essentially solved, which is the signature of a
competing objective rather than of noise. That is a description of the measurements. This
report does not assert a mechanism, because the two that were asserted are the reason this
step exists. One arm would separate what remains: train the head on latents detached at
*both* ends, so the anchor's gradient never reaches the encoder, and see whether precision
recovers — that distinguishes "the encoder is reshaped" from "the optimiser is distracted".

### 13.4 The secondary comparisons, all registered

| comparison | result | reading |
|---|---:|---|
| `dyn-pp` vs `dyn` | +0.012, 7/10, p = 0.344 | the dynamics head has the same defect; `dyn-pp` is the **only** arm in the grid with a positive mean against `direct` (+0.008), and it is not significant (4/10). No effect is claimed |
| `direct-attn` vs `direct` | −0.017, 3/10, p = 0.344 | attention pooling in the **reward** head does not help and is weakly harmful, so the reward head's mean is not what gates the anchor's value |
| `inv-pp-attn` vs `direct-attn` | −0.031, 0/10, p = 0.002 | a per-position anchor loses **even when the reward head can read positions**. This 2 × 2 closes the last escape route |
| `inv-pp-grad` vs `inv-pp` | +0.019, 6/10, p = 0.754 | detaching the target latent is not a second culprit either |

### 13.5 What this changes

Nothing in Phase 10's verdict, and that is the point. The inverse-dynamics anchor costs
precision; the correction is to the *explanation*, for the second time, and §11.1 and §11.6
are annotated accordingly. What Phase 10 may now claim is stronger than before: not "the
anchor hurts", which invited the plumbing objection, but **"the anchor hurts, and it hurts
when its head can read the substitution at 93% accuracy, at every weight tested, with and
without a detached target, and whether or not the reward head pools by mean or by
attention."**

For the paper this is the difference between a result that can be dismissed as an
implementation artifact and one that cannot. It cost 120 fits and 1.1 pod-hours.
