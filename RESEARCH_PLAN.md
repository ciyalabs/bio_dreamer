# ProteinDreamer — Research Plan to First Paper

Internal working document. Ciya Labs / BioDreamer research line.
Spec of record: `proposal.tex` (revised October 2026). This plan executes that spec.

**Created:** 2026-10-26

---

## How to read this

Steps are ordered by **de-risking**, not by architecture. The cheapest experiments that could
kill the project come first. Every step has the same five fields:

| Field | Meaning |
|---|---|
| **Why** | What question this answers, and what it protects against |
| **Work** | Engineering to be done |
| **Experiments** | What is actually run and measured |
| **Go / no-go** | The condition for proceeding, and what to do if it fails |
| **Outputs** | Artifacts that must exist when the step is closed |

**Size** tags are rough relative effort: `S` ≈ days, `M` ≈ 1–3 weeks, `L` ≈ 1–2 months.
They are for sequencing decisions, not commitments.

Two rules that govern the whole plan:

1. **The additive null is reported on every epistasis or planning claim.** Not as a courtesy —
   as the thing that decides whether the claim survives. See §0.5 and §1.1.
2. **No biological claim rests on a simulated label.** Synthetic landscapes answer questions
   about the algorithm; experimental landscapes answer questions about proteins.

---

## Tracking this plan

`plan.yaml` is the machine-readable version of everything below; `bdtrack` reads it
and the result ledger together. Step ids are identical in both files.

```bash
pip install -e .                 # installs the bdtrack entry point
bdtrack init                     # create results/tracking.db, validate plan.yaml
bdtrack status                   # plan tree: gates, thresholds, flags, next steps
bdtrack show 1.1                 # every run and variant for one step
bdtrack compare 1.1 -m nonadditive_variance_fraction
bdtrack verdict 1.1 go -m "..."  # record a gate decision (refuses 'go' over a failing threshold)
bdtrack export                   # results/summary.json + results/RESULTS.md  <- committed
bdtrack report --open            # results/tracker.html dashboard             <- ignored
```

Record a run from experiment code. Provenance (git SHA, dirty flag, config hash,
dataset hash, seed, plan version) is captured automatically, and a run that crashes
is still written with its traceback rather than vanishing:

```python
from biodreamer import tracking

with tracking.run("1.1", "additive_fit",
                  variant={"landscape": "GB1-4site"},
                  config=cfg, seed=0,
                  datasets=["data/gb1_4site.csv"]) as r:
    r.log_metric("nonadditive_variance_fraction", 0.31)
    r.log_artifact("figures/gb1_epistasis.png", kind="figure")
    r.attach_wandb()     # links the W&B training curves, if a run is active
```

W&B still owns per-step training curves. The ledger owns the plan, the variants,
the provenance, the summary metrics, the threshold outcomes and the decisions —
so "what did step 3.4 conclude, and on which variant" is one command, not a search.

A step's `thresholds` in `plan.yaml` are the pre-registration from Step 0.6 in
executable form. Set `aggregate: all` on any step that sweeps landscapes or seeds,
or the check silently reflects whichever variant ran last.

---

# Phase 0 — Groundwork

Nothing is learned in this phase. Its purpose is to make the later phases interpretable.
Skipping any of it produces numbers that cannot be trusted later.

---

## Step 0.1 — Code triage `S`

**Why.** `biodreamer/` is deleted in the working tree but ~8,000 LOC survive in `HEAD`.
That code was written against the **pre-revision** architecture: mean-pooled latents, a GVP
structure branch, DDPM dynamics, an evidential uncertainty head. Resurrecting it wholesale
would silently reintroduce exactly the three things the revised proposal removed. Triage it
deliberately instead of letting `git checkout` make the decision.

**Work.**
- [ ] Recover `HEAD` version to a `legacy/` reference directory (read-only, not imported).
- [ ] Classify every module:

| Module (LOC at HEAD) | Verdict | Note |
|---|---|---|
| `data/download.py` (330), `data/preprocessing.py` (489), `data/loaders.py` (197), `data/dataset.py` (445) | **Reuse** | Highest-value salvage; audit for the new datasets |
| `model_loader.py` (258), `utils.py` (128) | **Reuse, audit** | Backbone loading needs ProSST/SaProt/ESM-C |
| `blocks.py` (1210), `tokenizers.py` (757) | **Partial reuse** | Keep generic blocks; drop GVP blocks |
| `environment.py` (660) | **Partial reuse** | MDP mechanics survive; state definition changed |
| `encoder.py` (271) | **Rewrite** | Mean-pool + GVP → per-residue, single PLM. The largest single piece of work |
| `dynamics.py` (250) | **Extend** | *Correction:* flow matching already exists in `blocks.py::FlowMatching` (real, Euler/Heun). Needs the inverse-dynamics head; DDPM demotes to an ablation |
| `reward.py` (116) | **Rewrite** | 3 heads → 2 targets + ranking loss |
| `world_model.py` (71), `policy.py` (99) | **Rewrite** | Thin; policy becomes pluggable |
| `uncertainty.py` (279) | **Delete evidential path** | Keep ensemble machinery only |
| `decoder.py` (198) | **Delete** | No decoder in a JEPA world model |

- [x] Write `ARCHITECTURE_DELTA.md`: what changed from the deleted code and why, one line each.

**✅ DONE (2026-10-27).** See `ARCHITECTURE_DELTA.md`. The table above was written from
`git show` line counts without reading the code, and was **wrong in three places**:
`blocks.py` already has a real `FlowMatching` implementation, `utils.py` already has a real
`SIGReg`, and `utils.py` already records the EMA-or-SIGReg-but-not-both conclusion that the
proposal revision reached independently months later. Roughly **40% of the legacy code
survives unchanged**. Consequences: Step 4.1 is smaller than scheduled, Step 3.1 is larger
(the inverse-dynamics head and per-residue plumbing are entirely new), and the GVP blocks
must be kept until D1 has used them.

**Experiments.** None.

**Go / no-go.** Proceed once no module is unclassified.

**Outputs.** `legacy/` reference tree; `ARCHITECTURE_DELTA.md`; a clean `biodreamer/protein_dreamer/` skeleton with stubs.

---

## Step 0.2 — Data acquisition and licence register `M`

**Why.** Two separate risks. First, licensing: the Rocklin 2026 stability release and the
ESM3/Cambrian weights have terms that may block open release of a derived model — and that
must be known **before** anything is trained on them, not after. Second, and more important:
**nobody has told you how much multi-mutant data you actually have.** The mutation-order
histogram per assay is the single number this whole project's feasibility rests on, and it has
to be computed, not assumed.

**Work.**
- [x] Acquire and checksum (**the list collapsed once sources were checked**):
  - **ProteinGym v1.3** (MIT) — 217 assays, 2,465,767 variants. **Also supplies** Olson 2014
    GB1, Wu 2016 GB1 and HIS3 as standardised assays, so those three are *not* separate
    acquisitions from paper supplements with unclear licences
  - **SSMuLA** (CC-BY-4.0) — 16 combinatorial landscapes incl. TrpB4, TEV, GB1, ParD2/3
  - **FLIP2** (CC-BY-4.0) — number splits: single→double, 2→many, 3→many
  - **Tsuboyama** (CC-BY-4.0) — 725 domains with double scans, 36 with triples
  - **SLIP** (Apache-2.0) — synthetic Potts landscapes, for Step 5
  - **HypercubeME** (GPL-3.0)
  - ~~Rocklin 2026~~ — **not needed**: mostly wild-type domains, no new mutant data
  - ~~PhoQ~~ — **withdrawn**: 403 behind AAAS login, and only 1,659/160,000 functional
    under a binary selection, so not a quantitative landscape
  - **Tooling**: hmmer 3.4, mmseqs2 18-8cc5c (apt); foldseek 10-941cd33 (static binary,
    `tools/foldseek/bin`) — all three verified functionally
- [x] Write `DATA_REGISTER.md`, one row per source: licence, redistribution terms, variant
      count, **mutation-order histogram**, measurement floor / censoring behaviour, assay type.
- [x] Run HypercubeME on HIS3; record the hypercube count **by dimension**, not just the total.
      Must be run **per segment** — genotypes from different mutagenesis segments cannot form
      a hypercube together, and a combined run wastes nearly all its effort.

**Experiments.** Descriptive only — but the mutation-order histograms and the HIS3 hypercube
dimension breakdown are inputs to Step 1.1 and belong in the paper.

**Go / no-go.** If the Rocklin release is licence-incompatible or predominantly singles,
drop it and proceed on Tsuboyama — note this in the register rather than quietly leaving it
in the proposal.

**Outputs.** `data/` with checksums; `DATA_REGISTER.md`; HIS3 hypercube index by dimension.

**✅ DONE (2026-10-27).** See `DATA_REGISTER.md`. Three findings changed later steps:
ProteinGym is **72% multi-mutant** (not predominantly single, as first written); it already
contains Olson 2014 GB1, Wu 2016 GB1 and HIS3 as MIT-licensed standardised assays, removing
three separate acquisitions; and Rocklin 2026 is mostly **wild-type** domains, so it was
**not** downloaded. HypercubeME reproduced on five segments: 60,229 HIS3 genotypes → 13,523,039
complete sub-landscapes reaching **dimension 9**. Acquired ProteinGym, SSMuLA (16 landscapes),
FLIP2, Tsuboyama, SLIP. **ProSST has no licence** → SaProt (MIT) is now the default encoder.
PhoQ withdrawn (only 1,659 of 160,000 functional, binary selection).

---

## Step 0.3 — Leakage firewall `S` ⚠️

**Why.** **This is the step most likely to be forgotten and most destructive if it is.**
GB1 appears in ProteinGym *and* is the valley-crossing benchmark. TrpB and TEV may appear in
curated epistasis collections. If the reward head trains on ProteinGym's GB1 assays and
planning is then "tested" on the GB1 four-site landscape, every H4 number is meaningless —
and nothing in the pipeline will warn you. There is published precedent for this being a real
hazard: the Cerebra atlas paper had to perform overlap removal, leaving only 19 ProteinGym
assays.

A second, subtler trap: the **FLIP GB1 protocol requires training on GB1** singles and doubles,
which directly conflicts with holding GB1 out. The resolution is two model instances that are
never cross-reported:

| Instance | Trained on | Used for |
|---|---|---|
| **`benchmark`** | FLIP protocol, GB1 included | Literature comparability only (Step 2.2) |
| **`planning`** | GB1, TrpB4, TEV, ParD2, ParD3, DHFR fully held out | Everything in Phase 6, including H4 |

**Work.**
- [ ] Freeze the held-out set: **GB1, TrpB4, TEV, ParD2, ParD3** — excluded from reward-head
      *and* dynamics training. (PhoQ dropped; see 0.2.)
- [ ] **Hold out the ProteinGym assay ids too**, since 0.2 established that the landscapes live
      *inside* the training corpus rather than in separate files:
      `SPG1_STRSG_Olson_2014`, `SPG1_STRSG_Wu_2016`, `HIS7_YEAST_Pokusaeva_2019`.
      This makes the firewall more necessary, not less — the leak is now a silent one.
- [ ] Write `splits/` manifests with content hashes.
- [ ] Add a **CI test that fails** if a held-out protein's sequence (or a close homolog, by
      sequence identity threshold) appears in any training split.
- [ ] Add a CI test that fails if a `benchmark`-instance checkpoint is loaded by a Phase 6 script.

**Experiments.** The CI tests are the experiment. They must be seen to fail on a deliberately
poisoned split before being trusted.

**Go / no-go.** Hard gate. No training before the firewall tests pass and have been seen to fail correctly.

**Outputs.** `splits/*.json` + hashes; two CI tests; a one-paragraph statement in the paper's methods.

**✅ DONE (2026-10-27) — verdict: go.** The leakage surface was larger than this step assumed.
mmseqs found **7 leaks, 3 of them unanticipated**:

| Held-out | Leaks into | Identity | Anticipated? |
|---|---|---|---|
| GB1 | `SPG1_STRSG_Olson_2014`, `SPG1_STRSG_Wu_2016` | 100% | yes |
| GB1 | `SPG2_STRSG_Tsuboyama_2023_5UBS` | 89.2% | **no — homolog** |
| GB1, TrpB4 | FLIP2 `gb1`, `trpb` | 100%, 99.2% | **no — a source this plan added** |
| ParD3 | `F7YBW8_MESOW_Aakre_2015`, `..._Ding_2023` | 100% | **no — UniProt name matches neither landscape** |
| ParD2 | `F7YBW8_MESOW_*` | 71.2% | **no — homolog** |
| DHFR | `DYR_ECOLI_Nguyen_2023`, `..._Thompson_2019` | 100% | **no — only matched after translation** |

Three lessons worth carrying forward:

1. **Name matching would have missed four of seven.** `F7YBW8_MESOW` resembles neither
   "ParD2" nor "ParD3". Conversely `TRPC_SACS2` *looks* like TrpB and is unrelated.
2. **FLIP2, which this plan added as a training source, contains two held-out landscapes.**
   Adding a dataset is adding leakage surface.
3. **A protein-level search silently misses a nucleotide-coded landscape.** SSMuLA's DHFR is
   DNA; it only matched `DYR_ECOLI` once translated. The firewall translates before checking.

Result: 217 ProteinGym assays → **210 trainable, 7 excluded**; 0 residual sequence-level
leaks. 23 tests in `tests/unit/test_firewall.py`, every poison case blocked. Registry in
`splits/heldout.yaml`, hashes in `splits/manifest.json`.

---

## Step 0.4 — Encoder harness and embedding cache `M`

**Why.** Every later phase reads from this. Without a cache, repeated backbone forward passes
dominate runtime and make iteration painfully slow.

**Work.**
- [ ] One interface over ProSST (default), SaProt, ESM-C, ESM-2, returning **per-residue**
      `(L, d_h)` — never pooled at this layer.
- [ ] `Φ(WT)` pipeline: MSA retrieval + per-position conservation, reference structure,
      solvent exposure, per-site PLM marginals. Computed **once per protein**.
- [ ] Mutation-history encoding `E(m_1:t)`.
- [ ] Embedding cache keyed by `(backbone, sequence_hash)`; eviction policy.
- [ ] **Budget storage before committing.** Worked example: GB1 doubles at per-residue
      `d=128`, fp16 → `536k × 56 × 128 × 2 B ≈ 7.7 GB`. Fine. Recompute this for every dataset
      *before* launching a cache fill — per-residue latents scale with `L`, and this is where a
      naive run fills the disk overnight.

**Experiments.** Throughput and cache-hit benchmarks; verify per-residue outputs are not
accidentally pooled anywhere (unit test on tensor rank).

**Go / no-go.** Proceed when a full pass over the smallest dataset runs from cache.

**✅ DONE (2026-10-27).** SaProt fits comfortably — 1,243 MiB of weights, 1,363 MiB peak even
for T7 at 883 aa, against 3,707 MiB. *T7 was dropped from the landscape set by Step 1.1, so
883 aa is no longer the longest sequence in it — the storage budget derived from it is
conservative rather than wrong.* Per-residue output enforced in both `encode` and
`Cache.put`. Cache gives a **1,449× speedup** on a warm pass.

**⚠ Hardware constraint discovered, and it changes Phase 2 scheduling.** The GPU is a
**laptop GTX 1650 with a 50 W limit** sustaining **0.27 TFLOP/s**; profiling puts 98% of
encode time in the forward pass, so this is compute, not code. At **2–3.4 seq/s**:

| Job | Sequences | Time |
|---|---:|---|
| Phase 1 diagnostics (D1/D2/D4) | ~1,000–5,000 | **5–25 min — fine** |
| GB1 all-doubles | 536,000 | ~50 h |
| ProteinGym full corpus | 2,465,767 | **~9.5 days** |

Phase 0 and Phase 1 are unaffected — **Step 1.1 needs no encoder at all**. The constraint
bites at **Step 2.1**, where the reward head wants the full corpus. Decide then between
encoding once into the cache, using a smaller backbone for iteration, or renting a GPU for
the one-off pass. Do not discover this at Step 2.1.

**Outputs.** `encoder/` module; cache; storage budget table in `DATA_REGISTER.md`.

---

## Step 0.5 — Evaluation harness **and the additive null**, before any model `M` ⚠️

**Why.** This ordering is deliberate and is the most important process decision in the plan.
If the model is built first, it will be tuned against baselines that do not exist yet, and the
additive null will be implemented late, under pressure, by someone who wants it to lose.
Visani, Verma & DeWitt showed a *Science* paper's epistasis claims dissolving against exactly
this baseline. Build the judge before the defendant.

**Work.**
- [ ] Metrics module: per-assay Spearman; top-*k* recovery under fixed oracle budget;
      global-optimum hit rate; reciprocal-sign-epistasis trap escape rate; path-accessibility
      statistics; calibration curves; risk–coverage.
