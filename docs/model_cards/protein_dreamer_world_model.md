# Model Card: ProteinDreamer

**Rewritten 2026-12-01 as a deliverable of Step 8.4.** The previous version was a stub of
*"sections to write"* describing an architecture that was proposed and then not built — an
ESM-2 + GVP-GNN encoder with a diffusion dynamics model and a multi-task ΔΔG/Kd/kcat
decoder. This card describes what exists and what it measured, including where it failed.
Numbers are read from the committed record; each names its source.

> **Headline, stated first because the rest of the card qualifies it:** this is a **research
> artifact and benchmark**, not a protein design tool. Its central measured finding is that
> **the learned fitness surrogate — not the planner — is what bounds model-based protein
> design in this setting.** Do not use it to choose variants to synthesise.

---

## Model description

Three components, built in this order, with a gate between each.

### 1. Encoder (frozen)

| | |
|---|---|
| Backbone | **SaProt 650M** (`westlake-repl/SaProt_650M_AF2`, **MIT**), frozen throughout |
| Output | 1280-d, cached per-residue and mean-pooled |
| Structure channel | foldseek 3Di tokens. With structure unknown, SaProt's `#` placeholder is used at every residue, which is the documented way to run it sequence-only |
| Why not ProSST | ProSST-2048 scores higher on ProteinGym (0.507 vs 0.457) and has **no licence at all**. Step 0.2 chose the licensed model over the better one, before training. `DATA_REGISTER.md` |
| Cache | 1,449× speedup warm over cold; per-residue state is a disk-backed memmap, 26–52 GB per assay |

### 2. World Model B — deterministic latent dynamics (`scripts/train_wm_b.py`)

An adapter (two `Linear` layers with a GELU, `d_in` 1280 → `d_model` 256) over per-residue
latents, trained with four terms:

```
L = w(epoch) · ‖f(h_t, a) − sg[h_{t+1}]‖²     dynamics, ramped after warm-up
  + CE(position) + CE(amino acid)              inverse dynamics
  + reward MSE                                 gives the latent something to hold
  + λ · SIGReg(h)                              the only anti-collapse term
```

`sg` is a stop-gradient; no EMA target, per the registered design. The warm-up matters: the
dynamics loss's own target is produced by the adapter it is training, so the inverse and
reward heads are given time to shape the latent first.

**World Model A** (flow matching / DDPM over the same latents) was also built. It fails its
few-step fidelity precondition at **0.0385** against a registered bar of 0.95, so H2's
"B is sufficient" means only *"A is not better."* `bdtrack show 4.1`.

### 3. Reward model

| version | what it is | mean Spearman |
|---|---|---:|
| the trained head | 266k params, depth-aware, ranking loss | +0.409 |
| **ridge baseline** | `RidgeCV(pooled_embedding ++ mutation_count)` | **+0.390**, and it **wins on median** |
| additive null | one coefficient per substitution | +0.324 |
| **final: GP, Kermut eq. 4** | π·k_struct + (1−π)·k_seq; RBF on pooled embeddings; affine zero-shot prior mean (ProteinGym's published MSA-Transformer ensemble); ProteinMPNN site kernel over ESMFold structures | **+0.5741** |

The Kermut kernel is **written from the paper's equations** (arXiv `2407.00002`, eq. 1–2 and
4), not copied; `scripts/structure_kernel.py` records the derivation and two deliberate
deviations from the published setup.

---

## Intended use

**In scope.** Reproducing the pre-registered study; reusing the trajectory benchmark and its
leakage firewall; reusing the `surrogate_exact` diagnostic, which bounds any planner
operating inside a learned surrogate; as a negative-result baseline.

**Out of scope.** Choosing variants to synthesise; any biological or clinical claim; any
use that treats the latent dynamics as predictive. The model's own evaluation says it is not.

---

## Training data

| source | role | licence |
|---|---|---|
| **ProteinGym v1.3** — 217 assays, 2.47M mutants (72% multi-mutant) | primary corpus; 210 assays in the training split after the firewall | MIT |
| **SSMuLA** — TrpB4, TEV, GB1, ParD3, T7, DHFR | combinatorially complete landscapes for Phases 1, 5, 6 | CC-BY-4.0 |
| Tsuboyama mega-scale, FLIP2 | stability and fitness supplements | CC-BY-4.0 |
| SLIP | synthetic Potts landscapes (Phase 5) | Apache-2.0 |

**Leakage firewall, two instances.** `benchmark` and `planning` instances are kept
separate; GB1 is both training data and benchmark, and nothing warns you. **7 leaks found
and excluded, 3 of them unanticipated**; 23 firewall tests; **0 residual sequence-level
leaks** across the 210-assay training split. `bdtrack show 0.3`.

---

## Evaluation

All thresholds were registered in `PREREGISTRATION.md` **before any model existed** — 33
thresholds across 34 steps, 9 of them gates. **No threshold was edited at any point.**

### What passed