- [ ] **Additive null**: linear model over single-mutant effects, fit per landscape.
- [ ] **"Stack top-*k* beneficial singles"** heuristic.
- [ ] Greedy optimiser (will later run on the project's own reward head). *Built single-step;
      superseded the same day by the 5-restart definition — see the results below.*
- [ ] Experiment tracking: config hash, git SHA, seed, dataset manifest hash on every run.
- [ ] A `report_additive_comparison()` helper that every planning experiment must call, emitting
      both the null's score **and** the correlation between model and null predictions.

**Experiments.** Validate metrics on synthetic cases with known answers (e.g. a landscape that
is additive by construction must give the null ~perfect score).

**Go / no-go.** Hard gate before Phase 2.

**Outputs.** `eval/` module; additive null implementation; tracking configured.

**✅ DONE (2026-10-27) — and it already changed H4.** This is the payoff of building the
judge first: running the baselines against the real landscapes, before any model exists,
showed that **H4 as written is close to unfalsifiable in the wrong direction**.

**Greedy hill-climbing with 5 random restarts, given the true oracle, reaches the global
optimum in 5/5 seeds on TrpB4, GB1, ParD2 and ParD3.** Only TEV resists — 100 restarts finds
it in 2/5 seeds, reaching 87% of maximum.

| Landscape | additive R² | null Spearman on order ≥2 | greedy@1 | greedy@5 | greedy@100 |
|---|---:|---:|---:|---:|---:|
| **TEV** | 0.048 | **−0.005** | 0/5 | **0/5** | 2/5 |
| TrpB4 | 0.257 | 0.070 | 0/5 ‡ | 5/5 | 5/5 |
| GB1 | 0.194 | 0.476 | 0/5 | 5/5 | 5/5 |
| ParD2 | 0.842 | 0.844 | **1/1** † | 5/5 | 5/5 |
| ParD3 | 0.852 | 0.890 | 0/5 | 5/5 | 5/5 |

**⚠ SUPERSEDED (2026-11-26) by Step 1.1 — read that section before using any number above.**
Two corrections and one reversal:

- **†** ParD2's greedy@1 was transcribed as 0/5 here; the tracker recorded **1**. With one
  restart the walk is deterministic, so the cell is 1/1, not 0/5.
- **‡** This column was measured at **max_steps = 5**. The pre-registered limit is **20**, at
  which TrpB4's greedy@1 is **1** — the walk reaches the optimum from the wild type in 7 steps,
  wandering through intermediate residues rather than taking a shortest path. So single-restart
  greedy solves **2 of 5** landscapes under the registered definition, not 0 of 5.
- The `additive R²` column is a full-data fit, which Step 1.1 showed measures noise and
  censoring as much as epistasis. TEV's 0.048 and the −0.005 beside it are read-noise
  artifacts: on the above-median-depth subset TEV's additive out-of-fold R² is 0.235.

The **definition** that came out of this step — greedy means 5 restarts, not single-step — is
unaffected and still correct. Restarts are what make the baseline strong: TEV goes 0.0 → 0.6
between 5 and 100 restarts. Only the supporting numbers were wrong.

Three consequences:

1. **H4 must be stated under a fixed oracle budget**, not as "peaks greedy cannot reach".
   Greedy needs only ~30 true evaluations to solve TrpB4. The honest question is whether
   planning finds better variants *per oracle call*, which is also the question a real
   campaign asks.
2. **The baseline is greedy-with-restarts, not greedy single-step.** Restarts are what make it
   strong, and omitting them would have produced a flattering comparison. *The original claim
   here — "a single greedy walk never finds the optimum anywhere (0/5 on every landscape)" —
   was wrong on two counts; see the corrections above. Single-restart greedy solves 2 of 5
   under the registered 20-step limit. The conclusion holds, the number did not.*
3. **TEV should be the primary landscape, not TrpB4.** It is the only one where planning has
   visible room: near-zero additive signal (null Spearman −0.005 on higher orders) *and*
   greedy fails. TrpB4 and GB1 become secondary, ParD2/ParD3 stay as near-additive controls
   where greedy succeeding is the expected result.
   *Right call, wrong reason. Step 1.1 found TEV's "near-zero additive signal" to be read
   noise — its own error bars cap any R² at 0.668, and at above-median depth its additive
   out-of-fold R² is 0.235 with a pairwise increment of +0.257. TEV stays primary because
   greedy failure there is total while real structured epistasis is present, and it must be
   used depth-filtered.*

Also measured: fitting the additive null on singles alone and extrapolating gives Spearman
**0.07 on TrpB4** and **−0.005 on TEV**, so single-mutant effects carry almost no information
about higher-order fitness there — genuine epistatic headroom. On ParD2/ParD3 the same
procedure gives 0.84–0.89, confirming them as additive controls.
*Superseded for TEV: "almost no information" was almost no signal. A near-zero extrapolation
Spearman is produced equally by epistasis and by noise, and Step 1.1 separated them. TrpB4's
0.07 does mean headroom (+0.344 structured); TEV's −0.005 did not, until the landscape was
depth-filtered.*

34 tests, every metric validated against a case with an analytic answer.

---

## Step 0.6 — Pre-register thresholds for H1–H4 `S`

**Why.** You asked not to forget anything. The thing researchers forget is **what they said in
advance would count as failure.** Writing it down now, timestamped and committed, is what makes
a later negative result publishable rather than embarrassing.

**Work.** Write `PREREGISTRATION.md`, committed and dated, fixing:
- [ ] **H1** — the Spearman range that counts as "competitive" against Kermut / Cerebra /
      ProSST zero-shot, and the margin over the additive null that counts as real.
- [ ] **H2** — the difference in multi-step error growth (A vs B) that counts as A winning,
      and the cost ratio at which B's simplicity wins anyway.
- [ ] **H3** — what counts as a policy-class difference versus seed noise.
- [ ] **H4** — the global-optimum hit-rate margin over the additive null and over greedy that
      counts as support; **and the model–null prediction correlation above which H4 is declared
      falsified regardless of absolute performance.**
- [ ] For each: the action taken if the threshold is missed.

**Go / no-go.** Hard gate. Thresholds are not edited after Phase 1 begins; if they must be,
the edit is logged with a reason and the original kept visible.

**Outputs.** `PREREGISTRATION.md`.

**✅ DONE (2026-10-27) — verdict: go.** `PREREGISTRATION.md` registers H1–H4 with every number
grounded in a Step 0.2–0.5 measurement rather than chosen for convenience, and `plan.yaml`
carries the machine-checked form. 4.2 and 6.2 had **no thresholds at all** before this step.

Ambiguities that would have let a threshold be reinterpreted later are now fixed in advance:
**"greedy" means 5 random restarts** (single-step finds the optimum on 0/5 landscapes and
would pass vacuously), **"strongest baseline" means the maximum** over all four, and the
**oracle budget is B=100** swept over {30, 100, 300}.

Six pre-Phase-1 revisions are logged in the document, the largest being H4's reframing and
the TrpB4 → TEV switch. An amendment table is in place for anything after Phase 1 begins.

`tests/unit/test_preregistration.py` (19 tests) ties the document to `plan.yaml` so the two
cannot drift apart silently — verified by renaming one threshold and watching three tests fail.

Step 1.1's gate was corrected here too: its aggregates were `all`, which would have **failed
by design** on the near-additive ParD controls. The gate is existential — one landscape with
headroom suffices — so they are now `max`/`min`. Checked against measured data: it passes on
TEV alone (non-additive 0.952, greedy 0/5), exactly as predicted. *And for the wrong reason —
Step 1.1 showed that 0.952 to be read noise. The gate did pass on TEV, but the landscape
carrying real headroom at the registered threshold is TrpB4 at 0.743.*

---

# Phase 1 — Kill-shot diagnostics

Days of work, no training, each one capable of redirecting the project. Run **1.1 first** — it
is the one that can invalidate the premise.

---

## Step 1.1 — D3: Epistasis headroom audit `S` ⚠️ **RUN THIS FIRST**

**Why.** This is the experiment the whole project should be gated on, and it was not in the
original plan at all. If the target landscapes are close to additive, then **there is no valley
to cross**, H4 is vacuous, and no architecture can fix it. Finding this out in days instead of
months is worth more than any other single result here. It also produces, as a by-product, the
exact additive-null numbers the paper will need in every later table.

**Work.**
- [ ] Fit additive models to: **TrpB4 and TEV (primary), GB1 (third)**, GB1 all-doubles, the
      nine TrpB 3-site landscapes, and a stratified sample of HIS3 hypercubes (dimensions 3–9).
- [ ] **Negative controls: ParD2, ParD3** (non-additive fraction 0.148–0.158, near-additive)
      **and protein-level DHFR** (added by this step: 78% additive, greedy 0.9).
      A planner whose advantage is real should show little or none on these.
- [ ] A first pass is already done in 0.2 (`scripts/audit_landscapes.py`,
      `data/processed/landscape_audit.json`); 1.1 extends it with path-level analysis.
- [ ] Fit pairwise (and where data allows, third-order) models.
- [ ] Handle censoring explicitly — see Step 2.1.

**Experiments.**
- [ ] Fraction of fitness variance explained by additive / pairwise / higher-order terms, per landscape.
- [ ] Count of reciprocal-sign-epistasis pairs.
- [ ] **Fraction of global optima reachable by greedy hill-climbing from wild type**, versus
      requiring an indirect path — i.e. how often the phenomenon H4 targets actually occurs.
- [ ] How much of the achievable fitness gain the "stack top-*k* singles" heuristic already captures.

**⚠ Read the dead fraction before the R².** 0.2 measured GB1 at **92% dead** — a large part of
what its additive model fails to explain is a floor-dominated distribution, not exploitable
epistasis. TrpB4 (0% dead) and TEV (0.3% dead) do not have this problem, which is why they
are primary. Never quote a non-additive fraction without the dead fraction beside it —
**or without the reliability ceiling**, which is the artifact this step actually tripped over:
TEV is 0.3% dead and still had a third of its "epistasis" come from read noise.

**Go / no-go.**
- **Go** if a material fraction of variance is non-additive **and** greedy fails to reach the
  optimum often enough for planning to have room.
- **Rescope** if landscapes are near-additive or greedy nearly always succeeds. The honest
  pivots are in Step 8.3 — and this outcome is itself a publishable finding given the
  Visani and Wittmann critiques.

**Outputs.** `diagnostics/epistasis_audit.md` + figures; additive-null reference numbers for
every landscape, frozen and reused everywhere downstream.

**✅ DONE (2026-11-26) — verdict: go.** See `diagnostics/epistasis_audit.md`. Both gate
conditions pass (`nonadditive_variance_fraction` max 0.972, `greedy_optimum_hit_rate` min
0.00) — **and the metric they pass on is the wrong metric.** `1 − additive R²` is
rank-correlated with exploitable epistasis at **ρ = −0.49** (p = 0.052, n = 16): the three
landscapes it ranks highest have almost none. The figure that separates epistasis from noise
is the **out-of-fold increment from interaction order 1 to order 2**, now the reporting
standard.

Five things changed as a result:

1. **Six of sixteen landscapes dropped** — T7 and TrpB3A/B/C/F/H, all with increments ≤ 0.043.
2. **TEV must be depth-filtered.** Its reliability ceiling is R² ≤ 0.668; at full depth its
   increment is +0.030, at above-median depth +0.257. It stays primary, but the registered
   reason ("additive signal absent") was measuring read noise.
3. **DHFR is now a third negative control**, protein level only. Its 9 sites are nucleotides;
   translated it is a complete 3-site landscape that is 78% additive with greedy solving it 0.9.
4. **GB1's epistasis is real** (+0.421 depth-filtered) — a fifth of its raw figure is floor
   censoring, but unlike TEV none of it is noise.
5. **Greedy's oracle cost conflicts with H4's budget** — see the new blocking requirement on
   Step 6.3 below.

**⚠ Corrected the same day.** `Landscape` was using a **dead variant** as the wild type
— it inferred the modal residue per site, which is arbitrary on a combinatorially complete
landscape. Both gate metrics, the whole order decomposition, the landscape-set decisions and
the HIS3 depth curve are unaffected; path accessibility, reciprocal-sign counts, stack-top-k
and greedy-from-wild-type are not. From the verified wild type, path accessibility on TEV and
TrpB4 is **0.000**, and 5-restart greedy solves none of GB1/TEV/TrpB4 reliably (0.7, 0.0,
0.4). The case for planning is stronger; Step 0.5's "greedy solves 4 of 5 landscapes", which
drove H4's reframing, was the artifact. ParD2, ParD3 and ten others still have unresolved wild
types — see `DATA_REGISTER.md`. **Resolving ParD2/ParD3 blocks H4**, since a negative control
needs a correct starting point.

**The depth result is the one that matters most.** On 1,200 HIS3 hypercubes at dimensions 3–9,
greedy's hit rate falls from **0.906 to 0.242** and monotone path accessibility from **0.609 to
0.095**, while reciprocal sign epistasis goes from 14% to 63% of hypercubes. The order-1
variance share plateaus near 0.27 from dimension 7, so what grows with depth is the number of
ways to be trapped, not the degree of non-additivity. This is the project's premise, measured
for the first time — and it is only measurable beyond four sites, which is why the HypercubeME
extraction was worth running.

---

## Step 1.2 — D1: Structure invariance under point mutation `S`

**Why.** Confirms or refutes the removal of the per-step structure stream — the largest
architectural change in the revision. Produces the figure that preempts the most predictable
objection, and if it comes out the other way, tells you which mutation classes deserve a
conditional structural update.

**Work.**
- [ ] Select ~50 proteins spanning length and fold diversity.
- [ ] ~20 single mutants each, deliberately including known strongly destabilising substitutions.
- [ ] Fold wild type and mutants; extract structural embeddings under both a GVP encoder and
      structure tokens.
- [ ] **Establish the encoder's numerical noise floor** (same sequence, repeated passes) — the
      comparison is meaningless without it.

**Experiments.**
- [ ] TM-score and Cα RMSD, mutant vs wild-type prediction.
- [ ] `‖h_struct_WT − h_struct_mut‖`, against the noise floor.
- [ ] Stratify by substitution type to find any class that *does* move the structure.

**Go / no-go.** If displacement is at noise level, the removal is empirically justified — keep
the figure. If a identifiable class moves, document it and consider a conditional update rather
than reinstating per-step folding wholesale.

**Outputs.** `diagnostics/d1_structure.md`; paper figure.

**✅ DONE (2026-11-26) — verdict: keep the decision, replace the reason.** See
`diagnostics/d1_structure.md`. 1,188 ESMFold folds on a rented A40, 36 minutes, ~$1.05.

The premise was that a point mutation barely moves the predicted structure. It moves, and
**in proportion to how destabilising the mutation is**: Cα RMSD 0.210 → 0.541 Å and 3Di
Hamming 0.0295 → 0.0896 across the stabilising → severe bands, monotone on both metrics.
Every wild type was folded **twice**, and all 54 gave bitwise identical 3Di (floor exactly
0.0) with an RMSD floor of 3.4e-15 Å, so the signal is unambiguous. Without that second
fold the claim could not have been falsified.

But TM-score is **0.9838** and median RMSD **0.32 Å** — the global fold is untouched — and
a fold costs 30 s. **Drop the per-step stream for cost and a static fold, not for
invariance.**

**The sharper finding: the structure channel actively hurts.** Re-running Step 1.3 with
these folds, SaProt's correlation with |ddG| falls from +0.459 to **+0.304** (d=128:
0.473 → 0.332), while ESM-2 — which ignores 3Di, and returned byte-identical numbers as a
control — sits at **+0.445 / +0.502**. ESMFold hands back a confident folded structure even
at ddG ≤ −2, so the 3Di tokens assert "still folded" for destabilised proteins. **ESM-2 is
now the leading backbone**; confirm on H1 at Step 2.2 before making it permanent.

---

## Step 1.3 — D2: Latent capacity and dimension `S`

**Why.** Decides the pooling question by measurement rather than argument, and fixes `d`.
If neither pooled nor per-residue displacement tracks stability, the frozen-backbone strategy
itself needs revisiting before anything is trained.

**Work.** Compute latent displacements on Tsuboyama under each candidate backbone.

**Experiments.**
- [ ] Correlation of `‖z_WT − z_mut‖` with `|ΔΔG|`, **per-residue versus mean-pooled**.
- [ ] Sweep `d ∈ {64, 128, 256, 512}`.
- [ ] Sweep backbone: ProSST, SaProt, ESM-C, ESM-2 650M.

**Go / no-go.** Per-residue should track `|ΔΔG|` where pooled does not — that is the revision's
central claim about the latent. If both fail, stop and reconsider the encoder before Phase 2.

**Outputs.** `diagnostics/d2_latent.md`; chosen `d` and backbone, with the numbers behind the choice.

**✅ DONE (2026-11-26) — verdict: go, but the stated reason does not survive.** See
`diagnostics/d2_latent.md`. 1,000 Tsuboyama mutants with measured ddG, on the laptop.

The go/no-go asked whether per-residue tracks |ddG| **where pooled does not**. Both track it,
about equally: Spearman against |ddG| is **+0.459 per-residue (Frobenius) versus +0.410 pooled**
on SaProt, and +0.445 versus +0.361 on ESM-2. A 0.05–0.08 advantage is real but not the
categorical difference the proposal describes.

The attenuation *mechanism* is confirmed as a different claim: pooled displacement shrinks with
length (ρ = −0.174 SaProt, −0.307 ESM-2 against L) while per-residue displacement at the
substituted site does not. So pooling dilutes a point mutation as O(1/L) predicts — but over
36–72 residues the dilution still leaves ρ ≈ 0.4. **Per-residue latents stay, on Step 1.4's
position argument, not this one.**

**`d` is fixed at 128.** The out-of-fold projected sweep gives SaProt 0.449 / 0.473 / 0.493 /
0.511 and ESM-2 0.503 / 0.502 / 0.506 / 0.511 at d = 64 / 128 / 256 / 512, against 0.459 and
0.445 unprojected. d=128 already matches or beats the raw 1280-dimensional norm — PCA is
discarding directions that carry no stability signal — and 4× larger buys ≤ 0.04. This unlocks
the 10× cache reduction the rental plan depends on (1.7 TiB → 170 GiB for ProteinGym).

**Backbone: resolved 2026-11-27, and the answer is about the channel, not the model.** Three
numbers, not two: SaProt **no-3Di +0.459**, ESM-2 **+0.445**, SaProt **+3Di +0.304**. Feeding
the predicted structure costs SaProt 0.155, because the predictor reports a folded structure
for destabilised mutants. *A first reading of this compared ESM-2 against SaProt+3Di only and
concluded ESM-2 had won; that was withdrawn once Step 2.1's trained head gave SaProt +0.337
against ESM-2's +0.209.* **SaProt stays the default, run without 3Di.** Confirm on H1.

---

## Step 1.4 — D4: Inverse-dynamics feasibility probe `S`

**Why.** The inverse-dynamics anchor is the most load-bearing new component in the revised
architecture. Before building it into a training loop, check the precondition: is the applied
mutation even recoverable from frozen embeddings? If not, the latent carries no action signal
and the anchor cannot do its job.

**Work.** Small head trained on frozen `(Z_WT, Z_mut)` pairs to predict `(i, AA_new)`.

**Experiments.**
- [ ] Top-1 / top-5 accuracy for position `i`, and for amino acid `j` given `i`.
- [ ] Per-residue versus pooled latents (pooled should be much worse — a useful confirmation of D2).
- [ ] Accuracy as a function of protein length `L`.

**Go / no-go.** Position recovery must be well above chance (`1/L`). If not, revisit the
adapter and latent dimension before Phase 3.

**Outputs.** `diagnostics/d4_inverse.md`.

**✅ DONE (2026-11-26) — verdict: go, decisively.** See `diagnostics/d4_inverse.md`. 1,080
pairs over 54 proteins (36–390 residues), on the laptop.

**Position top-1 = 0.999 against a chance of 0.019 — 53×**, and it is *parameter-free*:
residues are ranked by how far they moved and the substituted one read off the top, so nothing
is fitted and the number cannot be a capacity artifact. Median rank of the true position is 0.
New-residue top-1 is 0.999 out of fold. The precondition for the inverse-dynamics anchor holds
with a wide margin.

**The pooling claim is narrower than the proposal states.** For *position*, pooling is not worse
but impossible — a pooled latent has no per-position structure to rank, and this is the
architecturally decisive half. For *residue identity* pooling costs almost nothing: 0.942 against
0.999 top-1, same mutants and classifier. Pooling shrinks the difference vector's magnitude but
preserves its direction, and a linear classifier reads the direction. Attenuation is not
destruction. The attenuation itself shows up as the share of movement at the substituted residue
falling from 11.8% (L<50) to 6.3% (L>100) — while position top-1 stays at 1.000 throughout.

**Design note for Phase 3:** the anchor's task is nearly free at this difficulty, so an
inverse-dynamics loss on single substitutions will contribute little gradient. If it is meant to
shape the latent it may need a harder variant — multi-step actions, or prediction from a noised
latent.

---

## Step 1.5 — Phase 1 gate: consolidate and decide `S` ⚠️ **GATE**

**Why.** Four diagnostics, each capable of redirecting the project, are only useful read
together and against what was registered. Without this step the project drifts into Phase 2
by default.

**Work.** A single consolidated report reconciling 1.1–1.4 against `PREREGISTRATION.md`.
Decide explicitly: proceed, adjust, or rescope. Log the decision.

**Outputs.** `diagnostics/phase1_gate.md`; logged gate decision.

**✅ DONE (2026-11-27) — verdict: PROCEED.** See `diagnostics/phase1_gate.md`. Total GPU
spend for all of Phase 1: **$1.05**.

Three H4 landscapes have verified wild types and real headroom — GB1 +0.421, TrpB4 +0.344,
TEV +0.257 structured epistasis, with path accessibility 0.000–0.208 and greedy failing
30–100% of the time. The two controls are clean: path accessibility **1.000**, zero
reciprocal-sign traps, stack-top-k capturing 100% of the gain. **Difficulty rises
monotonically with depth** — greedy 0.906 → 0.242 and path accessibility 0.609 → 0.095 over
HIS3 dimensions 3–9 — which is the only evidence above horizon 4 and the most direct support
for multi-step planning. The inverse-dynamics precondition holds at **53× chance**.

**The usable set is smaller than Step 1.1 implies.** TrpB3D/E/G/I have sound
structured-epistasis figures but **unresolved wild types**, so every wild-type-anchored
number for them is unusable (TrpB3D reports 97.3% of variants above its "wild type"). Phase 1
delivers **three H4 landscapes and two controls**, not nine.

**Four conditions carried into Phase 2:**

1. ~~ESM-2 becomes the default backbone~~ — **withdrawn 2026-11-27.** **SaProt stays the
   default, run without its 3Di channel**; ESM-2 is the comparator. The gate compared ESM-2
   against SaProt's *worst* configuration; SaProt-no-3Di was already ahead, and Step 2.1's
   trained head confirms it (+0.337 vs +0.209). Still settled on H1.
2. **Reconcile B = 100 with the registered greedy before Step 6.3** (already blocking there).
3. **Resolve ParD2/ParD3 variable positions** — needed to encode the controls as whole
   proteins for Phase 6. CPU work, needs Ding et al. 2023.
4. **Do not reopen the TrpB3 landscapes** without resolving their wild types first.

**A pattern worth naming.** Four Phase 1 findings have the same shape: *the decision was
right and the recorded reason was wrong* — pooling attenuation, structure invariance,
greedy's success rate, and the gate metric itself. Each was an instrument artifact read as
biology: read noise, a dead reference variant, a too-short step limit, a predictor
insensitive to destabilisation. Standing rules 7 and 8 were added for this, and Step 1.2's
fold-the-wild-type-twice floor is the pattern to repeat wherever a displacement is claimed.

---

# Phase 2 — Reward head

The reward head is the foundation. A planner on top of a weak reward model is a machine for
generating confident nonsense, so this phase must clear its bar before Phase 3 starts.

---

## Step 2.1 — Implement and train `M`

**Why.** Grounds the latent in experimental measurement and supplies the signal every later
phase optimises.

**Work.**
- [x] Shared trunk on pooled latent (pooling happens **here and only here**).
- [x] Stability target: SmoothL1 on ΔΔG / ΔG.
- [x] Fitness target: **per-assay standardisation + pairwise ranking loss** — never regress raw
      fitness across assays, the values are not comparable.
- [x] **Censoring, decided and documented.** The GB1 doubles have a measurement floor affecting
      at least 30% of variants, and HIS3's growth assay has one too. Choose censored regression
      or principled exclusion, write down which and why. Silently regressing on floored values
      will corrupt every epistasis estimate downstream.

**Experiments.** Training curves; per-assay performance distribution, not just the mean.

**Go / no-go.** Proceed to 2.2 once stable. **Met** — training is stable (ranking loss
0.693 → 0.446, mean ρ spread ±0.012 over inits), and 2.2 is where the number is judged.

**Outputs.** `reward/` module; trained `benchmark` and `planning` instances (Step 0.3).

**✅ DONE (2026-11-27).** See `diagnostics/reward_head.md` and `diagnostics/fitness_head.md`. Module
`biodreamer/reward/` built (266k trainable params), censoring decided by measurement, and
the stability target trained. No GPU needed — Steps 1.3/1.4 had already cached the latents.

**Censoring, decided.** The two targets needed different answers and neither matched the
options this step anticipated. *Fitness:* 3 of the 7 H1 assays carry a detection limit, one
with **31.9% of variants at a single exact value** — and the modal share, not the floor
fraction, is the diagnostic (Q6WV12 has 15.4% near its floor but only 0.9% at any one
value, a soft tail). Excluding them discards "this variant is dead"; regressing on them
asserts a value the assay never produced. So: **rank, and drop pairs where both members are
censored.** *Stability:* only 0.01% of dG values reach a rail, so there is nothing to
censor — but 9.7% have a 95% CI wider than 1 kcal/mol, so it is **inverse-variance
weighted** instead.

**First training run**, cross-validated over held-out **proteins** (splitting by mutant
would measure memorised protein identity — 20 mutants of a domain share 95% of residues):

| | pooled ρ | per-protein median | p10 | ρ>0 | ρ>0.3 |
|---|---:|---:|---:|---:|---:|
| **SaProt** (no 3Di) | **+0.337** | **+0.753** | +0.311 | 100% | 90% |
| ESM-2 650M | +0.209 | +0.598 | +0.172 | 92% | 80% |

**This is the frozen-encoder baseline H1 registers against** (`spearman_mean_vs_frozen_
regression > 0`) — no world model exists yet, so this *is* that comparator. Phase 3 must
beat +0.337 / +0.753 to have added anything.

**✅ NOW COMPLETE (2026-11-27).** See `diagnostics/fitness_head.md`. The ProteinGym
corpus is encoded (11 assays, 946,365 pooled SaProt vectors, 2.25 GB, ~$3 of A40) and
both instances are trained. **The fitness target learns real signal and still ties with
counting mutations:**

| instance | assays | mean ρ | median | chance band | order-only control | H1 needs |
|---|---:|---:|---:|---:|---:|---:|
| **planning** | 7 | **+0.260 ± 0.012** | +0.370 | 0.098 | **0.312** | 0.55 |
| **benchmark** | 11 | **+0.290** | +0.347 | 0.113 | **0.303** | 0.55 |

Above chance on 6/7 and 10/11 assays, by 3–11× — so the head is not reading noise. But a
predictor that ignores the protein and reads only substitution count scores 0.31, and the
trained head does not beat it on average. Order-only ρ is negative on all 11 assays
(−0.125 to −0.505): training is capped at order ≤2 and testing is order ≥3, so the
dominant signal off the end of the training distribution is depth.

Two assays fail outright — **PHOT_CHLRE** sits inside its chance band (+0.082 / +0.181)
and is 58% of the planning test set; **GCN4_YEAST** ranks backwards on every run (−0.088
to −0.313) from 88 training variants.

**The control had to be fixed first.** One untrained head scored +0.517 on PHOT, implying
training had destroyed it. Twenty random inits on PHOT give mean −0.031 with **sd 0.248**
— that +0.517 was a draw from a wide null, not a result. The control is now mean |ρ| over
10 seeds. Fifth instance in this project of an instrument artifact read as a finding; the
standing rule is now that **a control which is a single draw needs its variance measured
before its value is used.**

**Depth-stratified pair sampling was tried and it fails.** Implemented as
`equal_order_frac` with 7 tests; planning mean ρ goes +0.260 → +0.257 → +0.228 at
fractions 0.0 / 0.5 / 1.0. The premise was wrong: 441 singles against 1,447 doubles means
**84.6% of pairs are already equal-order**, so there was no depth shortcut in the sampler
to remove. Default stays 0.0.

**The real finding is that the head and depth are complementary.** Measured within a
single mutation depth, where depth carries no information, the head ranks variants at
**+0.18 to +0.36 on five of seven assays** — skill the order-only baseline has none of.
A fixed 50/50 rank average of the two reaches mean ρ **+0.375** (CAPSD +0.637, GFP
+0.567, both at or above the 0.55 threshold) against +0.252 for the head and +0.312 for
depth alone. `PHOT_CHLRE` is the exception: ρ(pred, order) = −0.472 and within-order ρ
−0.028, so its apparent +0.094 was entirely depth, which is why stratifying hurt it most.

**The depth-aware head is built and it is the best configuration so far.** Score becomes
`fitness(h) − softplus(beta)·order`, softplus so the penalty cannot invert:

| | mean ρ | median | min | all positive |
|---|---:|---:|---:|---|
| head alone, `planning` | +0.260 | +0.370 | −0.175 | no |
| **depth-aware, `planning`** | **+0.384** | +0.413 | +0.099 | **yes** |
| **depth-aware, `benchmark`** | **+0.393** | +0.393 | +0.003 | **yes** |

Every assay positive for the first time, GCN4 included, and the sequence component is
undamaged (seq-only +0.247 against +0.252 standalone). `linear` was the pre-specified
prior and is the one that works; `log` gives +0.295 and is reported as a sensitivity
rather than selected against.

**`beta` is not a fitted parameter.** It moves 9% from its init over 300 epochs, and
across a 120× sweep of that init it always stays where it started: mean ρ runs +0.331 to
+0.407, every assay positive throughout. The order-1-versus-order-2 contrast cannot
identify it. So it is a hyperparameter, the robustness across it is the result, and the
precise +0.384 is not an optimum. The best init (+0.407) is deliberately not quoted —
selecting it would spend the pre-registration on H1's own test set.

Still short of 0.55, and the chance band rose to ~0.30 because the control heads carry the
depth penalty too, so the learned component's margin is about +0.08. Depth-invariant input
is recorded as the **wrong** idea: depth was information the head was failing to use, not a
confound to divide out.

**The three remaining levers were all pulled and none moves the mean:**

| configuration | mean ρ | seq-only | within-order |
|---|---:|---:|---:|
| depth-aware, shared weight | **+0.384** | +0.247 | +0.161 |
| + per-assay depth weight | +0.389 | +0.252 | +0.167 |
| + joint stability | +0.377 | +0.196 | +0.147 |

Against an init spread of ±0.012, +0.389 and +0.384 are the same number. The per-assay
weights all land within ±0.11 of the shared 0.627 — one assay's order-1-versus-2 contrast
identifies them even less well than the corpus's does. Joint stability **redistributes
rather than improves**: `PHOT_CHLRE`'s within-order ρ goes −0.033 → +0.210 while `CAPSD`
goes +0.358 → +0.222, and the sequence component weakens overall (+0.247 → +0.196), so the
stability task is taking trunk capacity rather than sharing structure.

**A per-assay affine output is provably a no-op** and is struck off the list with a test:
H1 scores per-assay Spearman, invariant under any increasing per-assay rescaling.