| | measured | bar |
|---|---:|---|
| Epistasis headroom exists (1.1) | nonadditive variance fraction up to **0.9723**; greedy optimum hit rate down to **0.00** | ≥ 0.15 / ≤ 0.8 |
| The planner works on synthetic landscapes (5.1, 5.2) | crosses reciprocal sign epistasis; 5/5 experiments | `go` |
| Completed GP pipeline, H1's four clauses (2.5) | **0.5741** mean ρ, **0.9091** of assays beat the null (10/11), +0.2503 over the null | ≥ 0.55, ≥ 0.70, > 0.05 |
| Kermut-sequence reproduced | **+0.631** against its published **+0.614** | — |
| Seeds (7.2) | 3 on every headline | ≥ 3 |

### What failed

| | measured | bar |
|---|---:|---|
| **H1 as a hypothesis (2.2)** | **re-scoped.** The whole 266k head buys **+0.019** over ridge+mutation-count and loses on median; 61% of its +0.409 was a mutation counter | ≥ 0.55 |
| **Latent collapse (3.2)** | latent effective rank **1.00–13.96** from inputs of **53.9–90.2**; `rank_preserved` mean **0.0684 ± 0.0158**; CAPSD pins at rank 1.00 with seed sd **0.0001** and σ growing 3.35 → **6.7e5** | ≥ 0.70 mean, ≥ 0.50 min |
| **World Model A (4.1)** | few-step fidelity **0.0385** | ≥ 0.95 |
| **H2 (4.2)** | candidate diversity ratio **1.031** | ≥ 1.1 |
| **H3 (6.2)** | calibration vs policy rank ρ **0.2443** | ≥ 0.50 |
| **H4 (6.3)** | both decisive margins **0.00** — *and so are `surrogate_exact`'s*, the enumeration ceiling that bounds any planner inside this surrogate | > 0.1, > 0.05 |
| **Longer horizon (6.4)** | **0 of 24** (dimension, budget) cells clear either bar, dimensions 4–9 | — |

### The one that could not be read at all

Step 6.3's depth-filtered TEV optimum `MDHS` is a **single mutant**, so the mandatory scan
every method pays for finds it and both decisive margins are identically 0.00 for
everything, including the baselines. **Unmeasurable, not failed** — and reported as such,
because reporting an unreadable threshold as a pass would be the defect this
pre-registration exists to prevent.

---

## Limitations and biases

1. **No wet-lab validation.** Nothing here is a biological claim.
2. **The world model's own contribution is +0.019.** H1's pass belongs to a GP with a
   published alignment prior; the project's learned representation is not what carries it.
3. **The configuration that clears H1 contains a component that failed its own registered
   threshold** — `structure_kernel_margin` measured +0.0209 against a > 0.05 bar.
4. **The latent collapse is deterministic across seeds**, so it is a property of this
   architecture at this scale rather than an unlucky run.
5. **`rank_preserved_vs_input` is a confounded metric.** Mean-pooling collapses its
   denominator 2.97× while raising its numerator 1.63×; pooled PHOT scores **1.2166**, above
   1.0. Both of this project's earlier single-assay readings of it were wrong, in opposite
   directions, and both are reported.
6. **Deviations from the setups being compared against:** ESMFold structures rather than
   ProteinGym's AlphaFold2 ones (native-sequence recovery 14.2%–49.3%); ProteinMPNN run with
   `--unconditional_probs_only` where Kermut averages ten decodes; one encoder only.
7. **Asymmetric oracle budget.** H4 is read at B = 100 while the registered greedy baseline
   costs order 10³ calls.
8. **Batch-size confound** in the pooled-versus-per-residue comparison: 512 against 24–128,
   forced by memory, not chosen.
9. **Assay-list mismatch** against published numbers; the offset is measured at 0.12–0.27
   and deliberately not applied, since 0.55 clears unadjusted.
10. **Data bias.** Small globular domains with DMS data; higher-order mutants are scarce;
    ≥30% of GB1 doubles sit at a measurement floor, and GB1 is 92% dead.
11. **334 of 382 recorded runs came from a dirty tree.** The headline numbers were re-read
    at 3 seeds on the committed tree; individual exploratory runs are not hash-reproducible.
    `RELEASE.md` §2.2.

---

## How to use it

There is no published checkpoint, and that is deliberate: §Limitations 2 and 4 say the
latent is not worth distributing. To reproduce the study, see `RELEASE.md` §2.4.

```bash
pytest                                       # 461 pass, 4 skipped
bdtrack status                               # gates, thresholds, flags
python -I scripts/train_wm_b.py --dry-run    # World Model B, no data needed
```

---

## Provenance

| | |
|---|---|
| Licence | **MIT** (`LICENSE`); third-party clearance in `RELEASE.md` Part 1 |
| Plan | `plan.yaml` sha `0c95b5b7dae2` — 34 steps, 33 thresholds, 9 gates |
| Pre-registration | `PREREGISTRATION.md`, with H1's grounding band verified against its primary source on 2026-12-01 |
| Data provenance | `DATA_REGISTER.md` |
| Full ledger | 382 runs; `bdtrack export` → `results/RESULTS.md` |
| The claim | `results/claim.md` |