**`GCN4_YEAST` is unlearnable, and no exclusion is applied.**
`scripts/trainability_screen.py` judges each assay on the **training split only** —
5-fold OOF ridge inside the ≤300 order≤2 rows. GCN4 scores **−0.120**: a tuned RidgeCV
finds no in-sample signal in its 88 variants, so its negative test score is the data and
the encoder, not the architecture. But the same criterion flags `Q8WTC7` at −0.012, which
**transfers fine at +0.330** — so in-sample signal does not predict transfer and the
screen is not usable as a drop rule. Its threshold is deliberately not retuned to catch
only GCN4; that would reverse-engineer a criterion from test scores. Report H1 on all
assays as primary; a GCN4-excluded subset is a labelled secondary justified on sample size
alone (88 against the protocol's 300), disclosing that 150 was chosen knowing GCN4 had 88.

**The cheap levers are exhausted and Phase 2 should be read as heading for a 2.2 no-go.**
`planning` sits at +0.384 against 0.55. What remains is not tuning: a stronger or
non-frozen encoder (every configuration above reads the same 1280-d pooled vector, and the
within-order ceiling across all of them is ~+0.21), or more low-order data per assay, which
the registered cap forbids for `planning` and so is a 2.2 question about comparability
rather than a free knob. The 2.2 gate already prescribes the response: *fix the reward
model before Phase 3.*

**This is not H1.** Step 2.2 still owes the additive null and the literature baselines.
The order-only control is deliberately weaker than the additive null — it fits nothing —
so the additive null should score above 0.31. The order ≥3 set was not tuned against; the
recipe is the stability run's.

---

## Step 2.2 — Benchmark against the literature and the null `M`

**Why.** H1. Establishes whether the reward head is competitive — and whether it beats the
additive null, which is the claim that actually matters.

**Work.** Comparison harness; obtain or reimplement baselines.

**Experiments.** On ProteinGym singles and multiples folds, and the FLIP protocol
(**`benchmark` instance only** — see the two-instance rule in Step 0.3):
- [ ] vs **additive null** ← the decisive one
- [ ] vs Kermut, ProteinNPT, MULTI-evolve, Cerebra atlas
- [ ] vs ProSST / VenusREM zero-shot
- [ ] vs a regression head trained directly on the frozen encoder (isolates what the world-model
      training actually adds)
- [x] Higher-order extrapolation: train on <300 singles+doubles, test on unseen 3+ mutants —
      the protocol the Cerebra and MULTI-evolve numbers use, so results are comparable.
      *This is not a separate run: it is the H1 protocol itself.* `h1_split` caps training
      at 300 order≤2 variants and `H1_TEST_MIN_ORDER = 3` makes the test set every unseen
      order≥3 variant (`scripts/h1_benchmark.py:140`), so every H1 number in this step is
      already a higher-order extrapolation number.

**Go / no-go.** Must beat the additive null and land in range of Kermut / Cerebra. If it does
not, **do not proceed to Phase 3** — fix the reward model. A planner cannot rescue a bad oracle.

**Outputs.** `results/reward_benchmark.md`; H1 verdict against `PREREGISTRATION.md`.

### ⚖️ Verdict 2026-12-01 — H1 **RE-SCOPED**, and the re-scope is the result

Recorded as `rescope` rather than `go` or `no-go`, because the two readings of H1 on the
record are both correct and are **of different models**:

| reads | model | `spearman_mean` | `frac_beating_null` | |
|---|---|---:|---:|---|
| this step's own runs | 266k depth-aware head on the frozen mean-pooled SaProt vector | 0.44 | 0.545 | **FAIL** |
| the Phase 2 gate | GP + MSA-based zero-shot prior + ProteinMPNN structure kernel | **+0.574** | **0.909** | **PASS** |

No threshold was edited at any point, and the measured assay-difficulty offset was **not**
applied — 0.55 clears unadjusted. The step's 0.44 is a later split seed of the same
benchmark that first read 0.409; the spread is split-seed, not training-seed.

**Why `go` would overclaim and `no-go` would underclaim.** The number that decides the
claim is what this project's own representation contributes, and it is small: the whole
266k head buys **+0.019** over `RidgeCV(pooled_embedding ++ mutation_count)` and **loses to
it on median**, and 61% of its +0.409 was a mutation counter (within-order ρ +0.161
against the composite GP's +0.417). What closed the gap to 0.574 was a **published
alignment-based prior worth +0.096**, against +0.049 for the structure kernel and −0.002
for the structure mean term. So:

> H1 is a **pass for the completed pipeline** and a **fail for the hypothesis that a
> world-model-trained frozen mean-pooled representation is competitive**. The pipeline
> that passes is one whose decisive component is third-party and was never this project's
> contribution.

That is the claim the rest of the record supports, and it is the only reading of H1 that
survives the question *"what did the world model add?"* — because it answers it.

**Nothing was blocking this verdict.** `vs_literature` is closed (see below),
and `higher_order_extrapolation`, `vs_additive_null_run`, `vs_frozen_regression`,
`vs_zeroshot` and `zeroshot_as_prior` are all measured and recorded under other
experiment ids. The tracker's "declared but not yet run" flags on this step are labelling
artifacts, left rather than papered over with runs that would only relabel measurements
already in the ledger.

**❌ H1 FAILED (2026-11-27). PHASE 3 IS BLOCKED.** See `results/reward_benchmark.md`.
`benchmark` instance, 11 assays, 943,411 unseen order ≥ 3 variants, CPU only. No threshold
was edited; the script wrote the verdict whichever way it fell.

| condition | threshold | measured | |
|---|---|---:|---|
| `spearman_mean` | ≥ 0.55 | **+0.409** | **FAIL** |
| `margin_over_additive_null` | > 0.05 | +0.085 | PASS |
| `frac_assays_beating_null` | ≥ 0.70 | **0.636** (7/11) | **FAIL** |
| `spearman_mean_vs_frozen_regression` | > 0 | +0.108 | PASS |

**A note on the tracker's "declared but not yet run" flag for this step (2026-12-01).** It
lists `higher_order_extrapolation`, `vs_frozen_regression` and `vs_additive_null_run` as
unrun. All three are **measured**; they are recorded under the `vs_additive_null`
experiment id rather than under their own, because one script produces all of them in one
pass. `h1_benchmark.py` computes `frozen_regression_mean` and
`spearman_mean_vs_frozen_regression` (that is `vs_frozen_regression`), writes `h1_pass`
and `margin_over_additive_null` (that is `vs_additive_null_run`), and does it all on the
order≤2 → order≥3 split (that is `higher_order_extrapolation`). The flag is a labelling
artifact, not missing work, and it is left rather than papered over with runs that would
only relabel measurements already in the ledger.

**The finding that matters more than the verdict:**

| method | mean ρ | median |
|---|---:|---:|
| reward head (266k params, depth-aware, ranking loss) | **+0.409** | +0.404 |
| **frozen ridge + mutation count** | **+0.390** | **+0.425** |
| additive null (one coefficient per substitution) | +0.324 | +0.347 |
| frozen ridge, no mutation count | +0.301 | +0.355 |

**The whole reward head buys +0.019 over `RidgeCV(pooled_embedding ++ mutation_count)`,
and loses to it on median.** `spearman_mean_vs_frozen_regression` passes at +0.108 only
because the registered baseline omits mutation count; add that one column and the margin
falls fivefold. So Step 2.1's conclusion that the head needed depth was right, but so does
a ridge, and once both have it they are the same model.

**The additive null wins outright on four assays** — `Q6WV12` +0.518 against +0.388. Those
assays are substantially additive, which is uncomfortable for the project's premise that
structured epistasis is there and exploitable. The head's wins are real but concentrated:
`CAPSD` +0.659 against a null of +0.196 on 30,963 unseen variants.

**Diagnosis in the pre-registered order — the encoder is the binding constraint and the
rest are acquitted.** Adapter capacity: Step 1.3 swept d = 64…512 and 128 already matches
the unprojected 1280. Loss: the ridge *is* the regression comparator and it ties.
Per-assay normalisation: provably irrelevant, per-assay Spearman is invariant under
increasing per-assay rescaling. What remains is the representation — every configuration
reads the same 1280-d **mean-pooled** vector, a linear model on it matches a trained head,
and within-order ρ ceilings at ~+0.21 everywhere.

**❌ The pooled-cache suspect was TESTED AND CLEARED (2026-11-27).** See
`diagnostics/positional_readout.md`. A40 rental, 43 min, **$0.70**: four readouts of the
same frozen latents, same head, recipe, seed and capped test subsample, only the input
vector differing.

| readout | mean ρ |
|---|---:|
| `pooled` (baseline) | +0.410 |
| `mut_mean` (latents at the mutated positions) | +0.413 |
| `displacement` (variant − wild type, at those positions) | +0.408 |
| `pooled+displacement` | +0.413 |

**Spread 0.005, against an init spread of ±0.012 — one number.** Reading the mutated
positions, exactly what mean-pooling cannot do, changes nothing.

**And the length test fails in the wrong direction.** If pooling were the constraint its
damage would grow with length, so `displacement` should gain most on long proteins.
Measured: **Spearman(length, gain) = −0.484**, Pearson −0.575. The worst case for
`displacement` is `CAPSD` at 735 residues, the longest in the corpus (+0.658 pooled
against +0.562). Pooling helps *more* on long proteins — plausibly because a mean over
735 residues is a low-variance estimate of a global property while 5 mutated positions
are a high-variance estimate of a local one. This is not a null result; it points the
opposite way from the hypothesis.

**`pool_first` is exonerated and the 2.25 GB pooled cache stays.** The untested
generalisation from stability to fitness was correct. The cap is validated too: `pooled`
scores +0.410 here against H1's +0.409 uncapped, reproducing it to 0.001.

~~**So the encoder's representation is the ceiling, and every pre-registered diagnosis
item is now resolved** — capacity swept at 1.3, loss tied against a ridge, per-assay
normalisation provably irrelevant, readout shown not to matter. The remaining lever is
fine-tuning SaProt or moving to a backbone trained for variant effects. That is
materially larger than a $0.70 rental and **Phase 2 should be re-scoped against what a
fine-tune could plausibly buy before it starts.**~~

**↑ WITHDRAWN 2026-11-27, same day. The re-scope was done and it refuted the paragraph
above.** See `diagnostics/finetune_scoping.md`. Kept visible because it was the stated
justification for a rental.

Three things in it are wrong:

1. **"The encoder's representation is the ceiling" is false.** Kermut scores **0.62** on
   this exact protocol with a **frozen** backbone and a **mean-pooled** sequence kernel —
   the same input at the same pooling. Its 0.62 is not from pooled embeddings alone (it
   adds a structure kernel and a zero-shot prior mean), so the correct statement is
   narrower and still fatal: a frozen mean-pooled representation is demonstrably not what
   caps this task at 0.409.
2. **The diagnosis enumerated only components this model has.** Capacity, loss,
   normalisation and readout were each acquitted, and the conclusion treated that list as
   exhaustive. It could not detect a component the model **lacks entirely** — and that is
   where the gap is. Every method above 0.55 on this protocol carries a **pretrained
   likelihood** as a separate term: Kermut as the GP prior mean, ProteinNPT as input
   features, PoET as the score itself. This project has never computed one, and
   `vs_zeroshot` has stood unchecked in this step since it was written.
3. **"Materially larger than a $0.70 rental" was wrong about cost as well as value.**
   Fine-tuning ESM-2 with the relevant recipe is **4 minutes per assay on an H100** —
   cheaper than the positional-readout rental it was being contrasted with. A fine-tune is
   deprioritised on *measured payoff*, not price: at n = 128 multi-mutants it buys
   **+0.003** over a frozen pooled head with the same ranking loss, and **−0.015** at
   n = 512. The registered cap of 300 sits inside that crossover.

The lever order that replaces it is **Step 2.4**, and a fine-tune is last on it.

One exception worth remembering, not acting on: `PHOT_CHLRE` gains **+0.174** from
displacement, and it was the assay with no within-depth signal under pooling. One assay
of eleven, 118 residues, does not move the mean.

**`vs_zeroshot` is now DONE** (Step 2.4) — not with ProSST / VenusREM, but with masked
marginals from the two backbones already cached, which cost nothing: the scoring rule is
additive over positions, so **1,201 forward passes cover all 943,211 test variants**
because a substitution's score is read from the wild type's logits at one site.

**`vs_literature` is still not done, and it has been promoted from an unchecked box to a
precondition.** Every published figure is a mean over *its own* assay list; +0.409 is a
mean over *our* eleven. Those are not the same quantity, and the registered 0.55 came from
published means — so an unknown part of the 0.141 shortfall is assay difficulty rather than
method quality.

**↑ CLOSED 2026-11-28, and this paragraph no longer states a live precondition
(annotated 2026-12-01).** It read *"until that is closed, neither a pass nor a fail of H1
is attributable"*, and that sentence stood after the thing it asked for had been done.
Both halves are now measured, under Step 2.4/2.5 rather than under this step's
`vs_literature` id:

- **The instrument was validated.** Kermut-sequence, reimplemented here, scores **+0.631
  at n = 128 against its published +0.614** on the literature's own five datasets and
  protocol, and matches or leads at every training size. So a shortfall on our eleven is
  not a broken reproduction.
- **The offset was quantified and then not needed.** Six published methods score
  **0.12 … 0.27 lower** on these eleven assays than on the other 206, and the three assays
  the literature also benchmarks score +0.522 against +0.463 for the eight it never uses —
  worth about 0.06. The completed model clears 0.55 **unadjusted**, so the offset
  contributed nothing to the verdict and is recorded against our own interest.

What is still not run here is our own rerun of ProteinNPT (400 hours), MULTI-evolve,
Cerebra and ProSST / VenusREM. The offset measurement is precisely what makes their
*published* numbers readable without rerunning them, which is why the precondition is
closed rather than waived.

---

## Step 2.3 — Uncertainty calibration `S`

**Why.** The policy consumes uncertainty directly. An uncalibrated epistemic estimate is worse
than none, and the proposal commits to reporting calibration as a primary result rather than an
appendix afterthought.

**Work.** Ensemble or dropout over the reward head; calibration measurement.

**Experiments.**
- [ ] Error-vs-predicted-uncertainty curves on held-out assays.
- [ ] Risk–coverage analysis.
- [ ] **Shared-trunk versus independent-trunk ensembles** — quantify how much the cheap variant
      under-estimates epistemic uncertainty, since that is the quantity the policy uses.

**Go / no-go.** Record the calibration quality; it conditions the interpretation of H3.

**Outputs.** `results/calibration.md`.

**✅ DONE (2026-11-27), CPU only, $0.** See `results/calibration.md`.

**None of the three uncertainty estimates ranks error, and declining to act makes accuracy
worse.**

| source | ρ(predicted sd, rank error) | risk–coverage gain at 25% coverage |
|---|---:|---:|
| GP predictive variance (closed form) | **+0.015** | −0.019, positive on 3/11 |
| independent-trunk ensemble, 5 members | **−0.048** | −0.128, positive on 2/11 |
| shared-trunk ensemble, 5 heads | **+0.019** | −0.051, positive on 2/11 |

All three are zero within their spread, and the GP's per-assay range (−0.074 … +0.186) has
no usable case either. Keeping only the most confident quarter is *worse* than keeping
everything on 8 of 11 assays.

**The shared-trunk question the step singles out, answered:** the cheap ensemble is exactly
as accurate (+0.2986 against +0.3015) and reports **3.1% of the dispersion** — it
understates epistemic uncertainty by about **32×**, consistently across all 11 assays
(ratio 0.017 … 0.098). Members sharing a trunk cannot disagree about anything the trunk
has already decided. The prediction was right; it is also moot, since an estimate 32× too
small and one of the right magnitude are equally uninformative here.

**The metric had to be fixed first, and the first version produced a false finding.**
Measuring error as |residual| against a z-scored truth made the independent ensemble look
**anti**-calibrated at −0.204. These heads train with a *pairwise ranking loss*, which
fixes order and leaves scale free — member spreads were ~2.5 for the independent ensemble
against ~0.06 for the shared one — so that number measured output scale, not error.
Rank error, `|rank(pred) − rank(truth)|/n`, moves it to −0.048: no signal rather than a
reversed one. Sixth instrument artifact in this project, and the first caught before it
reached a write-up.

**What it constrains.** H3's uncertainty-guided exploration assumes an epistemic estimate
that locates ignorance; on this reward model that estimate does not exist yet, so a Phase 6
policy must either not depend on it or report the dependence as resting on an uncalibrated
signal. Also: **do not spend five training runs on a deep ensemble** — it buys dispersion
of the right size and no more information than the one-run variant. The GP's variance is
free from the same Cholesky factor as its mean, and is the only one whose scale can be
checked at all (nominal 90% interval covers 82.6%, range 0.549 … 0.993).

---

## Step 2.4 — The missing component: a zero-shot prior, before any encoder work `M` ⚠️

**Why.** Step 2.2 concluded the frozen representation was the ceiling and named a fine-tune
as the next lever. The re-scope refuted both halves. `diagnostics/finetune_scoping.md` has
the full argument; the two numbers that decide it, both from the one paper that isolates
these levers against each other on multi-mutant ProteinGym data:

| lever, measured at n = 128 multi-mutants | gain |
|---|---:|
| adding a **zero-shot score** to the features (one-hot 0.473 → 0.684) | **+0.211** |
| **fine-tuning the whole encoder** vs a frozen pooled head, same ranking loss (0.648 → 0.651) | **+0.003** |

A zero-shot prior is worth roughly **seventy times** an encoder fine-tune at this project's
data scale, and it is free — no training, no rental, forward passes only. The fine-tune's
advantage exists but lives at n = 24–48 and has inverted by n = 512; the registered cap of
300 sits inside the crossover. Worse, the scoring rule a fine-tune optimises (wt-marginals)
sums independent per-position log-odds and so **cannot represent epistasis at all**, while
this project's test set is order ≥ 3 — the pure-epistasis regime.

**Work, in measured value per unit cost. Everything above the line reads the cache this
project already owns.**

- [x] **Zero-shot masked marginals as a standalone ranker** on H1's own test set, both
      cached backbones. One forward pass per *mutated position*, not per variant.
- [x] **Zero-shot as a feature** on the frozen ridge that already ties the whole reward
      head — the cheapest form of Kermut's prior mean.
- [ ] **MSA-based zero-shot** instead of single-sequence. `hmmer`/`mmseqs2` are already
      installed and verified (Step 0.4). The published multi-mutant zero-shot levels put
      MSA Transformer at **0.534** against ESM-2 wt-marginals at **0.493**.
- [ ] **ProteinMPNN site-conditioned distributions** as a structural feature. Kermut's
      *largest* ablation is its structure kernel (−0.065 mean ΔSpearman, against −0.045 for
      the sequence kernel and −0.026 for the zero-shot mean). All eleven wild types are
      already folded, twice, with bitwise-identical 3Di.
- [ ] **`vs_literature` on a matched assay list** — see Step 2.2; this is now a
      precondition for interpreting H1 at all, not a nice-to-have.
- [ ] ~~Fine-tune the encoder~~ — **deprioritised to last**, on payoff rather than price.

**The 3Di result does not transfer, and is not reopened.** `PREREGISTRATION.md` records
that SaProt's structure channel *hurt* here (|ddG| correlation +0.459 → +0.304) because
ESMFold reports a confident fold even at ddG ≤ −2, so the tokens assert "still folded" for
destabilised proteins. That stands. But it is a property of feeding a **structure token into
a sequence model**, which is a different mechanism from using **inverse-folding
log-probabilities as a feature**. The first failing does not rule out the second.

**Pre-registered threshold.** `zeroshot_feature_margin > 0.05` — the gain from adding the
zero-shot column to the frozen ridge. Deliberately the same margin size H1 demanded of the
additive null. If the zero-shot term buys less than that on *our* assays, then the published
+0.211 does not transfer and **the diagnosis changes again rather than the threshold.**

**A disclosure that limits what a future H1 re-run can claim.** The order ≥ 3 test set has
now been read three times — H1 itself, the positional readout, and this step. Each reading
costs independence. Step 2.4's model is specified from published results plus diagnostics
taken on that test set, so a subsequent H1 pass would be **weaker evidence than the original
pre-registration intended**, and saying otherwise later would be a reconstruction. The
mitigation is to lean on per-assay results and the matched-assay literature comparison
rather than on the mean, and it is recorded here rather than discovered afterwards.

**Experiments.** Per-assay Spearman on H1's exact split (seed 0, locked); zero-shot alone
and as a feature; both backbones; masked marginals and wt-marginals.

**Go / no-go.** If the margin clears 0.05, rebuild the reward model around a zero-shot prior
and re-run H1 under an amendment. If it does not, the binding constraint is neither the
encoder nor the prior, and Phase 2 needs a different hypothesis before more money is spent.

**Outputs.** `diagnostics/finetune_scoping.md`; `results/reward_benchmark.md`.

**✅ RUN, 2026-11-27, $0.** SaProt 650M, `benchmark` instance, H1's exact split (seed 0),
all 943,211 unseen order ≥ 3 variants, 1,201 forward passes on the laptop GPU.
`scripts/zeroshot_baseline.py`, 5 tests.

**The threshold passes, and the mean is not the honest summary.**

| | mean ρ | median |
|---|---:|---:|
| frozen ridge + mutation count | +0.390 | +0.425 |
| **+ zero-shot column** | **+0.444** | — |
| `zeroshot_feature_margin` (threshold **> 0.05**) | **+0.055 PASS** | **+0.002** |

It clears the bar by 0.005, and **two assays of eleven carry all of it**: `GCN4_YEAST`
−0.180 → **+0.163** and `PHOT_CHLRE` +0.484 → **+0.748**. Over the other nine the mean
delta is **−0.0006** — not small, zero. Six assays do not move in the third decimal and
`GFP_AEQVI` loses 0.057.

Both rescued assays are precisely the ones the supervised pipeline had already failed on:
GCN4 is the assay Step 2.1 called **unlearnable** (no in-sample signal in 88 training
variants, ranked backwards on every run), and PHOT had no within-depth signal and sat
inside its chance band. **So a zero-shot prior is a floor, not a lift** — which is what a
GP prior mean is *for*, and is a materially weaker claim than the +0.211 the literature
reports for the same idea on random splits.

**Zero-shot alone is mostly a mutation counter, and the standing rule caught it.**

| rule | total ρ | within-order ρ | depth-attributable |
|---|---:|---:|---:|
| `wt-marginals` | +0.321 | **+0.131** | +0.190 |
| `masked-marginals` | +0.204 | **+0.137** | +0.067 |

The two rules differ by 0.117 in total and **0.006 in skill**. `wt-marginals` only looks
better because more of its score is depth: the rule sums one mostly-negative log-odds term
per substitution, so deeper variants score lower by construction, and Step 2.1 measured
that counting mutations alone reaches 0.31 here. A zero-shot total of +0.321 is on its own
consistent with **no sequence-specific skill at all**. `masked-marginals` is the
pre-specified rule (ProteinGym's standard); the prior-mean test uses SaProt because
`PREREGISTRATION.md` fixes it as the default, **not** because it scored better — selecting
the backbone on the order ≥ 3 set would select the registered margin on its own test set.

**The conclusion moves a second time, and this is what Phase 2 now turns on.** +0.444
against 0.55 and a published 0.56–0.65. The missing component was real and is not enough.
**0.55 is not reachable by adding terms to this model**, because Kermut is not "our ridge
plus a zero-shot column" — it is a Gaussian process whose kernel composes mean-pooled
sequence similarity with site-level structure, with the zero-shot score as its prior mean
function. A different estimator, not ours with another feature.

**Which exposes the real hole in Step 2.2's diagnosis.** It found a ridge and a 266k MLP
scoring the same and concluded the *features* were saturated. That is not what a tie
between those two shows: a ridge and a small MLP on one pooled vector are near-equivalent
function classes, so their agreement is close to tautological and was never evidence about
the features. The next experiment is therefore the **predictor class** — a GP with a
composite kernel on the cache that already exists, scored on our eleven assays *and* on the
assay list the published method reports, so the comparability prerequisite closes in the
same run. No rental: Kermut does three CV schemes on four datasets in ~10 minutes.

---

## Phase 2 gate — consolidate and decide `S` ⚠️ **GATE**

**✅ H1 PASSES (2026-11-28). Phase 3 is unblocked.** All four conditions clear on the
completed reward model, with **no threshold edited at any point**. The verdict moved
because two experiments *already registered under Step 2.4* were run for the first time:
`msa_zeroshot`, which had never been run, and `mpnn_site_features` as a **kernel** rather
than the scalar mean term that was tested and measured nothing.

| condition | threshold | head (2.2) | GP (2.4) | **completed (2.5)** |
|---|---|---:|---:|---:|
| `spearman_mean` | ≥ 0.55 | +0.409 ❌ | +0.479 ❌ | **+0.574 ✅** |
| `margin_over_additive_null` | > 0.05 | +0.085 ✅ | +0.155 ✅ | **+0.250 ✅** |
| `frac_assays_beating_null` | ≥ 0.70 | 0.636 ❌ | 0.818 ✅ | **0.909 ✅** |
| `spearman_mean_vs_frozen_regression` | > 0 | +0.108 ✅ | +0.178 ✅ | **+0.273 ✅** |

Within-order skill — ρ at fixed mutation depth, where depth carries no information — went
**+0.161 → +0.417 → +0.500** across the same three models, so the headline is not being
carried by a mutation counter.

**What actually did it.** The prior. Every `f0` the project had used reads one sequence in
isolation; swapping in a published alignment-based one is worth **+0.096**, against
**+0.049** for the structure kernel and **−0.002** for the structure *mean* term that
Step 2.4 tested instead. Evolutionary information was a category of evidence no term in
this model carried, and it was a registered experiment nobody had run.

**Recorded against our own interest:** `structure_kernel_margin` **fails** at +0.0494
against its registered > 0.05 (it passes on within-order skill, +0.0658, but the
registered metric is the total). Step 2.4's `spearman_mean_gp`, defined on
Kermut-*sequence*, remains a FAIL at +0.525. The assay-list difficulty offset (six
published methods score 0.12 … 0.27 lower on these eleven than on the other 206)
contributed **nothing** — H1 clears 0.55 unadjusted. `f0` is now read from a third-party
archive rather than computed here. Full account in `diagnostics/finetune_scoping.md` §9
and `PREREGISTRATION.md`.

---

### The 2026-11-27 reading, superseded and kept

**❌ H1 FAILED. Phase 3 stays blocked, and the pre-registration's instruction stands: fix
the reward model before a planner is built on it.**

The reward model was rebuilt once during Phase 2 and the gate was re-read against the
replacement, because the gate asks about *the reward model* and that is no longer the 266k
head. Thresholds come from `plan.yaml`; baselines are reused from the Step 2.2 run rather
than recomputed, so only the model column moves.

| condition | threshold | head (2.2) | GP, zero-shot mean | GP, composite |
|---|---|---:|---:|---:|
| `spearman_mean` | ≥ 0.55 | +0.409 ❌ | +0.428 ❌ | **+0.479 ❌** |
| `margin_over_additive_null` | > 0.05 | +0.085 ✅ | +0.104 ✅ | +0.155 ✅ |
| `frac_assays_beating_null` | ≥ 0.70 | 0.636 ❌ | 0.545 ❌ | **0.818 ✅** |
| `spearman_mean_vs_frozen_regression` | > 0 | +0.108 ✅ | +0.127 ✅ | +0.178 ✅ |

**Three of four now pass. The one that fails is the headline, by 0.071.**

### What the phase established

**The reward model improved 2.6× on the metric that measures skill.** Within-order ρ — ρ at
fixed mutation depth, where depth carries no information — went from the head's **+0.161**
to the composite GP's **+0.417**. Total ρ moved only +0.070 over the same span, because
**61% of the head's +0.409 was its depth penalty** against 13% for the GP. The head's
headline number was mostly a mutation counter; nobody had compared it to a plain ridge on
the depth-free diagnostic, and the ridge was already reading the sequence nearly twice as
well (+0.300).

**Four levers measured, one of them worth most of the gain.** In within-order skill:
composite kernel **+0.046**, zero-shot prior **+0.04 … +0.05**, predictor class over a
ridge **+0.02 … +0.03**, ProteinMPNN structure as a mean term **−0.002 … −0.006**, encoder
fine-tune **+0.003** (published, never run here). The fine-tune that Step 2.2 named as the
next lever is the second-worst thing on the list.

**The failure is clean, because none of the three available excuses survives.**
- *Broken implementation?* No. On the literature's own 5 datasets and protocol our
  Kermut-sequence reproduction scores **+0.631 at n = 128 against its published +0.614**,
  and matches or leads at every training size.
- *Unfair assay list?* Partly, and it is quantified. The 3 assays the literature also
  benchmarks score **+0.522**; the 8 it never uses score **+0.463**. Worth about 0.06.
- *Mis-set threshold?* No. Excluding `GCN4_YEAST` — the registered secondary, justified on
  sample size alone — the remaining ten reach **+0.510**, still **0.040 short**.

**The uncertainty estimate does not work, and that is a Phase 6 constraint.** Step 2.3
found that no source — GP predictive variance, a 5-member independent ensemble, or a
shared-trunk ensemble — ranks error better than chance, and that keeping only the most
confident quarter is *worse* than keeping everything on 8 of 11 assays. H3's
uncertainty-guided exploration cannot assume an epistemic estimate that locates ignorance.

### The decision

**Do not start Phase 3 on this reward model.** The pre-registration's rule is that a
planner cannot rescue a bad oracle, and +0.479 against a registered 0.55 is the same
verdict Step 2.2 reached, reached again after the obvious repairs were made and measured.

What has changed is that the remaining distance is now small and the direction is known.
Three options, in the order they should be weighed, and the choice belongs to the project
owner rather than to this document:

1. **Close the last 0.04–0.07 on the reward model.** The untried items are a real
   **structure kernel** rather than the mean term tested here (Kermut's largest ablation,
   −0.065, and the form matters), and an **MSA-based zero-shot** in place of the
   single-sequence one (published multi-mutant gap: 0.534 against 0.493). Neither needs a
   fine-tune. Both are bounded work with a bounded payoff, and together they are plausibly
   worth the 0.04.
2. **Amend the threshold, with the reason stated first and before any re-run.** 0.55 was
   taken from published means on other assay lists, and this phase has now measured what
   that assumption was worth: about 0.06 on our eleven. An amendment is defensible; doing
   it after seeing +0.510 is not, unless it is recorded as exactly that.
3. **Re-scope the thesis.** Phase 2 was meant to supply an oracle good enough for a planner
   to exploit. It supplies one that ranks unseen triple-plus mutants at ρ ≈ 0.48–0.51,
   beats a per-substitution null on 9 of 11 assays, and cannot say where it is wrong. That
   is a publishable reward-model result on its own terms and a weak foundation for H3/H4.

**One condition on all three:** the order ≥ 3 test set has now been read eight times, and
`PREREGISTRATION.md` records what that costs. Any re-run that claims a pass needs a
genuinely held-out assay set, not another reading of this one.

**Outputs.** `results/reward_benchmark.md`, `results/calibration.md`,
`diagnostics/finetune_scoping.md`, `data/processed/h1_verdict_gp.json`,
`data/processed/matched_literature.json`.

---

# Phase 3 — World model B (deterministic)

Simpler of the two architectures. Establishes the pipeline, the collapse diagnostics, and the
multi-step evaluation machinery that Phase 4 will reuse.

---

## Step 3.1 — Implement `M`

**Work.**
- [ ] Per-residue latent `Z_t ∈ R^(L×d)`; trainable adapter over frozen backbone.
- [ ] SIGReg over the batch × residue sample (not over a pooled vector).
- [ ] **Inverse-dynamics head** — factorised cross-entropy over position and amino acid
      (simpler and stronger than batch-contrastive here, because the action space factorises as
      `L × 20`). Keep the action-contrastive variant behind a flag for the ablation.
- [ ] **No EMA target**; stop-gradient on the target instead.
- [ ] Warm-up schedule: reward + inverse-dynamics losses only, then ramp the dynamics loss —
      mitigates the moving-target interaction named in the proposal's limitations.
- [ ] Deterministic predictor; ensemble of `M = 3–5` over the shared frozen encoder.

**Why no EMA.** Follows the LeWorldModel design the architecture is based on, where SIGReg
replaces teacher–student machinery. The risk is real and monitored in 3.2.

---

## Step 3.2 — Collapse monitoring `S` ⚠️

**Why.** ProteinJEPA found that latent prediction **without** a masked-language-modelling anchor
collapses in nearly every experiment on protein data, with gains that failed to replicate across
seeds. Removing the EMA target is the right call per the cited design, but it must be watched,
and the remedy ladder decided in advance rather than improvised.

**Work.** Instrument, don't just hope.

**Experiments, logged every run.**
- [ ] Latent rank / eigenspectrum.
- [ ] SIGReg statistic over training.
- [ ] **Inverse-dynamics recovery accuracy** — the most direct signal that action-dependent
      dynamics are being learned, and more informative than the prediction loss.

**Remedy ladder, in order, if collapse appears.**
1. Add an explicit masked-token loss at the mutated site.
2. Reinstate an EMA target encoder.
3. Switch to the action-contrastive (AC-MTM) anti-collapse mechanism.

**Outputs.** Collapse dashboard; whichever remedy was needed, logged with evidence.

### ⚠️ Gate amended 2026-11-28 — and the ladder above was NOT the fix

The registered gate `latent_effective_rank_ratio >= 0.5` (a fraction of `d_model`) reads
**+0.022** and is recorded as a FAIL. It was not met by applying a remedy, because it is
**arithmetically unreachable rather than merely unmet**, and every rung of the ladder
treats a *training* pathology:

| state | effective rank, of 1280 | needed for the gate |
|---|---|---|
| frozen encoder, pooled | 6 … 37 | **640** |
| frozen encoder, per-residue rows | 26 … 70 | **640** |

Every variant of one protein is a near-identical sequence, so the frozen encoder places a
whole assay in a few dozen directions. A latent cannot span more directions than its input
contains. The obvious objection — that *pooling* caused this and the per-residue state Step
3.1 registers would not share it — was tested and is only a ~3× effect, leaving the floor
~9× away (`scripts/state_rank_ceiling.py`). No remedy adds information the input lacks.

**The gate is now `rank_preserved_vs_input`: mean ≥ 0.7 and min ≥ 0.5**, read on the
per-residue state and only after the transition coverage gap is closed. It was registered
in `PREREGISTRATION.md` **before** the run it is read against, and its threshold is set
*above* the 0.55 already measured — the obvious `>= 0.5` would have passed by 0.05 on a
mean that one assay carried, with another at 0.22. 0.7/0.5 is calibrated on `PHOT_CHLRE`
preserving **1.10**, which shows full preservation is achievable here.

### ❌ The ladder was run in full and the gate still FAILS (2026-11-28)

All three rungs, on `D7PM05_CLYGR` with 20,513 transitions at 100% retention — so
starvation is not available as an explanation:

| arm | rung | preserved | one-step ÷ identity |
|---|---|---:|---:|
| registered architecture | — | 0.117 | 0.017 |
| masked-token loss | **1** | 0.050 | 0.013 |
| EMA target | **2** | 0.132 | 0.028 |
| action-contrastive | **3** | 0.022 | 0.992 |
| latent LayerNorm | *deviation* | 0.237 | 0.053 |
| contrastive + LayerNorm | 3 + deviation | **0.250** | 0.822 |

Required: **0.7**. Best registered rung: **0.132**. Best of anything: **0.250**.

**Why rungs 1 and 3 behave as they do, which the plan could not have known.** Step 1.4
measured that the frozen encoder's per-residue rows recover residue identity and position
at 0.999 top-1. Every *reconstruction* target a remedy could ask for is therefore already
linearly present, solved within one epoch, and silent thereafter — the masked-token loss
reaches 0.0000 by epoch 1. Rung 3 is discriminative rather than reconstructive, so it does
keep producing gradient; on its own it never beats chance (loss 3.47 against log(32) =
3.466), and with a LayerNorm it is solved but costs most of the one-step accuracy.

**The largest single improvement is not on the ladder**: a LayerNorm on the latent, which
removes a degenerate direction where the cross-entropy heads are lowered simply by growing
the latent's norm — something SIGReg cannot penalise because it is scale-invariant. That
is a deviation from the registered architecture and is recorded as one.

**The ladder was the right tool to reach for.** It is the right tool if preservation fails *with* adequate
transitions. On the pooled run preservation tracked transition count (0.22 / 0.34 / 1.10 at
3,769 / 20,142 / 60,000), so starvation and collapse look alike in this metric and only one
of them is a training pathology. Closing the coverage gap is therefore a precondition for
reading the gate, not an optimisation: encoding exactly the variants the transition index
names lifts `D7PM05` from 55 usable transitions to 20,513 and `Q6WV12` from 92 to 34,111.

### ❌ Confirmed across all seven planning assays (2026-11-29)

RunPod A40, uncapped encode per assay, 20 epochs, both configurations on the same cache.
`GCN4_YEAST` skipped at 144 transitions; six assays evaluated.

| | mean preserved | min | one-step ÷ identity |
|---|---:|---:|---:|
| chosen (`--latent-norm`) | **0.354** | 0.279 | 0.089 |
| registered baseline | 0.077 | 0.015 | 0.219 |
| **required** | **0.70** | **0.50** | — |

**Step 3.2 FAILS.** No assay clears even the minimum threshold. Per-assay preserved runs
0.279 (D7PM05) to 0.444 (CAPSD) — so the ladder, run entirely on D7PM05, was reading the
*worst* assay and understated the configuration by about a third. The verdict is unchanged.

Two findings that only the multi-assay run could produce:

- **The registered baseline collapses outright on four of six assays.** CAPSD's baseline
  latent has effective rank **1.0** (input rank 66.4) and its state diverges to ~1e12;
  GFP, Q6WV12 and Q8WTC7 train a **constant** reward head, abandoning the reward term
  entirely. The LayerNorm deviation is therefore not a tuning choice but the difference
  between a model that trains and one that does not.
- **The baseline's lower one-step error on those assays is an artefact of the collapse** —
  a near-constant latent is trivially easy to step forward. D7PM05 is the one assay where
  the baseline is genuinely better one-step (0.009 against 0.083) with a working reward
  head, and that cost is the real price of the LayerNorm.


### 🔎 Where the rank dies — and the gate gets harder (2026-11-29)

`scripts/where_rank_dies.py` pushes real per-residue rows through the trained adapters
stage by stage. No retraining: it reads the checkpoints a finished run leaves behind.

| | D7PM05 | GFP | Q6WV12 | CAPSD |
|---|---:|---:|---:|---:|
| **untrained adapter** | **0.711** | **0.732** | **0.746** | **0.790** |
| trained, `--latent-norm` | 0.228 | 0.243 | 0.288 | 0.414 |
| trained, registered baseline | 0.120 | 0.101 | 0.076 | 0.024 |

**The architecture clears the 0.70 gate at initialisation and training destroys it.** The
damage is inside the two `Linear` layers (D7PM05 68.5 → 29.0 at the first); the GELU
between them *raises* rank. So this is optimisation-driven collapse, with no capacity
excuse — which is exactly the failure mode Step 3.2 was registered to catch.

Two corrections follow, both against my own earlier record:

- **The claim that 0.70 was mis-calibrated is withdrawn.** A random projection of this
  data reaches 0.71–0.79, so the bar is close to "lose no more than a random projection
  would". It is reachable. The FAIL stands unqualified.
- **The gate was one-sided**, and has been strengthened: an untrained adapter scoring
  0.75 would have passed it. Step 3.2 now also requires `one_step_vs_identity` mean
  ≤ 0.25 and max ≤ 0.50, calibrated on measurements already in hand (0.089 / 0.176) so
  the change can only make it harder. Registered before the fix arms were run.


### ❌ FINAL: the fix attempt fails, the metric replacement fails, Step 3.2 stays FAILED (2026-11-29)

**Five architecture arms** (`scripts/phase3_fix_arms.sh`, D7PM05 + GFP, 20 epochs, one
A40, 2 h 51 m), registered with a selection rule and per-arm predictions beforehand:

| arm | rank mean | rank min | 1step mean | 1step max | reward loss |
|---|---:|---:|---:|---:|---:|
| `lnorm` (control) | 0.248 | 0.236 | 0.070 | 0.093 | **0.695** |
| `recon` | 0.294 | 0.280 | 0.080 | 0.084 | 0.821 |
| `orth` | 0.539 | 0.511 | 0.227 | 0.243 | 0.920 |
| `orth_recon` | 0.611 | 0.580 | 0.252 | 0.285 | 0.929 |
| `frozen` (control) | **0.748** | 0.745 | 0.435 | 0.460 | 0.849 |

**No arm passes.** Two of three predictions were wrong (`recon` predicted to pass,
reached 0.294; `orth` predicted to fail below 0.5, came second at 0.539). Sorted by rank,
the one-step error rises **monotonically with no exceptions** and the reward loss is best
at the *lowest* rank. The gate's required point — rank ≥ 0.70 with one-step ≤ 0.25 — lies
above that frontier.

**A metric replacement was attempted and killed by its own control.**
`scripts/collapse_probe.py` measures held-out linear decodability of the 1280-d input row
from the trained latent, on the reasoning that effective rank reads spectral flatness
rather than information. It was registered with the condition that it is admissible only
if it FAILS the runs already known to have collapsed. **It passed four of six** —
including `Q8WTC7`, whose latent has effective rank **1.47** and still decodes its input
at R² 0.892 with every leading PC recovered. Least squares is scale-blind; effective rank
is not. The probe is **discarded** and the registered metric is, on this evidence, the
better instrument.

**Step 3.2 is a FAIL and is not reclassified.** Phase 4 proceeds carrying it explicitly:
Steps 3.3/3.4 measure the downstream capability directly and pass, the claim "the latent
does not collapse" is **not** available to the project, and H4's negative-control
condition is the designated tripwire. Full reasoning, including the objection that this
is how gates are made meaningless, is in `PREREGISTRATION.md`.

### 🔁 Replicated at three seeds, and the state is not the cause (2026-12-01)

Step 7.2 re-read this gate on the **registered** configuration over the same six planning
assays at seeds 0/1/2, and in parallel on the **pooled** state, giving a paired
2 × 6 × 3 design (`results/pooled_vs_residue_gate.md`).

| clause | bar | registered (3 seeds) | pooled (3 seeds) |
|---|---|---:|---:|
| `rank_preserved_vs_input` mean | ≥ 0.70 | 0.0684 ± 0.0158 **FAIL 0/3** | 0.4788 ± 0.0075 **FAIL 0/3** |
| `rank_preserved_vs_input` min | ≥ 0.50 | 0.0152 ± 0.0001 **FAIL 0/3** | 0.2593 ± 0.0005 **FAIL 0/3** |
| `one_step_vs_identity` mean | ≤ 0.25 | 0.2173 ± 0.0305 PASS 3/3 | 0.0787 ± 0.0050 PASS 3/3 |
| `one_step_vs_identity` max | ≤ 0.50 | 1.0000 ± 0.0000 **FAIL 0/3** | 0.1137 ± 0.0203 PASS 3/3 |

The registered arm reproduces the single-seed reading almost exactly (0.077 / 0.015 /
0.219 in the 2026-11-29 multi-assay row above), so **the verdict is confirmed, not
revised** — now on three seeds.

**Changing the state does not rescue the gate.** Both states fail both rank clauses by
tens of seed-sd. There is no configuration here to promote.

**The pooling effect is real but the metric overstates it threefold.** Step 7.1 read
+0.4317 on one assay and I called it the largest effect in Phase 7; I then corrected that
to a pure denominator artifact on the strength of PHOT alone. Both readings were
single-assay. Decomposed over all six:

| term | pooled | per-residue | effect on the ratio |
|---|---:|---:|---|
| latent eff. rank (numerator) | 7.82 | 4.80 | 1.63× — genuinely higher pooled |
| input eff. rank (denominator) | 21.64 | 64.31 | 2.97× — pooling collapses the reference |
| `rank_preserved` (the ratio) | 0.4788 | 0.0684 | 7.00× |

On absolute latent rank, pooling wins **5 of 6** assays; the single exception is PHOT, the
assay the correction was based on. The denominator confound is visible directly: pooled
`rank_preserved` on PHOT is **1.2166**, crediting the latent with more effective rank than
its own input has (6.43). A quantity that can exceed 1 by shrinking its reference is not
measuring preservation — see `results/gate_metric.md` for the three confounds measured.

**A fourth clause fails that the one-seed table did not surface.**
`one_step_vs_identity` **max** is 1.0000 on the registered state. It is CAPSD alone, which
diverges: latent σ grows 3.35 → 6.7e5 between epochs 3 and 20, effective rank falls to
exactly 1.00, one-step MSE reaches 1.8e13, and the ratio pins at 1.0 because both it and
the identity baseline are dominated by the same exploded norm. The 2026-11-29 row above
already recorded this collapse at one seed; three seeds add that it is **deterministic**
(rank sd 0.00) — the architecture at this scale, not luck. It also flatters the clause
that passes: `one_step` mean is 0.2173 under a 0.25 bar, but 77% of that value is CAPSD's
single 1.0000 and the other five assays average 0.0607.

**Caveat.** The two arms differ in batch size (512 pooled, 24–128 per-residue) because a
per-residue row is ~L× larger and the same batch does not fit. Everything else is
identical. The difference is forced by memory, not chosen, but a rank comparison across it
carries it.

### 🔬 The two declared diagnostics, finally run — what fails while rank falls (2026-12-01)

`plan.yaml` declares three experiments under this step. Only `latent_rank` had ever been
run; `sigreg_stat` and `inverse_recovery_during_training` — both *"over training"* — had
no runs against them. Neither needed new training: the seed replication above records a
per-epoch history for every (assay, seed), so both come out of `results/residue_gate/`
(`scripts/phase3_training_diagnostics.py`). Neither carries a threshold, so neither can
move a verdict. What they answer is the mechanism question one seed could not ask.

| assay | SIGReg stat | latent eff. rank | inverse pos@1 | inverse aa@1 |
|---|---|---|---:|---:|
| CAPSD | 0.104 → **0.478** | 7.78 → **1.00** | 0.691 | 0.078 |
| D7PM05 | 0.141 → 0.299 | 6.81 → 4.22 | 1.000 | 0.966 |
| GFP | 0.125 → 0.261 | 7.02 → 4.12 | 1.000 | 0.977 |
| PHOT | 0.082 → **0.081** | 9.89 → **13.96** | 1.000 | 0.988 |
| Q6WV12 | 0.108 → 0.313 | 8.41 → 3.97 | 1.000 | 0.975 |
| Q8WTC7 | 0.124 → 0.425 | 7.95 → 1.50 | 0.999 | 0.538 |

**The anti-collapse term's own statistic gets worse as the latent collapses.** SIGReg's
statistic *rises* on 5 of 6 assays, and the one assay where it stays flat (PHOT, 0.082 →
0.081) is the one assay where effective rank *grows*. Spearman between Δstatistic and
Δrank across the six is **−0.943**. Step 3.1 describes SIGReg as "the anti-collapse
mechanism, and with no EMA it is the ONLY one"; what these runs show is that it is being
**traded away** — the optimiser pays its penalty to buy the dynamics, inverse and reward
terms. That is a different failure from "the regulariser does not work", and it is the one
consistent with Step 7.1's finding that switching SIGReg off changes rank preservation by
+0.0068 (+0.2 seed sd, inside noise): a term that is already being ignored costs nothing
to remove. Six points is six points, so this is a direction, not a law.

**And the trade-off is a property of the state, not of the objective.** The same
diagnostic on the pooled runs — free, the histories were already on disk — comes out the
other way round:

| state | SIGReg statistic rises on | mean Δ statistic | spearman(Δstat, Δrank) |
|---|---:|---:|---:|
| per-residue (registered) | **5 of 6** assays | **+0.1952** | −0.943 |
| pooled | 1 of 6 assays | **−0.0234** | −0.600 |

Where the optimiser *can* satisfy the regulariser and the dynamics/inverse/reward heads
together it does; in the per-residue state it cannot, and SIGReg is what loses. This is a
second, independent reason the pooled arm preserves more rank — one that has nothing to do
with the denominator confound above — and it is the mechanism behind the ordering, not
just a restatement of it.

> **The experiment this motivates.** If SIGReg is being outvoted rather than failing,
> raising its weight should move rank; Step 7.1 only tested on/off at the registered
> weight of 1.0. That test is only meaningful **in the per-residue state**, because the
> pooled arm has no trade-off to fix — and the per-residue caches are 7–52 GB per assay
> and need a real GPU, so it is not runnable on the 4 GB local box. Note the likely
> outcome is a frontier, not a pass: the Phase 3 ladder already shows rank and one-step
> error rising together (`orth` 0.539/0.227, `frozen` 0.748/0.435), and the gate's
> required point sits above that frontier.

### 🔬 The weight sweep, registered before it was read (2026-12-01)

`scripts/phase3_sigreg_sweep.sh`, 90 cells: λ ∈ {1, 3, 10, 30} plus one `--ema-decay
0.996` arm, six planning assays, three seeds, 20 epochs, 60,000 cap. Results in
`results/sigreg_sweep.md` via `scripts/write_sigreg_sweep_report.py`.

**What it can settle, and what it cannot.** Two mechanisms fit the diagnostics above
equally well, and they make different predictions here:

| | rank vs λ | SIGReg's own statistic vs λ | what it would mean |
|---|---|---|---|
| **outvoted** | rises | falls | the term works and was being traded away; Step 3.1's description is right and the weight was wrong |
| **inert** | flat | flat | the term does not control rank at any weight, and "the anti-collapse mechanism, and with no EMA it is the ONLY one" is intent, not measurement |

Step 7.1's on/off result (+0.0068, +0.2 seed sd) is compatible with **both**, which is why
on/off could not decide it and a weight sweep can.

**Three design choices, each forced by something already measured.**

1. **The base arm is `--latent-norm`, not the registered baseline.** Two of the four
   clauses are out of SIGReg's reach on the registered arm: CAPSD alone *is* the
   `rank min` failure (0.0152) and *is* the `one_step max` failure (1.0000), and its
   failure mode is a norm explosion (latent sd 3.35 → 6.7e5), which SIGReg cannot
   penalise because it is **scale-invariant**. The LayerNorm is what removes that
   direction. It also leaves a budget to spend: one-step headroom under the 0.25 ceiling
   is **0.161** on the latent-norm arm against **0.031** on the registered one.
2. **λ = 1 is re-run here rather than cited.** The 0.354 / 0.279 / 0.089 figures are one
   seed. The registered arm's own spread is ±0.0249 on a mean of 0.0523 — 48% relative —
   so a curve whose baseline is one seed and whose other points are three is not a curve.
   λ = 1 is the control: if it does not land near the 2026-11-29 numbers, something other
   than λ moved and the curve is not about SIGReg.
3. **Batch size is pinned per assay to `scripts/phase7_residue_gate.sh`** (24 CAPSD,
   128 PHOT, 64 otherwise). This plan already carries a batch-size caveat on the
   pooled-vs-residue comparison; spending a larger card's VRAM on a larger batch here
   would add a second confound to the exact arm the sweep is measured against. The extra
   hardware bought concurrency instead.

**The prediction, recorded before the run.** It will not clear the gate.
`scripts/where_rank_dies.py` already measured the limiting case: an **untrained** adapter
scores 0.711–0.790, above the 0.70 bar, and training destroys it inside the two `Linear`
layers. λ → ∞ pins the adapter near initialisation, so the far end of the sweep preserves
rank by learning nothing, and the nearest measured point to the gate's corner — the
`frozen` rung at 0.748 rank / 0.435 one-step — is already over the one-step ceiling. The
expected shape is a frontier; the open question is only whether it passes through
(rank ≥ 0.70, one-step ≤ 0.25).

**Why it is worth running anyway.** The claim that SIGReg is traded away currently rests
on a correlation over six points. Whichever branch the sweep picks, the negative result
stops being correlational: either the term is outvoted and the failure has a mechanism, or
it is inert at any weight, which is a considerably stronger statement about the
architecture than "removing it changes nothing".

**The inverse head keeps solving its task throughout the collapse.** Position top-1 ends
at 1.000 on four assays and 0.999 on a fifth, while effective rank on those same assays
falls by 40–80%. You can recover *which position changed* from a rank-4 latent. Read with
Step 7.1's inverse ablation — removing the head clears the rank gate at 1.447 while
recovering the action at 0.044 — the pair says the inverse objective and the rank gate are
close to **independent**: neither implies the other, in either direction. Only CAPSD,
which diverges outright, loses the task (aa@1 0.078, barely above the 1/20 chance line).

**Outputs.** `results/phase3_diagnostics.json`.



### ⚖️ Verdict 2026-12-01 — Step 3.2 **RE-SCOPED**: the weight was wrong *and* the metric is

The sweep ran: **90 cells**, 6 assays x 5 arms x 3 seeds, all on `--latent-norm`, 20 epochs,
60,000 cap, batch pinned per assay. Pulled and **md5-verified against the pod before it was
stopped**. Full report: `results/sigreg_sweep.md`.

**The control was read before the curve, as registered.** λ = 1 at three seeds lands at
**0.3375 / 0.2419 / 0.0929** against the 2026-11-29 single-seed **0.354 / 0.279 / 0.089**.
Nothing but λ moved.

| λ | `rank` mean | `rank` min | `one_step` mean | `one_step` max | latent eff. rank | SIGReg stat |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0.3375 | 0.2419 | 0.0929 | 0.2423 | 22.28 | 0.0569 |
| 3 | 0.4383 | 0.3504 | 0.1228 | 0.2505 | 28.38 | 0.0400 |
| 10 | 0.6852 | 0.5860 | 0.1624 | 0.2736 | 43.54 | 0.0239 |
| **30** | **1.2121** | **0.7931** | **0.1801** | **0.2551** | **78.15** | 0.0135 |
| 1 + EMA | 0.4653 | 0.3283 | 0.1242 | 0.1937 | 29.96 | 0.0346 |

**SIGReg was outvoted, not inert.** Spearman(λ, rank) **+1.000**; rank moves **0.8746**,
which is **244 seed sd**; SIGReg's own statistic falls in step (spearman **−1.000**). The
registered weight of 1.0 was about **30× too small**, so Phase 3's collapse is a
**hyperparameter failure, not an architectural one**.

**The prediction registered in `scripts/phase3_sigreg_sweep.sh` was wrong, and is recorded
as wrong.** It said the frontier would not pass through the corner where both clauses hold.
At λ = 30 all four registered clauses pass at **3/3 seeds**. It was also wrong about *why*:
the limiting case said λ → ∞ preserves rank by learning nothing, and the untrained adapter
scores 0.711–0.790 — but λ = 30 scores **1.2121**, above that band, with inverse-dynamics
amino-acid top-1 flat at ~0.998 across every arm. The high-λ latent is not pinned at
initialisation.

**And the pass does not certify what the gate was written to certify.**
`rank_preserved_vs_input` is latent effective rank over input effective rank, so 1.0 means
"carries exactly what it was given". At λ = 30 the mean is **1.2121** and two assays exceed
1.0 — **CAPSD 2.5668**, Q6WV12 1.1006. A latent cannot preserve 2.57× what it was given.

> **A correction, because the first draft of this verdict overstated it.** That draft said
> the clause was "satisfied by overshoot, not preservation" and that the pass "rested on"
> the overshoot. **The arithmetic does not support that, and it is now computed rather than
> inferred:** clip every per-assay ratio at 1.0 and λ = 30 reads **0.9342** against the
> `>= 0.70` bar — still a pass — and the `min >= 0.50` clause passes **untouched** at
> 0.7931. Drop CAPSD entirely and the mean is 0.9411. **The frontier really does pass
> through the gate's corner, and no part of that depends on a ratio above 1.0.**

What the overshoot actually breaks is **readability, which is the whole purpose of a
collapse gate**. A statistic unbounded above cannot distinguish a latent that *preserves*
its input from one that *inflates* it 2.57×; both read as "pass". So the gate can certify
that the quantity moved, but not **absence of collapse** — which is the only thing it was
written to certify. And the aggregate conceals a single pathological assay: CAPSD, the same
assay whose λ = 1 failure mode was a norm explosion (latent sd 3.35 → 6.7e5), is the one
reading 2.5668. This plan already records the same pathology from the opposite direction,
where mean-pooling inflated the ratio by collapsing its *denominator* and PHOT read 1.2166.
**The metric fails whichever term moves**, and it has now produced an unreadable figure four
times.

So: **not `no-go`**, because the frontier does pass through — robustly, not marginally.
**Not `go`**, because the statistic that reports the pass cannot tell preservation from
inflation, and one assay demonstrates the difference. **`rescope`.**

**The arm worth reading is λ = 10, not λ = 30.** It is the strongest configuration whose
every per-assay figure is *interpretable* — the maximum is 0.7515, nothing above 1.0 — and it
misses the gate on **one clause by 0.0148** (mean rank 0.6852 against 0.70), passing the
other three. λ = 30 buys the last 0.015 of that clause by pushing two assays into the range
where the number stops meaning anything. A re-read of Steps 3.3/3.4 should therefore cover
**λ = 10 and λ = 30 against a λ = 1 control in the same pass**, not λ = 30 alone.

**It also resolves the conflict Step 3.4 left open.** 3.4 recorded `GO` and noted that *"this
does not override the Step 3.2 FAIL; the two measure different things and the conflict is the
owner's to resolve."* Both readings were right: at λ = 1 the latent is **low-rank and still
supports accurate one-step dynamics** — 3.3's predicted-versus-true reward correlation agrees
to within 0.015 on all six assays, and 3.4's error does not compound over nine steps. Rank
preservation and predictive accuracy are **not the same property**. Step 7.1's inverse
ablation said the same thing from a third direction, and the diagnostics above say it from a
fourth. The lesson is to measure both, not to trust whichever one passed.

**What it does not touch.** H2, H3 and H4 were measured on the **GP surrogate**, not on
World Model B's latent, so `surrogate_exact` and the Phase 8 claim are unaffected. See
`results/claim.md`.

**Outputs.** `results/sigreg_sweep.md`, `results/phase3_sigreg_sweep.json`,
`results/sigreg_sweep/` (90 cells + logs).

---

## Step 3.3 — One-step accuracy `S` ✅

**Experiments.**
- [x] Latent prediction error against encoder-computed ground truth.
- [x] Reward error when passing the *predicted* latent versus the *true* latent through the
      reward head — this is what actually matters for planning.

**Result (2026-11-29, six assays).** One-step latent error is **0.04–0.16** of the identity
baseline, so the dynamics head does real work everywhere. The decisive comparison is the
reward's correlation with *measured* fitness, computed through the predicted state against
through the true state:

| assay | via predicted | via true |
|---|---:|---:|
| CAPSD | 0.881 | 0.879 |
| D7PM05 | 0.568 | 0.569 |
| GFP | 0.703 | 0.707 |
| PHOT | 0.961 | 0.964 |
| Q6WV12 | 0.905 | 0.909 |
| Q8WTC7 | 0.728 | 0.743 |

**They are equal to within 0.015 on every assay.** Rolling the state forward through the
learned dynamics costs essentially nothing relative to using the encoder's own next state.
The honest limit: the *level* of these correlations is set by the reward head, not the
dynamics — where the head is weak (D7PM05, 0.57) both routes are equally weak. The claim
is "the dynamics add no error", not "the pipeline predicts fitness well".

---

## Step 3.4 — Multi-step rollout accuracy `M` ✅ *(design deviated — see below)*

**Why.** The first real test of whether multi-step planning is viable at all.

**Experiments.**
- [x] ~~Error growth over 2 steps on GB1 all-doubles~~ — **not runnable as registered.** GB1
      all-doubles and HIS3 hypercubes are both in `splits/heldout.yaml`, excluded from
      dynamics training, and World Model B is per-protein, so a model trained on the
      planning assays cannot be rolled out on GB1 at all. Chains come from the planning
      assays' own graphs instead. Those graphs are sparse and sampled where GB1's is
      dense — a real weakening, registered in `plan.yaml` with its cost.
- [x] ~~Error growth over 3–9 steps on HIS3 hypercubes~~ — same exclusion; k=1–9 measured on
      `PHOT_CHLRE` and `CAPSD_AAV2S`, the only two graphs dense enough. The other four
      fragment after two steps.
- [x] Reward-error growth alongside latent-error growth.

**Result.** **Error does not compound.** The ratio to the identity baseline is flat or
improving with horizon — CAPSD 0.218 → 0.230 over nine steps, PHOT 0.042 → **0.027**.
Absolute latent error rises (PHOT 116 → 713) but the identity baseline's rises faster.
Reward correlation decays gracefully: PHOT 0.997 → 0.977, CAPSD 0.991 → 0.835.

PHOT's chains are built almost entirely from transitions the model never trained on
(`frac_edges_seen_in_training` = **0.04** at every k) and still reach 0.977 after nine
composed steps — the strongest generalisation evidence in Phase 3, from a metric that
exists only because the registered design could not be run as written.

**Go / no-go: GO on this criterion.** Two-step error is far inside the useful range
(0.04–0.10 of identity on every assay). Note this does not override the Step 3.2 FAIL;
the two measure different things and the conflict is the owner's to resolve.

**Outputs.** `results/rollout_B.md`.

---

### 🔭 Re-read registered 2026-12-01 — do Steps 3.3/3.4 survive the λ that fixes Step 3.2?

**Written before the run. `scripts/phase3_lambda_rollout.sh` carries the same text.**

Step 3.2's `rescope` established that the collapse was a **hyperparameter failure**:
`spearman(λ, rank_preserved) = +1.000` and at λ = 30 all four registered clauses pass 3/3.
Steps 3.3 and 3.4 above were both measured at **λ = 1**, the weight now known to be ~30×
too small. So the open question is not whether rank comes back — it does — but whether a
latent with its rank restored is still **usable**.

**What is already answered, and is therefore not the reason for this run.** The sweep's
`one_step_vs_identity` is the *same quantity* as Step 3.3's `latent_vs_identity`;
cross-checked at λ = 1 they agree to 0.004–0.08 across the six assays, the gap being split,
n and seed. It already rises monotonically:

| λ | 1 | 3 | 10 | 30 | ceiling |
|---|---:|---:|---:|---:|---:|
| `one_step_vs_identity` | 0.0929 | 0.1228 | 0.1624 | 0.1801 | 0.25 |

**Raising λ buys rank and spends one-step accuracy**, and by λ = 30 it has spent 72% of the
headroom under its own registered ceiling. **Half of Step 3.3 needs no pod.**

**What is not answered anywhere**, and is the reason for the run — the half Step 3.3's own
rationale calls *"what actually matters for planning"*: `reward_vs_identity` and
`reward_corr_predicted_vs_true`, reward error **through the predicted latent**; and Step
3.4's k = 1…9 curve, specifically `reward_corr` at k = 9. `train_wm_b.py` measures neither.

**Design.** λ ∈ {1, 10, 30} × 6 planning assays, seed 0, arms concurrent per assay. λ = 1 is
re-run rather than taken from `results/pod_phase3/` for the reason the sweep re-ran it: a
curve whose control comes from another pod, checkpoint and code revision is not a curve.
**λ = 10 is in the grid because it is the strongest arm whose every per-assay figure is
interpretable** — maximum 0.7515, nothing above 1.0 — missing the gate on one clause by
0.0148. Reading the rollout only at λ = 30 would measure the arm whose rank figure cannot be
read.

**The prediction, recorded before the run.**

| | prediction | basis | confidence |
|---|---|---|---|
| **P1** | `latent_vs_identity` rises ~1.7× at λ = 10 and ~1.9× at λ = 30 | same quantity as the sweep's, already measured | near-certain — a harness check, not a finding |
| **P2** | `reward_corr_predicted_vs_true` falls below the entire λ = 1 band (0.9776–0.9976) on ≥ 4 of 6 assays at λ = 30, but stays above 0.90 | the floor because inverse-dynamics aa top-1 is flat at ~0.998 in every sweep arm, so the latent still steps | high |
| **P3** | Step 3.4's `latent_vs_identity` stays **flat in k** at every λ — it does not compound — just at a higher level | at λ = 1 it is flat or *falling* (PHOT 0.042 → 0.027 over k = 1…9; CAPSD 0.218 → 0.230). That flatness is the **identity baseline degrading** as the true state moves k residues away, not evidence the model composes | high |
| **P4** | `reward_corr` at k = 9 degrades more at higher λ; CAPSD at λ = 30 ends below its own λ = 1 value of 0.8348 | CAPSD is the pathological cell (rank 2.5668) and already the worst composer at λ = 1 | moderate |
| **P5** | **No λ gives both readable rank preservation and λ = 1's reward accuracy.** The frontier is real and has no free point on it | the trade is already visible on the one-step axis; this extends it to the reward axis | **moderate only — this is the one worth measuring** |

**If P5 is wrong, that is the better outcome and it changes a verdict.** If λ = 10 preserves
rank at 0.6852 with every assay readable *and* holds reward correlation inside the λ = 1
band, Phase 3 has a world model that is both rank-preserving and rollout-capable — a
**positive** result this project does not currently have — and Step 3.2's `rescope` should be
revisited rather than left standing.

**What this run cannot change.** The paper's claim. H2/H3/H4 were measured on the **GP
surrogate**, and `surrogate_exact` bounds search inside that GP; nothing here routes through
World Model B's latent. This is a Phase 3 result, registered as such.

**Cost, from measured wall clock rather than estimate.** CAPSD binds it: 13.9 min to encode
(52.3 GB) and ~104 min for one 20-epoch cell at batch 24. Arms run concurrently and the job
is not FLOP-bound, so 3 arms cost about what 1 does. Eval is nearly free — 13 s to 2.3 min
per assay, measured. **≈ 4.3 h of compute, ≈ 5 h of pod.**

### ✅ Verdict, 2026-12-01 — the frontier has a free point, and depth is not on it

**Run.** 18 cells (λ ∈ {1, 10, 30} × 6 planning assays), seed 0, `--latent-norm`, 20 epochs,
one A40, 5.1 h wall clock, $3.29. Results in `results/rollout_B.md`, regenerate with
`scripts/write_lambda_rollout_report.py`. The predictions above were registered before it ran.

| | registered | measured | |
|---|---|---|---|
| **P1** | `latent_vs_identity` rises ~1.7× at λ = 10, ~1.9× at λ = 30 | 0.0913 → 0.1519 (**1.66×**) → 0.1783 (**1.95×**) | ✅ **confirmed** |
| **P2** | reward correlation falls below the whole λ = 1 band on ≥ 4 of 6 assays at λ = 30 | **1 of 6** (Q8WTC7, 0.9757 vs band floor 0.9808). Mean is *unchanged*: 0.9876 → 0.9877 | ❌ **wrong** |
| **P3** | Step 3.4's ratio stays flat in k at every λ, because the *baseline* degrades — not because the model composes | flat at every λ (CAPSD 0.2995 → 0.3272, PHOT 0.0372 → 0.0260). Raw numerator grows **9.5×** (CAPSD) and **6.6×** (PHOT) over 9 steps while the denominator grows faster | ✅ **confirmed, including its stated reason** |
| **P4** | `reward_corr` at k = 9 degrades more at higher λ; CAPSD at λ = 30 below its λ = 1 value of 0.8348 | λ = 30 is 0.7183, below 0.8348 — but the **in-pass λ = 1 control is 0.7240**, not 0.8348. Against the control the effect is **0.0057**, and non-monotonic (λ = 10 is *best* at 0.7331) | ⚠️ **literally true, void as evidence** |
| **P5** | **no λ gives both readable rank preservation and λ = 1's reward accuracy** | λ = 10 gives both | ❌ **wrong — the registered better outcome** |

**P5 was the one worth measuring, and it was wrong.** λ = 10 preserves rank at 0.6852 with
every per-assay figure readable (max 0.7515, nothing above 1.0) *and* holds mean reward
correlation at 0.9859 against λ = 1's 0.9876 — a gap of 0.0017, with the deep-chain assays
*better* at λ = 10 than at λ = 1 (CAPSD k = 9: 0.7331 vs 0.7240; PHOT k = 9: 0.9848 vs
0.9747). What λ actually costs is one-step latent error, 1.66×, which lands at 0.1519
against its own 0.25 ceiling. **All three arms clear both one-step clauses.** Mean reward
error is *better* at λ = 30 (0.2448) than at λ = 1 (0.2843), and the single worst assay's
latent error improves with λ (0.2517 → 0.2242).

**What this does to Step 3.2's `rescope`.** It narrows it to the one reason that survives.
The `rescope` rested on two claims: (a) `rank_preserved_vs_input` is unbounded above, so a
pass at λ = 30 cannot certify the *absence* of collapse, and (b) rank is bought at a cost
not yet measured. **(a) stands unchanged.** **(b) is now measured and is not there** — the
cost is 1.66× on a metric with 40% headroom, and nothing on the reward axis. So the
operating point is **λ = 10**: it is the strongest weight whose every rank figure is
readable, it misses one rank clause by 0.0148, and this run shows that miss buys nothing
back in rollout. Step 3.2 stays `rescope` on the metric defect alone, and the defect is in
the metric, not the model.

**A finding this run was not designed to make, and the larger one.** Depth capability
varies by an **order of magnitude across assays and not at all with λ**. CAPSD's reward
correlation collapses 0.9886 → **0.7240** by k = 9; PHOT's goes 0.9975 → 0.9747. Across
three weights that gap moves by at most 0.0077. The obvious explanation is ruled out in the
wrong direction: CAPSD had **89%** of its chain edges in training and collapses, PHOT had
**5%** and holds — so this is not memorisation. They differ by 735 vs 118 residues.
**World Model B cannot be rolled out nine steps on the longest protein at any SIGReg
weight**, and that is a property of the model, not of this knob.

> **Two metrics in this phase now share one defect, and it is the same defect.** Step 3.2's
> `rank_preserved_vs_input` is unbounded *above*, so a pass cannot distinguish preservation
> from inflation. Step 3.4's `latent_vs_identity` is normalised by a baseline that *grows
> with k*, so a falling value cannot distinguish "does not compound" from "compounds more
> slowly than drift". Both were read as capability and neither measures it. The raw
> numerator is printed beside the ratio in `results/rollout_B.md` for exactly this
> reason; **a ratio against a moving baseline is a description of the baseline.**

> **Cross-pod control drift, recorded because it nearly produced a false finding.** Two
> λ = 1 numbers moved materially between the 2026-11-28/29 run and this one on identical
> settings: `reward_vs_identity` on D7PM05 by **34%** (0.3619 → 0.2396), and CAPSD's k = 9
> `reward_corr` by **0.11** (0.8348 → 0.7240). torch differs (2.15.0+cu132). P4 would have
> scored "confirmed" against the stale reference and means nothing against the in-pass
> control. **Every λ-curve in this project re-runs its own control in-pass; none is read
> against a previous rental.**

**What this does not change.** The paper's claim. H2/H3/H4 were measured on the GP
surrogate and `surrogate_exact` bounds search inside it; nothing here routes through World
Model B's latent. Registered as a Phase 3 result, as planned.

### 🔬 Reward-model investigation, 2026-12-01 — what accuracy planning needs, and where it lives

**Why this was run.** Step 8.1 concluded that the planning advantage is bounded by
surrogate accuracy rather than by search. That is a direction, not a target: "make the
reward model better" is not actionable until it has a number and an axis. Seven
experiments, all on cached data and a laptop — **no GPU was rented for any of this.**

**1. The axis is not global Spearman.** `results/surrogate_fidelity.md`. Replacing the
learned surrogate with synthetic ones at dialled fidelity, and charging every method in
H4's currency of distinct oracle reads, a surrogate whose **top-100 contains 5–10 of the
true top-100** beats both greedy and the additive null on GB1, TrpB4 and TEV. Global
Spearman **saturates**: at ρ = 0.99 the optimum is still found only 0–20% of the time.
The planner's own GP sits at mean **precision@100 = 0.047**, two assays at 0.000.

Also recorded there, and it changes which baseline matters: **the additive null beats
greedy** under a fixed budget on every landscape (GB1 at B=100, 5.075 against 4.046),
because greedy pays 76 oracle reads per step.

**2. The bar is reachable, and the null was too weak.** `results/reward_precision.md`.
A **pairwise one-hot ridge** on ~2,076 measurements reaches precision@100 **0.227** on
GB1 and **0.177** on TrpB4 — no language model, no latent, no world model — and clears
the 0.10 bar at ~576. So the honest baseline for anything built next is the pairwise
interaction model, roughly 5× stronger than the additive null Phase 6 compared against.

**3. Global Spearman selects the wrong model class.** Same file. On GB1 at N=2000 the
additive model wins on global ρ by 0.196 (0.495 against 0.299) and loses on precision@100
by **3×** (0.077 against 0.227). Across all 36 configurations the two metrics correlate
+0.135, so this is *not* a general anti-correlation and within a class more accuracy does
help — the failure is specifically in model **selection**, which is what Step 2.2's gate
did. That is how H1 passes at 0.574 while `surrogate_exact` finds nothing.

**4. The representation adds nothing where a planner reads.**
`results/representation_precision.md`. Six feature sets through the same split, ridge and
metric — which this project had not done. Adding the 1280-d pooled SaProt embedding to
pairwise one-hot moves precision@100 by **zero** (GB1 0.227 → 0.227, TrpB4 0.177 → 0.177).
The embedding alone is worse than one-hot pairwise. The registered MSA-Transformer prior,
worth +0.096 on H1 and the strongest single component Phase 2 found, scores **0.000** at
the top of both landscapes.

**5. It does not transfer across proteins.** `results/cross_protein_precision.md`,
`results/proteingym_transfer.md`. Leave-one-protein-out over the four complete landscapes
and then over the seven planning assays: mean precision@100 **0.002** against 0.038 local,
six of seven assays at exactly 0.000, and **negative** global ρ on three (PHOT −0.415
transferred against +0.893 locally, on the same rows).

**6. Epistasis does not transfer either, and a trained adapter does not rescue it.**
`results/epistasis_transfer.md`, `results/epistasis_adapter.md`. The registered prediction
was that ε = F(ij) − F(i) − F(j) + F(WT) *would* transfer, being invariant to the affine
rescaling that makes assays incomparable. **It was wrong**: transferred ρ(ε) **+0.028**
against a within-protein ceiling of **+0.414**, with GB1 at +0.731 within and −0.180
across. A learned adapter over the per-residue latent — the mechanism the proposal
actually specifies — reaches **+0.052** against **+0.040** for residue identities alone.
On the five folds large enough to be stable it wins 5/5, by **+0.017**: a real
contribution, about **4% of the within-protein ceiling**.

#### What this changes, and what it leaves standing

**The scoping, not the architecture.** World Model B is already per-protein by
specification, and the GP surrogate is already fitted per assay (`gp_reward.py` splits per
assay). What the proposal does *not* scope per protein is the **reward head**, which trains
one fitness head across assays — and that is the piece this contradicts. The change is the
model **class** at a scoping the project already uses.

**Two jobs for the encoder survive**, both in the proposal and neither refuted here:
*cold start*, before any measurement of the target exists, where the zero-shot prior
currently scores 0.000 at the top; and *multi-step rollout*, which has never been tested
at all — `biodreamer/planning/` imports no world model, and MCTS pays true-oracle reads
during tree search rather than imagining for free.

**What these results do not establish.** Every negative finding here is a *frozen* pooled
or per-residue SaProt state with a small head, one architecture, no hyperparameter search.
None of it rules out that a differently trained representation transfers. What is solid is
the apples-to-apples comparisons: identical folds, identical splits, one thing changed.

---

# Phase 4 — World model A (flow matching)

---

## Step 4.1 — Implement `M`

**Work.**
- [x] Conditional flow matching: Gaussian source, linear path, vector-field regression.
      `biodreamer/world_model/model_a.py`. Over the **residual** `Δ = h_next − h`, which is
      what B predicts, so H2 compares heads rather than targets.
- [x] Shortcut / self-consistency objective for few-step sampling.
- [x] **Verify `K = 4` sampling matches many-step sampling** — measured on PHOT_CHLRE,
      2026-11-29: **FAILS**. The DDPM arm scores `few_step_fidelity` **+0.0385** (and ≈ 0 at
      K = 2 and K = 16 alike, so more steps do not close it); the flow arm diverged in
      training and returns `nan`. The toy's 0.975/0.994 did not transfer. See
      `results/h2_dynamics.md`. *This check is the one that should have caught the sampler
      bug below and did not: it was run only at the operating K, and the bug's signature is
      visible only when K is varied.*
- [x] DDPM variant behind a flag, for the ablation (`--arch ddpm`, sharing the same
      conditioning network as the flow arm so the ablation is about the process).
- [ ] Trajectory-level prediction where trajectory data permits (attacks error compounding
      directly rather than hoping per-step accuracy composes).

**Implementation notes that are results in their own right.**

*The shortcut objective is load-bearing, and getting its conditioning backwards is fatal.*
The field is conditioned on `j = −log2(d)`; self-consistency bootstraps **downward** from
the smallest step, so the flow-matching term must anchor the **largest** `j`. The first
version anchored `j = 0`, leaving the bootstrap regressing on its own output with no base
case: training reached 1.8e12 and then NaN. With the mapping fixed, a toy goes from
`few_step_fidelity ≈ 0` and divergent integration to **0.975** at hidden 64 and **0.994**
at hidden 128. `test_the_flow_term_anchors_the_SMALLEST_step_not_the_largest` pins it.

*Flow matching is at its worst exactly where this project sits.* Its regression optimum is
`(x1 − x_τ)/(1 − τ)`, which diverges when the conditional is a point mass — and B reaches
0.07 one-step error, so `p(h_next | h, a)` really is nearly deterministic. Measured before
the fix: pure flow matching *degraded* from 0.18 to 0.48 as capacity grew. σ_min = 0.02 at
the data end bounds the optimum. This is recorded now because it is a reason A may lose
that is about the regime, not about A being a worse idea.

*The residual must be standardised.* An untrained DDPM sampler returned variance **6.6e4**,
because its `x0` estimate divides by `sqrt(abar) ≈ 3e-3` at the noisiest step. A running-RMS
buffer ships with the checkpoint so inference never needs the training data.

*Clipping `x0` is mandatory and breaks the DDIM identity unless `eps` is recomputed.* The
clip that fixes the 6.6e4 variance above also invalidates
`x = sqrt(ab)*x0 + sqrt(1-ab)*eps`, which the DDIM update assumes for the pair it is handed.
Keeping the raw `eps` injects an inconsistency at every step, and they accumulate, so **more
steps is worse**: 0.863 at K=4, 0.267 at K=16 and **2.198 at K=100** on a deterministic toy,
against a monotone 0.963/0.335/0.300 once `eps` is recomputed from the clipped `x0`. This
shipped into a full GPU run and **voided the DDPM arm's entire Step 4.2 result**, because the
arm's only sampler tests asserted a gradient exists and the output does not explode.
Boundedness is a different property from correctness, and a bounded-but-wrong sampler is what
a boundedness test cannot see. Fixed in `a8f7b92`; three correctness tests now pin it, each
verified to fail on the reintroduced bug. The legacy `DDPM` in `protein_dreamer/legacy/` is
immune by construction — its posterior-mean update never touches `eps` — and was never
consulted.

---

## Step 4.2 — H2: A versus B `M`

**Experiments.** Three arms — flow matching, DDPM, deterministic. Run 2026-11-29 on
PHOT_CHLRE, 3 seeds per arm from one encode:
- [x] Multi-step error compounding (same protocol as 3.4). B **−0.00096 ± 0.00020** (does
      not compound, confirming 3.4); DDPM **+0.0506 ± 0.0091**; flow diverged.
- [x] Diversity among top-ranked candidates. B 1.011 ± 0.198, DDPM 1.041, flow 0.590 —
      and the registered `≥ 1.10` ratio is **underpowered** against a 19.6% seed sd.
- [x] **Wall-clock and sampling cost per rollout.** B 1.18e−05 s/transition against DDPM
      6.05e−04 and flow 4.97e−04: **51.2× and 42.0×**, which trips the 5× cost override.
- [ ] Uncertainty quality from flow-sample variance versus ensemble disagreement — not run.
      Both generative arms failed the Step 4.1 gate that is its precondition, so a variance
      measured from a sampler that is near-uncorrelated with itself across step counts
      would not mean anything.

**Go / no-go.** If B matches A at a fraction of the cost, **report that** — it is a legitimate
finding, it simplifies the system, and the pre-registration already allows for it.

**Outputs.** `results/h2_dynamics.md`; H2 verdict.

**Result: H2 FAILS.** B is sufficient; the registered outcome is to simplify the
architecture. Three qualifications are load-bearing.

1. The `flow` arm **diverged on all three seeds**, and the registered repair
   (`--shortcut-warmup 5`) **also diverged**, at the first epoch the bootstrap was active and
   at 1/24 of its nominal weight. The registered prediction that the repair would hold is
   refuted. The arm is reported as **not successfully trained in this project** — an honest
   limitation of this implementation, *not* a measurement of flow matching and *not* evidence
   that generative dynamics cannot help.
2. The `ddpm` arm's **first set of numbers is void**: they were read off a sampler with a
   broken DDIM update (see Step 4.1). The arm was re-run from scratch on the same encode and
   seeds; every figure above is the re-run. The verdict is unchanged in every component, but
   the bug was *flattering* the arm on the co-primary (+0.7599 void → **+0.6186** corrected),
   so the corrected reading is worse than the one first published.
3. **Five defects in this project's own code** were found by this run — four in the
   measurement code, one in the model itself. One was producing a noise co-primary **in A's
   favour**; one voided an arm's whole result. All are logged as amendments with their fixes
   and pinned by tests.

---

# Phase 5 — Planner validation on synthetic landscapes

## Step 5.1–5.2 — SLIP `M`

**Why this comes before the real H4 test.** Two reasons. You cannot debug a planner and a world
model at the same time — synthetic landscapes give exact ground truth and unlimited queries, so
planner bugs are separable from model error. And the real combinatorially complete landscapes
are precious held-out data: burning them on planner debugging would compromise the one honest
test of H4. Also, this is the only place a horizon beyond ~8 can be examined at all.

**Work.**
- [x] Stand up SLIP (Potts model fit to real alignments, tunable epistatic horizon).
      `biodreamer/eval/potts.py`. **Deviation:** the couplings are Gaussian, not fit to real
      alignments -- SLIP's five parameter files are not in the repository and fetching them
      is a download that has not been made. `from_slip_npz` reads that exact format and is
      tested against SLIP's own fixture on all 125 sequences, so the substitution is one
      argument. Registered in `PREREGISTRATION.md`.
- [x] Wire it as an oracle behind the same interface as the learned reward head.
      `to_landscape()` materialises it, so every existing baseline and metric runs unchanged.
- [x] **The planner itself**, which Phase 5 needs and which did not exist:
      `biodreamer/planning/mcts.py`, UCT over substitutions, budget-counted.

**Experiments.**
- [x] Does planning beat greedy and the additive null, and **how does the margin scale with
      the ruggedness parameter?** Measured 2026-11-29/30. **The margin is flat at about
      -0.2 across measured epistasis 0.0 to 0.7** -- it does not rise with ruggedness. The
      interesting row is the additive null's, which falls 1.000 -> 0.668 while greedy only
      falls 0.998 -> 0.938: hill-climbing stays near-optimal when 70% of the variance is
      epistatic.
- [x] Horizon sweep well past 4. d = 4 to 16; the margin is 0 at d = 4 and 6 (the budget
      exceeds the space), then falls monotonically.
- [x] Planner correctness checks: does it find known optima in landscapes where they are
      known? **Yes** -- it crosses the reciprocal-sign-epistasis valley that traps greedy,
      and its optimum hit rate rises monotonically with budget, 0.00 to 0.53.
- [x] **Added: the economy H4 actually runs in.** The three above charge the planner a true
      fitness read per tree node. H4's planner searches a learned model for free and spends
      its budget on verification, and under that economy the binding constraint is the
      model's accuracy rather than the planner. See the result below.
- [x] **Added: planner tuning, done here and frozen.** `c_puct = 0.25`, `rollout_depth = 0`,
      chosen on a 6 x 4 x 3 grid. Phase 5 is the only place this project may tune a planner.

**Hard rule.** No biological claim from this phase. Note the known limitations in the write-up:
direct-coupling models underestimate strong long-range epistasis, Potts energies correlate only
partially with measured epistasis, and Potts-based simulated evolution tends toward non-neutral
sequences.

**Outputs.** `results/synthetic_planner.md`, `results/phase5_synthetic.json`,
`results/phase5_tuning.json`, `results/phase5_surrogate.json`,
`results/phase5_surrogate_real_shape.json`, `results/oracle_budget.json`.

**Result.** Three findings, in order of how much they bear on H4.

1. **At the registered decisive budget B = 100, on the real four-site twenty-residue assay
   shape, clearing BOTH registered H4 margins needs a surrogate with Spearman ~ 0.70.** This
   project's reward head measures +0.409 (Step 2.2) and +0.574 (H1), against an H1 gate of
   0.55. All are below it, and the requirement is derived under assumptions generous to the
   planner throughout: perfect search, uniform model error, and a shape where greedy is
   already crippled to one step. **This is a registered prediction that H4 will fail**, made
   before the held-out landscapes are touched.
2. **At B = 1000 the registered `best_fitness_margin > 0.05` is unachievable by anything**,
   including a perfect model searched perfectly: greedy already reaches 0.969, so the whole
   headroom is 0.031. B = 1000 is greedy's own operating point and the requirement to report
   there was added before any planner result existed.
3. The planner is **correct but budget-inefficient** when every search step costs a true
   measurement -- tuned, it loses to greedy by 0.19. That is a statement about the economy,
   not about planning.

Also established: the hit-rate margin, not the best-fitness margin, is H4's binding
constraint (0.691 against 0.233 at B = 100), and the two registered margins disagree about
which budget favours the planner. Over-optimism on the planner's own picks reaches 6 sigma
at the accuracy this project's reward head has, which is Step 6.1's case quantified -- but
the mutational trust region is a weak instrument at this shape, because 81% of a four-site
landscape sits at the maximum Hamming distance and there is no "far from the data" to
exclude.

Predictions scored **three of six, with all three wrong ones in the planner's favour** --
the same pattern as Phase 4. Three defects in this project's own code were found and fixed
here: two MCTS termination bugs and a SLIP loader that had guessed every convention in the
file wrong.

---

# Phase 6 — Policy and planning on real landscapes

This is where the paper's central claim is won or lost. The held-out landscapes are spent here.

---

## Step 6.1 — Trust region and model exploitation `M`

**Why.** Planning inside a learned reward model with no new experimental queries is offline
model-based optimisation, whose characteristic failure is that the optimiser finds precisely the
out-of-distribution points where the surrogate is over-optimistic. DynaPPO had safeguards; much
later work dropped them. These are reinstated.

**Work.**
- [ ] Three-part admissibility predicate: SIGReg-statistic latent plausibility; model
      disagreement threshold; hard mutational budget from the nearest training sequence.
- [ ] Calibrate thresholds on training data.
- [ ] Action masking in the policy; candidate rejection at inference.

**Experiments.**
- [ ] Rejection rates, and where rejected candidates lie relative to the data manifold.
- [ ] **Ablate the trust region** — how much does predicted fitness inflate without it, and how
      much does true fitness fall? This quantifies the exploitation the safeguard prevents and
      is a result worth reporting in its own right.

**Outputs.** `results/trust_region.md`.

### ✅ Done 2026-11-30 — and the decisive quantity is not the trust region

Calibration first, per Phase 5's registered recommendation. **The surrogate reaches
+0.234 (GB1), +0.214 (TEV), +0.205 (TrpB4) against Phase 5's registered requirement of
0.690**, and +0.601 on the near-additive negative control ParD3. 28× the registered
label allocation buys +0.04. On TrpB4 the GP is *worse* than the prior it was built on.

**The additive null matches it on every landscape** — +0.246 / +0.205 / +0.196 / +0.605
against the surrogate's +0.234 / +0.214 / +0.205 / +0.601, both fitted on the same scan.
That explains the flat label curve (an additive model saturates once every substitution
is observed once) and ParD3's +0.86 (a near-additive landscape is one it fits nearly
exactly). H1's +0.250 margin over the null on ProteinGym assays stands; the claim is that
it does not **transfer** to complete four-site landscapes.

**The trust region is a net harm where it matters.** On GB1 and TrpB4 every component
rejects the global optimum at every threshold short of the no-op. It does cut
over-optimism (GB1 inflation −0.790 → −0.208) but never improves the gain and on TrpB4
lowers it 0.553 → 0.397. The latent-plausibility component could not be built at all —
no world model exists for a held-out landscape — and `f0` substitutes, declared.

**The posterior is wildly overconfident**: 1-sd coverage 0.060 / 0.046 / 0.281 / 0.191
against a calibrated 0.683, with standardised-residual sd reaching ~5 × 10⁵.

---

## Step 6.2 — H3: Policy comparison `M`

**Experiments.** Common world model, four policy classes:
- [ ] PPO + entropy bonus (the reference the others must beat)
- [ ] Active Inference / expected free energy, **with η swept including η = 0**
- [ ] MCTS
- [ ] GFlowNet
- [ ] Low-data regime (<100 labelled variants) specifically
- [ ] Correlate policy ranking with the uncertainty calibration measured in 2.3 — that
      correlation *is* H3 as stated

**Expect a possible negative result for Active Inference.** Champion et al. found an
expected-free-energy agent collapsing onto a single action where the reward-maximising variant
of the same architecture explored successfully. H3 is phrased so this is reportable rather than
awkward.

**Outputs.** `results/h3_policy.md`; H3 verdict.

### ⚠️ Verdict 2026-11-30 — headline CONTRADICTED, mechanism NOT supported

A real policy difference exists, but only on one landscape. On GB1 **PPO + entropy
reaches 0.5674 against seven policies tied at exactly 0.5250** — a gap of 0.042, three
times its own seed sd. On TrpB4 the gap is 0.000; on TEV every policy reaches 1.000
because its optimum is bought by the mandatory scan.

**Active Inference's epistemic term contributes nothing**: η ∈ {0.5, 1, 2, 4} match
η = 0 exactly on GB1 and TEV, and beat it by +0.011 on TrpB4. The registered expectation
— *"if PPO with an entropy bonus matches or beats Active Inference, that is the reported
result"* — is met.

**Step 6.1's calibration result is the mechanism.** The seven-way exact tie happens
because the posterior sd is too small to reorder the top 23, so `mean + η·sd` is just
`mean`. With 1-sd coverage at 0.013–0.060 on GB1 against a calibrated 0.683, expected
free energy collapses to greedy whatever η is set to.

`spearman_calibration_vs_policy_rank` is **+0.244** against a 0.5 bar, so calibration
does not explain the ranking. Two declared deviations: the correlation runs across a
miscalibration sweep rather than four landscapes, and is read on a **fixed η = 1**
because max-over-η is algebraically confounded with sd scaling.

---

## Step 6.3 — H4: Multi-step planning `L` ⚠️ **the main event**

**Why.** The project's central claim, and the one the additive-null critique is aimed squarely at.

**Work.** Confirm the firewall (Step 0.3) one more time before running. Use the `planning`
instance only.

**⚠ 2026-11-30: the registered surrogate cannot be built on the primary landscape.** `f0`
was fixed as the MSA Transformer ensemble read from ProteinGym's archive, and neither TEV
nor TrpB4 is a ProteinGym assay -- the firewall itself records `TEV: []` and `TrpB4: []`
under `evaluation_sources`. There is no alignment for either protein on disk, and GEMME,
EVE and TranceptEVE are blocked for the same reason. The masked-marginal prior is
substituted and its cost measured on GB1, where both exist; see `PREREGISTRATION.md`.

**⚠ BLOCKING REQUIREMENT, added by Step 1.1.** Reconcile the oracle budget with the baseline
definitions **before** running anything here. H4 is registered as a margin at **B = 100** true
evaluations; "greedy" is registered as **5 restarts × 20 steps**, which Step 1.1 measured at
**order 10³** distinct evaluations on a four-site landscape — one step over 20 residues at four
sites costs 76 neighbours. Left as it stands, H4 is won trivially by holding the planner to 100
calls and the baseline to none, which makes it unfalsifiable in the easy direction. Use
`CountingOracle` (`biodreamer/eval/baselines.py`) to price every baseline in the same currency,
and note that a single-mutant scan alone costs 76 of the 100 — so the registered sweep point
B = 30 does not pay for the scan at all. Decide and record whether B counts the scan.

**Experiments.** On **TEV four-site (depth-filtered, primary)**, TrpB4 and GB1, each fully held
out. PhoQ is withdrawn (Step 0.2: only 1,659 of 160,000 functional, binary selection):
- [ ] vs **additive null** ← decisive
- [ ] vs **"stack top-k beneficial singles"**
- [ ] vs **greedy with 5 random restarts on the project's own reward head**, as registered —
      *not* single-step ← isolates planning from the reward model
- [ ] vs random within the same mutational budget, and wild type
- [ ] vs DynaPPO, µProtein / µSearch, StructEvo, ProSpero
- [ ] **Correlation between ProteinDreamer's predictions and the additive null's** — reported
      always; a high correlation falsifies H4 regardless of absolute performance
- [ ] Negative controls **ParD2, ParD3 and protein-level DHFR**: a win here indicates reward
      exploitation, not epistatic reasoning
      - **2026-11-30: ParD2 is WITHDRAWN and ParD3 was nearly lost.** ParD2's variable
        positions are unknown and no ProteinGym assay contains it, so its variants cannot
        be spliced into a protein and cannot be encoded at any price. ParD3 looked equally
        unavailable -- the firewall bans both `F7YBW8_MESOW` assays at identity 1.000, but
        neither is SSMuLA's three-site library. Its sites were recovered as **(61, 64, 80)**
        by joining genotypes to `Aakre_2015`: 127 shared variants at Spearman **+0.979**,
        against **9 at -0.033** for the previously committed (52, 64, 80). DHFR at protein
        level is in ProteinGym as `DYR_ECOLI_*` and is not encoded. So the falsification
        condition rests on **ParD3 alone**, which narrows it -- the wrong direction for a
        condition whose job is to catch reward exploitation, and recorded as such
- [ ] Metrics: global-optimum hit rate; trap escape rate; path-accessibility versus ground truth.
      Report accessibility and greedy failure **separately** — Step 1.1 found 26% of dimension-3
      hypercubes admit no monotone shortest path while greedy still solves 99% of them
- [ ] ≥5 seeds with variance reported

**Go / no-go.** Compare against `PREREGISTRATION.md` and accept the answer. If H4 fails, go to
Step 8.1's decision table — a well-executed negative result here is publishable and useful.

**Outputs.** `results/h4_planning.md`; H4 verdict.

### ⚠️ Verdict 2026-11-30 — **NOT DECIDABLE AS REGISTERED**

Depth-filtered TEV's optimum `MDHS` is a **single mutant**, so the mandatory scan every
method pays for finds it and both decisive margins are identically 0.00 for everything.
Unmeasurable, not failed. ParD3 is degenerate the same way, so
`margin_on_negative_controls` cannot fail either.

Where the margins are measurable the planner clears neither bar at B = 100: TrpB4
−0.018/−0.083 fitness and +0.000 hit, GB1 +0.000/+0.000. **`surrogate_exact`, the
enumeration ceiling that bounds any planner inside this surrogate, clears neither
either** — so the search is not the constraint. `correlation_with_additive` maxes at
+0.787 and does not trip, while the accuracy comparison says the surrogate *is* the null.
Greedy with 5 restarts is the strongest method on TrpB4 at every budget.

---

## Step 6.4 — Longer horizon `M`

**Experiments.** HIS3 hypercubes at dimension 5–9: does the planner's advantage persist past
the four-site regime? Caveat it properly — one protein, segment-local hypercubes, heavily
overlapping, measurement floor.

### ✅ Done 2026-11-30 — no advantage appears at any horizon

**0 of 24 (dimension, budget) cells clear either H4 bar.** Margins stay inside
−0.036..+0.028 on fitness and −0.080..+0.042 on hit rate across dimensions 4–9. Measured
in the **oracle-cost** economy, labelled as such, because HIS3 hypercube corners are not
encoded. `stack_topk` is the one baseline that degrades with dimension (0.256 at d = 9
against random's 0.834) — the clearest epistasis signal in the step. Full table in
`results/longer_horizon.md`.

---

# Phase 7 — Ablations and robustness

## Step 7.1 — Required ablations `M`

**Why.** These are what make the architectural claims credible; each corresponds to a decision
the revision made, and an unablated decision is an assertion.

- [x] Per-residue versus pooled latent
- [x] With / without inverse-dynamics head
- [x] With / without SIGReg; and the action-contrastive alternative
- [x] Flow matching vs DDPM vs deterministic
- [x] Few-step vs many-step sampling
- [x] η in the expected free energy, including 0
- [x] Static structural context present vs absent
- [x] Encoder backbone swap
- [x] EMA target reinstated (does it help after all?)
- [x] Trust region on / off (from 6.1)

### ✅ Done 2026-11-30 — 10/10, and the largest real effect was never on the ladder

Six were already measured by the phase whose subject they were — the three dynamics arms
**are** Phase 4, the η sweep **is** Step 6.2, the trust region **is** Step 6.1 — and are
harvested with a pointer to the run that measured them. `scripts/phase7_inventory.py`
**fails** if a harvested claim loses its evidence, so the table cannot rot into prose.
Four had never been run and were run at 3 seeds on a rented A40.

| ablation | Δ `rank_preserved_vs_input` | Δ / seed sd | real? |
|---|---:|---:|---|
| pooled vs per-residue state | +0.4317 | +9.8 | **real but misleading — see below** |
| inverse-dynamics head off | +1.3946 | +42.3 | yes, but see below |
| EMA target 0.996 | +0.0893 | +3.3 | yes |
| SIGReg off | +0.0068 | +0.2 | **no — inside seed noise** |
| action-contrastive instead | −0.0323 | −1.3 | no |

**`abl_pooling`'s +0.4317 was read twice on one assay and got two wrong answers.**
`rank_preserved_vs_input` is a *ratio*, and mean-pooling destroys rank before the world
model sees the input: on PHOT the pooled input's effective rank is **7.5** against the
per-residue input's **90.4**. I first reported the +0.4317 as the largest effect in Phase
7 and the main cause of Step 3.2's failure; I then corrected it to a *pure* denominator
artifact, concluding from PHOT's absolute latent ranks (per-residue 21.3, pooled 5.0) that
the registered state was the stronger representation. **Both readings were single-assay,
and the second was the same error as the first in the other direction.**

The paired six-assay reading (Step 7.2, `results/pooled_vs_residue_gate.md`) settles it.
Over all six assays at three seeds each: the numerator favours pooling **1.63×** (latent
eff. rank 7.82 vs 4.80) and the denominator favours it **2.97×** (input eff. rank 21.64 vs
64.31), together most of the 7.00× ratio gap. **On absolute latent rank pooling wins 5 of
6 assays** — PHOT, the assay the correction rested on, is the one exception. So the effect
is real, the metric overstates it about threefold, and the registered state is *not* the
stronger representation outside PHOT. What stands from the correction is the confound, not
the conclusion.

Phase 3 warned that this metric confounds starvation with collapse; it confounds a
low-rank input too. Two further confounds, measured not argued: the metric grows with data
volume (same assay and state: 0.667 at 20,000 transitions, 1.213 at 60,000), and the six
planning assays differ threefold in transition count, so the gate's mean-across-assays
clause measures data volume alongside architecture. Pooled `rank_preserved` on PHOT
reaches **1.2166** — above 1, crediting the latent with more effective rank than its input
has.

**SIGReg does nothing measurable**, against Step 3.1's description of it as "the
anti-collapse mechanism, and with no EMA it is the ONLY one". The first seed run
suggested it nearly doubled rank preservation; three seeds showed that was noise. The
registered arm's own spread is ±0.0249 on a mean of 0.0523 — 48% relative — which is
Phase 3's anecdotal instability with a number attached.

**Removing the inverse head clears the rank gate while learning nothing**: rank 1.447,
twice the 0.70 threshold, with the action recovered at 0.044 and one-step error at 0.474
of the identity baseline. SIGReg inflates an unconstrained latent into isotropic noise,
which maximises the gate's own metric. This is the first direct evidence that Step 3.2's
one-step clauses, added 2026-11-29, were necessary.

**Outputs.** `results/ablations.md`, `results/phase7_inventory.json`,
`results/phase7_ablations.json`.

## Step 7.2 — Seeds and variance `S`

**Why.** ProteinJEPA's gains replicated inconsistently across seeds. Single-seed results in
this area are not evidence.

- [x] ≥3–5 seeds on every headline number; report variance, not just means.
- [x] Verify end-to-end reproducibility from a committed config + manifest hash.

### ⚠️ 2026-11-30 — a registered PASS did not survive re-seeding

A headline number is defined as **a metric with a threshold in `plan.yaml`** — fixed
before the answer was known. Of the 32, thirteen rested on a single seed, and **H1's
could not be re-seeded at all**: `h1_split` samples 300 training points from the order≤2
pool and only that one draw was ever encoded, so every other seed died on a `KeyError`.
Encoding the pool (60,424 variants, 21.4M residues) made the split seed a free parameter
for the first time.

| condition | seed 0 | mean ± sd (n=5) | seeds clearing |
|---|---:|---:|---:|
| `zeroshot_feature_margin > 0.05` | 0.0546 **PASS** | **0.0463 ± 0.0051** | **1/5** |
| `spearman_mean_gp >= 0.55` | 0.5247 FAIL | 0.5238 ± 0.0075 | 0/5 |
| `gp_margin_over_ridge > 0.05` | 0.1347 PASS | 0.1338 ± 0.0075 | 5/5 |

`zeroshot_feature_margin`'s PASS is **withdrawn as not reproducible**. Nothing was done
wrong: the seed was locked in advance and 0.0546 is what seed 0 gives — but the
quantity's seed noise (0.0051) is the size of its distance from its own threshold, so a
one-seed reading could not resolve the comparison it was asked to decide. The other two
re-seed cleanly in opposite directions, so this is not re-seeding washing everything out.

**Reproducibility: the arithmetic reproduces, the provenance does not.** 709/709 values
identical on the epistasis audit, 146/146 on H1 — including a GP fitted by 300 Adam steps
on a GPU — and **5 of 6 recorded data hashes verified, with the sixth declared deleted**.
That sixth is the 1.78 GiB zero-shot archive, which was not retained after
`extract_pgym_priors.py` sliced out the five columns the project uses, so its recorded
hash can no longer be recomputed. Rather than leave an unverifiable entry, the *derived*
artifact is now registered with its own hash (`data/processed/pgym_priors.npz`,
`sha256:984d7a61219b…`), the deletion is declared in `DATA_REGISTER.md` so the manifest
check reports it as documented rather than as an unexplained gap, and the archive's
contents are verified from the other end: `scripts/verify_pgym_priors.py` reproduces
ProteinGym's published `ESM2_650M` column from our own ESM-2 masked marginals across
**22 of 22 splits and 946,165 variant scores** at Spearman **0.999838–0.999999**. Two
independent computations agreeing to 4–6 decimals establish a faithful ingest without the
zip — and incidentally qualify the register's "rho = 1.0000" as a 4-dp rounding rather
than an identity. Two defects were found in the
process: `--max-transitions 0` meant *uncapped* to the encoder and *zero* to the trainer,
silently producing fifteen empty runs; and the tracker's own `git_dirty` flag was
**unfalsifiable**, reading True for every run ever recorded because a clean tree and a
failed `git` both returned `None`. Phase 7's runs are the first in this project recorded
from a verifiably clean tree.

**Outputs.** `results/seeds_variance.md`, `results/phase7_seeds.json`,
`results/phase7_repro.json`.

### ✅ Verdict 2026-12-01 — GATE PASSES, `min_seeds_on_headline` = 3

The last five single-seed headline numbers were Step 3.2's. Closing them took the
registered per-residue gate over the six planning assays at three seeds on a rented A40
(18 runs, 6 h, all with a verifiable clean-tree sha). `min_seeds_on_headline` 1 → **3**,
against a registered floor of 3.

Two qualifications belong with that number rather than after it:

- **The minimum excludes one registered threshold that was never measured**
  (`4.2 error_growth_slope_ratio`). A number never produced has no seed count to minimise
  over, so excluding it is the only coherent reading — but it is *excluded, not
  satisfied*, and counting it as zero would fail this gate. It is unmeasured for a reason
  already on the record rather than by neglect: `results/h2_dynamics.md` reports it **NOT
  APPLICABLE**, because the denominator — World Model B's error-growth slope — is itself
  ≤ 0 (−0.00096 ± 0.00020), so B's rollout error does not compound and a ratio against it
  is undefined, and the flow arm it would be compared against diverged on all three seeds.
  The condition is **not met rather than waived** and no number of seeds can make it
  meaningful.
- **For Steps 2.2 and 2.4 the seeds are *split* seeds, not training seeds.** They re-draw
  H1's 300-point split and refit; they do not re-initialise a network. That is the
  variance H1 was most exposed to — it is what withdrew `zeroshot_feature_margin` — but it
  is a narrower claim than seed-robustness of a trained model, and the census's seed
  column cannot tell the two apart.

Step 2.5's three thresholds were also measured for the first time in this step (they had
never been read at all): `msa_prior_margin_over_esm2` +0.0951 ± 0.0116 **PASS 5/5**,
`spearman_mean_gp_complete` 0.5805 ± 0.0106 **PASS 5/5**, `structure_kernel_margin`
+0.0209 ± 0.0046 **FAIL 0/5**.

---

# Phase 8 — Paper

## 📋 Execution plan for Phase 8, written 2026-12-01 **before the SIGReg sweep landed**

Registered here rather than in a scratch file for the same reason the sweep's prediction was:
the order matters. At the time of writing, 75 of the sweep's 90 cells are on disk and none
have been read. Phase 8's job is to decide what the paper says, and a plan written after
seeing the last result is not a plan, it is a rationalisation.

**Scope.** One open gate remains (3.2) and four Phase 8 steps are untouched. No GPU is needed
for any of it once the sweep's pod is terminated — every step below is CPU, documents, and
the literature.

### S0 — Land the sweep and destroy the pod

| | |
|---|---|
| Do | Wait for `SIGREG_SWEEP_DONE`; tar `results/sigreg_sweep/`; pull it; **md5-verify against the pod** *before* stopping, because the container disk is wiped on stop. Then Stop → Terminate. |
| Verify | 90 JSONs local, md5 identical, `console.runpod.io/user/billing` shows **$0.000/hr**. |
| Risk | CAPSD is the last assay and ~half the total runtime. If it trips, the other five assays are already banked and the sweep is still readable at 75 cells — say so rather than re-renting. |

### S1 — Read the sweep and close Step 3.2, the last open gate

| | |
|---|---|
| Do | `scripts/write_sigreg_sweep_report.py`. **Check the control before the curve:** λ = 1 at three seeds must land near the 2026-11-29 single-seed 0.354 / 0.279 / 0.089. If it does not, something other than λ moved and the dose-response is not about SIGReg — report *that* and stop. |
| Then | Classify the mechanism: rank rises with λ beyond 2 seed sd → **outvoted**; rank flat across a 30× weight range → **inert**, which is the stronger negative. |
| Verdict | Read against the prediction registered in `scripts/phase3_sigreg_sweep.sh`. `no-go` if the frontier never passes (rank ≥ 0.70 **and** one-step ≤ 0.25 together); `rescope` only if some λ clears all four clauses, which would mean the gate was answerable and the registered weight was wrong. |
| Verify | `bdtrack status` reports **open gates: none**. |

### S2 — Step 8.1, the claim

The registered decision table has five rows. The observed outcome set matches **none** of
them:

| | registered | observed |
|---|---|---|
| H1 (2.2) | ✓ or ✗ | **re-scoped** — pass for the completed pipeline, fail for the hypothesis under test |
| H2 (4.2) | ✓ or ✗ | **✗** `candidate_diversity_ratio` 1.031 vs 1.1; A's few-step fidelity 0.039 vs 0.95 |
| H3 (6.2) | not in the table | **✗** headline contradicted, mechanism unsupported |
| H4 (6.3) | ✓ or ✗ | **not decidable as registered**, and ✗ where measurable |

| | |
|---|---|
| Do | Write `results/claim.md`: the table reconciliation, the chosen claim, and a section-by-section outline in which **every number names the `results/` file it comes from**. Add the missing row to the registered table rather than rounding the outcome to the nearest row that exists. |
| Constraint | Contribution 2, the trajectory benchmark, stands in every registered branch and is what this project actually produced. The outline leads with it. |
| Verify | Every figure and number in the outline resolves to a committed `results/*.json` or `*.md`; no claim rests on a run flagged dirty-tree without that being stated. |

### S3 — Step 8.3, the rescope decision

Done before S4 because the claim determines the venue, not the reverse.

| | |
|---|---|
| Do | Record **(a) benchmark + pre-registered negative result** as triggered, with the evidence, and record explicitly why not (b) the library/distribution formulation and (c) MolDreamer / CellDreamer — both are new projects, not rescopes of this one's results. |
| Verify | Verdict recorded with the trigger condition quoted from the registered text. |

### S4 — Step 8.2, venue

| | |
|---|---|
| Do | Satisfy cross-cutting item 16 (re-check the literature) in the same pass: get **real, sourced dates** for MLCB/MLSB and the next NeurIPS/ICML/ICLR cycle, and re-check the Cerebra / StructEvo / MULTI-evolve timeline that cost this project two of its four original contributions. |
| Verify | A dated deadline from a primary source, not from memory. If no date is published yet, record that fact with the date checked. |

### S5 — Step 8.4, reproducibility package

Two registered experiments, both currently unrecorded.

| | |
|---|---|
| `licence_clearance` | Enumerate what the **release** actually depends on — pip deps, model weights, datasets, and any vendored third-party code — and clear each. `DATA_REGISTER.md` already clears the data and the encoders; what is not yet cleared is the set of components that carry H1's pass (ProteinMPNN, Kermut, the MSA zero-shot prior), and ESM3/Cambrian and Rocklin need closing out explicitly even if the answer is "not in the dependency path". |
| `repro_package` | Manifest hashes, seeds, `PREREGISTRATION.md`, model card, `DATA_REGISTER.md`. **And the two credibility flags**: 334 runs recorded from a dirty tree and 223 against an older `plan.yaml`. These must be disclosed with what they do and do not invalidate — a repro package that hides them is worth less than one that states them. |
| Verify | Both experiments recorded; `pytest` green; `bdtrack status` flags either cleared or disclosed in the release notes. |

### S6 — Close out

`bdtrack export` to regenerate `results/RESULTS.md`; check `proposal.tex` against this plan
(cross-cutting item 14); commit and push.

### Decisions this plan makes on the user's behalf, and how to reverse them

The user is asleep and asked for the study to be completed rather than stalled. Steps 8.1,
8.2 and 8.3 are judgement calls, not measurements. Each is therefore recorded **with its
alternative stated and the evidence that chose between them**, so reversing one means
changing a document, not re-running anything.

---

## Step 8.1 — Decide the claim from the outcomes `S`

The paper is written **after** the results decide what it says. Decision table:

| Outcome | Paper |
|---|---|
| H1 ✓, H2 ✓, H4 ✓ | First latent world model for protein engineering; planning beats the additive null on three held-out landscapes. Strongest version. |
| H1 ✓, H2 ✓, H4 ✗ | "Accurate latent dynamics, but planning gains are explained by additivity." A genuine contribution given the Visani and Wittmann critiques, and more useful to the field than a fourth paper claiming epistasis it cannot demonstrate. Lead with the benchmark. |
| H1 ✓, H2 ✗, H4 ✓ | Planning works; generative dynamics unnecessary. Simplifies the architecture — report it. |
| H1 ✗ | Do not write the paper. Return to Phase 2. |
| Step 1.1 rescope | Benchmark + negative-result paper, or pivot (8.3). |

In every branch, the **trajectory benchmark** (Contribution 2) stands on its own: the field
currently has no shared way to test whether planning helps, and supplying one is valuable
independent of who wins on it.

## Step 8.2 — Venue `S`

- [ ] Realistic first target: **MLCB / MLSB workshop** — fast feedback, correct audience, low cost
      of a negative result. Then a full conference submission (NeurIPS / ICML / ICLR) with the
      benchmark as the anchor contribution.
- [ ] **Be honest about the ceiling:** there is no wet-lab validation in this plan, so
      Nature-family venues are out of reach for this paper. Note it rather than discovering it
      at submission.
- [ ] Check the Cerebra / StructEvo / MULTI-evolve publication timeline before choosing — the
      competitive landscape moved substantially in the six months the proposal sat idle, and it
      will move again.

## Step 8.3 — Rescope options `S`

Decided in advance so a bad Phase-1 result produces a pivot rather than a stall:
- [ ] **(a)** Benchmark + negative result: the honest paper if epistasis headroom is small.
- [ ] **(b)** Pivot to the distribution/library formulation (RQ5) — answers Wittmann's cost
      critique directly and is arguably more practically valuable.
- [ ] **(c)** Pivot to MolDreamer or CellDreamer, where the dynamics are genuinely temporal and
      a world model has more to predict than a frozen encoder's response to a substitution.

## Step 8.4 — Reproducibility package `M`

- [ ] Code, configs, seeds, data manifests with hashes.
- [ ] `PREREGISTRATION.md` published alongside — this is what makes the thresholds credible.
- [ ] **Licence clearance before release.** ESM3/Cambrian weights and the Rocklin release may
      restrict redistribution; the open-source framework is Contribution 4, so this is not optional.
- [ ] Model card; `DATA_REGISTER.md`.

---

# Cross-cutting: things that are easy to forget

The checklist to re-read at the start of every phase.

| # | Item | Why it bites |
|---|---|---|
| 1 | **Leakage firewall + the two-instance rule** | GB1 is both training data and the benchmark. Nothing warns you. Every H4 number depends on this. |
| 2 | **Additive null on every epistasis claim** | The documented failure mode in this exact subfield. |
| 3 | **Model–null prediction correlation, not just scores** | A model can beat the null on score while being the null in disguise. |
| 4 | **Measurement floors / censoring** | ≥30% of GB1 doubles affected; HIS3 too. Corrupts epistasis estimates silently. |
| 5 | **Per-assay normalisation; never pool raw fitness** | ProteinGym values are not comparable across assays. |
| 6 | **≥3–5 seeds, variance reported** | ProteinJEPA's gains failed to replicate across seeds. |
| 7 | **Uncertainty calibration as a primary result** | The policy consumes it; uncalibrated is worse than absent. |
| 8 | **Licences before training, not before release** | Rocklin release, ESM3/Cambrian. Blocks Contribution 4 retroactively. |
| 9 | **Storage budget before every cache fill** | Per-residue latents scale with `L`. |
| 10 | **No biological claim from synthetic labels** | Collapses the project's credibility if violated once. |
| 11 | **Never label multi-mutants with FoldX/Rosetta-style tools** | Additive by construction — would teach additivity and make H4 vacuous. |
| 12 | **Pseudo-labels from other predictors are distillation** | Ceiling becomes the teacher's; valleys may be its artifacts. |
| 13 | **Decision log, maintained continuously** | The reason this revision was needed: six months later, the *why* behind each choice was gone. Log every non-obvious decision with its reason and date. |
| 14 | **Keep `proposal.tex` and this plan in sync** | The proposal is the spec; divergence means one of them is lying. |
| 15 | **Negative results are publishable here — if pre-registered** | `PREREGISTRATION.md` is what converts a disappointment into a contribution. |
| 16 | **Re-check the literature quarterly** | Six months of silence cost two of four original contributions. Set a recurring reminder. |
| 17 | **`1 − additive R²` is not a measure of epistasis** | Step 1.1: rank-correlated with exploitable epistasis at **ρ = −0.49**. Use the out-of-fold increment from order 1 to order 2, every time. |
| 18 | **Quote the reliability ceiling beside any non-additive figure** | TEV's own error bars cap every R² at 0.668. A third of its "epistasis" was read noise, and it was the registered primary landscape for a month. |
| 19 | **Price every baseline in oracle calls** | H4's B = 100 versus a registered greedy costing order 10³. Unfalsifiable in the *easy* direction until reconciled. |
| 20 | **Path accessibility ≠ greedy fails** | 26% of dimension-3 hypercubes admit no monotone shortest path and greedy solves 99% of them anyway. Report both or overstate the case for planning. |
| 22 | **Verify the wild type; never let it be inferred** | `Landscape` picks the modal residue per site unless told, which is arbitrary on a combinatorially complete landscape and was a **dead** variant on all three checked. Check `wild_type_source`. |
| 23 | **`frac_above_wild_type` above ~20% means the wild type is wrong** | 0.4–2.4% on verified landscapes, 34–97% on unresolved ones. It sat in the Step 0.2 audit for a month saying 45–57%. |
| 21 | **Check whether a landscape is nucleotide-level** | DHFR looked like the best landscape in the set and is near-additive as a protein. Synonymous averaging had removed ~16× of noise. |

---

# Critical path summary

```
0.1 code triage ─┐
0.2 data ────────┼─► 0.3 FIREWALL ─► 0.4 encoder ─► 0.5 EVAL+NULL ─► 0.6 PREREG
                 ┘                                        │
                                                          ▼
                              1.1 EPISTASIS AUDIT ◄── gate: is there headroom?
                              1.2 D1  1.3 D2  1.4 D4
                                                          │
                                                          ▼
                              2.1 reward ─► 2.2 H1 ◄── gate: beats additive null?
                              2.3 calibration
                                                          │
                                                          ▼
                              3.x World Model B ─► 3.2 collapse watch
                              4.x World Model A ─► 4.2 H2
                                                          │
                                                          ▼
                              5.x SLIP: does the planner work at all?
                                                          │
                                                          ▼
                              6.1 trust region ─► 6.2 H3 ─► 6.3 H4 ◄── the claim
                                                          │
                                                          ▼
                              7.x ablations + seeds ─► 8.x paper
```

**Three hard gates:** the firewall (0.3), the epistasis audit (1.1), and H1 (2.2).
Each can stop or redirect the project, and each is cheap relative to what it protects.
