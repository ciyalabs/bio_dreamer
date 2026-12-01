# RELEASE.md — Step 8.4: licence clearance and the reproducibility package

Deliverable of **Step 8.4** in `RESEARCH_PLAN.md`, whose registered rationale is blunt:
*"Licence clearance is not optional — the open framework is Contribution 4."*

**Compiled 2026-12-01** against commit `68dd708`, `plan.yaml` sha `0c95b5b7dae2`.
Every licence below was read from the project's own register or from the upstream
repository today, not recalled. Where something could not be read, it says so.

---

# Part 1 — Licence clearance

## 1.1 The question that actually matters

`RESEARCH_PLAN.md` names two specific risks: *"ESM3/Cambrian weights and the Rocklin
release may restrict redistribution."* Both resolve, and neither resolves the way the plan
feared:

| registered risk | status | why |
|---|---|---|
| **ESM3 / Cambrian (ESM-C)** | **NOT IN THE DEPENDENCY PATH** | The default encoder is **SaProt 650M (MIT)**, chosen in Step 0.2 precisely because the alternative had a licence problem. `grep -rn "esm3\|esmc\|cambrian" scripts/ biodreamer/` returns **one docstring line** explaining why ESM-C was *not* used. No ESM-3 or ESM-C weight is downloaded, loaded, or shipped. |
| **Rocklin 2026 release** | **DECIDED AGAINST, not merely uncleared** | `DATA_REGISTER.md` records the reason it was dropped on the merits: its 1.8M figure counts distinct metagenomic domains measured once each, not mutants of a protein, so it gives breadth across domains rather than depth per domain. It is not acquired and not used. |

So the two named blockers are closed by *absence*, which is the cheapest possible
clearance and was not luck — it is Step 0.2 having done licences before training rather
than before release, which is cross-cutting item 8.

## 1.2 What this repository actually redistributes

```
git ls-files tools/ models/ data/raw/   →   (empty)
```

`tools/`, `models/` and `data/raw/` are **gitignored**. No third-party source code, no model
weights, and no raw upstream dataset is in this repository. What is tracked is:

| tracked | what it is | licence position |
|---|---|---|
| `biodreamer/`, `scripts/` (93), `tests/` (26), `server/`, `frontend/` | code written for this project | **MIT** — `LICENSE` is present at the repository root and `pyproject.toml` declares `license = {text = "MIT"}`. Checked, because an open framework with no `LICENSE` file is exactly the defect this project refused to accept in ProSST |
| `plan.yaml`, `PREREGISTRATION.md`, `DATA_REGISTER.md`, `RESEARCH_PLAN.md` | the registered plan and its ledger | MIT with the code |
| `results/*.{md,json}`, `data/processed/*.json` | measurements produced by this project | MIT with the code |
| `data/processed/mpnn_matrix.npz`, `mpnn_meta.json` | **ProteinMPNN output** — p(aa \| structure) per site | ProteinMPNN is **MIT** (`github.com/dauparas/ProteinMPNN`, read 2026-12-01). Model output under a permissive licence; redistributable with attribution |
| `data/processed/hypercubeme/out_*/hypercubes_*.txt` | **HypercubeME output** — enumerated genotype hypercubes | HypercubeME is **GPL-3.0** (`github.com/ivankovlab/HypercubeME`, read 2026-12-01). See §1.4 |
| `data/processed/gp_predictions_*.npz` | this project's own GP predictions | MIT with the code |

## 1.3 Third-party components invoked but never shipped

| component | role | licence | source read |
|---|---|---|---|
| **SaProt 650M** | default encoder, downloaded to gitignored `models/hf` at runtime | **MIT** | `DATA_REGISTER.md`; HF card + GitHub |
| **ESM-2 650M** | baseline encoder and diagnostics | **MIT** | `DATA_REGISTER.md` |
| **ProteinMPNN** | site-conditioned aa distributions for the structure kernel; **cloned at runtime** into gitignored `tools/ProteinMPNN` by `scripts/structure_score.py:57` | **MIT** | `github.com/dauparas/ProteinMPNN`, 2026-12-01 |
| **foldseek** | 3Di structure tokens, which SaProt's structure channel requires | **GPL-3.0** | `github.com/steineggerlab/foldseek`, 2026-12-01 |
| **HypercubeME** | genotype-hypercube enumeration | **GPL-3.0** | `github.com/ivankovlab/HypercubeME`, 2026-12-01 |
| **SLIP** | synthetic Potts landscapes (Phase 5) | **Apache-2.0** | `DATA_REGISTER.md` |
| **hmmer / MMseqs2** | MSA retrieval; **never installed** — Step 0.2 records the attempt was refused and needs a human with sudo | GPL-3.0 / MIT respectively | not used, so not cleared further |

**Kermut** — the composite kernel reproduced in `scripts/structure_kernel.py` and
`scripts/gp_reward.py` is **written from the paper's published equations** (eq. 1–2 and
eq. 4, Groth et al., NeurIPS 2024, arXiv `2407.00002`), not copied. `grep -rn kermut` finds
no vendored file, no pip dependency, and nothing in `site-packages`. The docstring's
reference to `kermut/kernels/_structure_kernel.py` is a path *inside the published
repository*, cited as the thing the derivation was checked against.
**Open item:** the repository URL could not be located today — two plausible URLs both
returned 404 and no search result named one. Since no Kermut code is redistributed, its
licence does not bind this release; the URL is still wanted for the citation. **A human
should confirm it before submission.**

## 1.4 The GPL-3.0 obligation, stated rather than hoped away

Two dependencies are GPL-3.0: **foldseek** and **HypercubeME**. The position taken here,
and the reason it is tenable:

1. **Neither is linked.** Both are invoked as separate programs — foldseek as a binary at
   `tools/foldseek`, HypercubeME over a file format that `scripts/to_hypercubeme.py` writes.
   Running a GPL program from an MIT program does not make the MIT program a derivative
   work.
2. **Neither is shipped.** `tools/` is gitignored; the foldseek tarball present locally
   (`tools/foldseek-linux-avx2.tar.gz`) is untracked and must stay that way.
3. **Their output is not a derivative work of them.** The tracked `hypercubes_*.txt` files
   are data the program emitted, which GPL-3.0 does not reach.
4. **Reproducers install them.** Documented in §2.4. This is a genuine friction cost of the
   package and is not disguised as anything else.

**If any future change links against either, the MIT licence on this repository becomes
unsustainable.** That is the one condition under which this clearance expires.

## 1.5 Deliberately excluded, and why

| excluded | reason |
|---|---|
| **ProSST-2048** | **No licence at all** — no `LICENSE` on HF, `NOASSERTION` on GitHub. `proposal.tex` §4.3 had named it the *default* encoder. Replaced with SaProt. This is the clearance that mattered most and it was made in Step 0.2, before training |
| **PhoQ** (Podgornaia & Laub 2015) | HTTP 403 behind an AAAS login; © AAAS, supplementary terms unclear. Dropped in favour of SSMuLA's TEV and TrpB4 |
| **HIS3 GitHub repo** | No `LICENSE` file, 3.5 GB. Replaced by ProteinGym's `HIS7_YEAST_Pokusaeva_2019` (MIT) |
| **Rocklin 2026** | See §1.1 |
| **ESM-3 / ESM-C** | See §1.1 |

## 1.6 Data licences (summary; full detail in `DATA_REGISTER.md`)

| licence | sources | redistribution |
|---|---|---|
| MIT | ProteinGym v1.3 (primary), SaProt, ESM-2, ProteinMPNN | yes |
| CC-BY-4.0 | SSMuLA, FLIP2, Tsuboyama, Wu 2016 | yes, with attribution |
| Apache-2.0 | SLIP | yes |
| GPL-3.0 | foldseek, HypercubeME (programs only) | not shipped; see §1.4 |
| none / unclear | ProSST, PhoQ, HIS3 repo | **excluded, not redistributed** |

**Clearance verdict: nothing in the release path blocks Contribution 4.** One open item
(Kermut's repository URL, for citation only) and one standing condition (§1.4's linking
clause).

---

# Part 2 — The reproducibility package

## 2.1 What is in it

| artifact | content |
|---|---|
| `plan.yaml` | the registered plan: **34 steps, 33 thresholds, 9 gates**, sha `0c95b5b7dae2` |
| `PREREGISTRATION.md` | the thresholds with their grounding — *this is what makes the thresholds credible*, and §1 of `results/claim.md` records that H1's grounding band was itself verified against its primary source on 2026-12-01 |
| `DATA_REGISTER.md` | per-source provenance, licence, content and what each source may and may not train |
| `RESEARCH_PLAN.md` | the plan with every verdict annotated in place, dated |
| `results/` | every generated report and its backing JSON |
| `data/processed/` | measurement artifacts and manifests (`d1_fold_manifest.json`, `encoding_log.json`, `censoring_audit.json`, …) |
| the tracker ledger | **466 runs**, each with provenance, timing, metrics, and failure state; `bdtrack export` regenerates `results/RESULTS.md` from it |
| `scripts/` (93), `tests/` (26) | **461 tests pass, 4 skipped** (`pytest`, 2026-12-01) |
| `docs/model_cards/protein_dreamer_world_model.md` | the model card, rewritten in this step to describe what was built rather than what was proposed |

## 2.2 Disclosures

A package that hides these is worth less than one that states them.

### The dirty-tree flag: most of it is unreadable, not known-dirty

`bdtrack status` reports **416 of 466 runs recorded from a dirty working tree**, and taken
at face value that is the largest caveat on the ledger. It should not be taken at face
value, and the reason is in this repository's own history.

Commit **`9f5757b` (2026-11-30 16:23 UTC), "Make the tracker's dirty-tree flag
falsifiable"**, fixed a defect its own docstring states plainly: a clean tree returns an
empty string from `git status --porcelain`, `collect()` read that empty answer as `None`,
and `None` was read as dirty — so **`git_dirty` was `True` for every run ever recorded and
the flag could not be used.** Split the ledger at that commit's timestamp:

| window | runs | clean | dirty | reading |
|---|---:|---:|---:|---|
| before 2026-11-30 16:23 UTC | 334 | **0** | **334** | **Unreadable.** Zero clean runs in 34 days is the bug's signature, not a working practice. The tree may have been clean or dirty for any of these; the metadata cannot say |
| after | 132 | 50 | 82 | The flag discriminates and can be used |

And the 82 post-fix dirty runs are almost entirely **this session's own doing**, not the
project's: **75** are the duplicate Step 1.1 runs the reproduction check created (see
below), 2 are the runs that recorded Step 8.4, 2 are Step 7.2 bookkeeping, and only **3** —
on Step 2.2 — are pre-existing project runs recorded from a genuinely dirty tree.

So the accurate statement is **not** "416 runs are not reproducible". It is: *334 runs have
unreliable provenance metadata, 3 pre-existing runs were recorded from a genuinely dirty
tree, and the rest of the dirty flags were generated by the audit itself.*

### Which headline numbers carry readable provenance, and which do not

This is the table that matters, because it is per-claim rather than per-run.

| step | the number it carries | runs | dirty | provenance |
|---|---|---:|---:|---|
| **2.5** | H1's passing configuration — **0.5741**, **0.9091** | 3 | **0** | **clean** |
| **7.1** | the ten required ablations | 11 | **0** | **clean** |
| **7.2** | 3 seeds on every headline | 6 | 1 | clean on 5 of 6 |
| **3.2** | the collapse gate, re-read at 3 seeds | 35 | 13 | **22 clean**, and the three-seed re-read is among them |
| **6.1 – 6.4** | **H3, H4, and the longer-horizon result — including `surrogate_exact`** | 76 | 76 | pre-fix, so the flag is unreadable — **but all four were re-run on the committed tree on 2026-12-01 and reproduce byte-identically.** See §2.3 |
| 0.x, 1.x, 2.1–2.4, 4.x, 5.x | groundwork, diagnostics, reward head, world models A/B, synthetic planner | 234 | 234 | pre-fix: unreadable |

**This was the single largest reproducibility defect in the package: the claim's central
diagnostic — Step 6.3's `surrogate_exact` ceiling — sat on runs whose tree state could not
be read.** It is now closed by measurement rather than by argument. All four Phase 6
scripts were re-run on the committed tree and every one produced a **byte-identical** file:
2,795 flattened keys across the four, zero differences, and `git status` reports no
modification at all. §2.3 has the table.

What that does and does not establish, stated precisely. It establishes that **the
committed code reproduces the committed numbers** — the step that matters for a reader who
wants to check the claim. It does **not** re-derive the chain back to raw data: the scripts
read committed intermediate artifacts (`data/processed/mpnn_matrix.npz`,
`data/processed/phase6_priors.npz`) that were themselves produced earlier under an
unreadable flag. Those artifacts are tracked and therefore hashed by git, so they are fixed
and checkable, but they are inputs to this reproduction rather than outputs of it.

One further wrinkle, left in deliberately because it illustrates the flag better than any
description: the two runs that record **this very step** were written before `RELEASE.md`
was committed, so they are themselves flagged dirty. The flag is working.

### 223 runs were recorded against an older `plan.yaml`

Thresholds were never edited — `PREREGISTRATION.md` records every plan revision with its
date and reason, and the revisions added steps and experiments rather than moving bars. But
a run recorded against an earlier plan hash was checked against that plan's text, so
re-reading it against sha `0c95b5b7dae2` is not automatic.

### Steps whose work exists but is logged elsewhere, versus steps genuinely never run

The tracker reports **17/34 steps complete**, and that number needs splitting, because the
two reasons behind it are not the same:

| step | tracker | reality |
|---|---|---|
| **3.1** Implement World Model B | 0 runs | **Built and trained.** `scripts/train_wm_b.py` exists and 31 variants plus 90 sweep cells ran through it; the runs are logged under **3.2's** experiment ids. A labelling gap |
| **2.1** `trainability_screen` | unrun (15 other runs logged) | labelling gap of the same kind |
| **2.3** `calibration_curves`, `risk_coverage` | unrun (2 other runs logged) | calibration **was** measured — Step 6.1 `go` records it as measured *before* the trust region |
| **2.2** 5 declared experiments | unrun | all five are measured and recorded under the `vs_additive_null` id, because one script produces them in one pass. Documented in `RESEARCH_PLAN.md` §2.2 |
| **3.3** One-step accuracy | 0 runs | **Run on 2026-11-29 over six assays.** Results in `results/world_model_B.md`; the plan records them in full. Ledger entries missing — a labelling gap |
| **3.4** Multi-step rollout accuracy | 0 runs | **Run, and recorded `GO` on its own criterion.** `results/rollout_B.md`; error does not compound over nine steps. Ledger entries missing — a labelling gap |

**A correction, because an earlier draft of this file got it backwards.** It listed 3.3 and
3.4 as *"genuinely never run — Step 3.2's gate failed and blocked Phase 3"*. That is wrong.
Both were run on 2026-11-29 with their results written into `RESEARCH_PLAN.md` and backed by
`results/world_model_B.md` and `results/rollout_B.md`; **3.4 is recorded `GO`**. So **every
one of Phase 3's four steps has work behind it, and all three apparent holes are labelling
gaps.** The tracker's "17/34 steps complete" understates what was done, and that is the
direction of error worth naming, because the opposite direction is the one that would
mislead a reader in this project's favour.

The labelling gaps are **left as they are, not papered over with runs that would only
relabel measurements already in the ledger.**

### 80 duplicate Step 1.1 runs, added by the reproduction check itself

`scripts/epistasis_audit.py` **does** write tracker runs, unlike the `phase6_*` scripts that
were checked first. Re-running it for §2.3's reproduction therefore added **80 runs** to
Step 1.1 (14 each of `additive_fit`, `greedy_reachability`, `pairwise_fit`, `rse_count`,
`stack_topk_headroom`, plus 10 `negative_control`), on top of its original 91. They are a
faithful re-execution — the JSON they produced differs from the committed one only in
`/timing_s/` fields — but in aggregate counts they are indistinguishable from independent
evidence, and they are not.

They are **left in the ledger rather than deleted.** Deleting rows from an append-only
research record to tidy a count is the kind of edit this whole package exists to make
unnecessary, and the same reasoning was applied to the two dirty-flagged runs that recorded
Step 8.4. Anyone reading Step 1.1's run count should read it as **91 original runs plus one
reproduction of them**, not 171 independent ones.

### Smaller items

- **`data/processed/mpnn_matrix.npz.bak`** is tracked. It is a stray backup of a tracked
  artifact and should not be in a release; flagged rather than removed, since removing it is
  not this step's business.
- **No wet-lab validation exists.** Stated in `results/claim.md` §1.5 and it bounds the venue
  (Step 8.2).
- **`foldseek`, `hmmer`, `mmseqs2` are not pip-installable** and Step 0.2 records that
  installing them was refused in-session and needs a human with sudo. `hmmer`/`mmseqs2` were
  never installed, so no result depends on them.
- **The repository is 287 MB packed**, mostly `data/processed/*.npz` prediction arrays and
  `blog/`+`frontend/` media. A release tarball should decide deliberately whether the
  frontend and blog assets belong in it.
- **Repeated variants** are flagged by the tracker on 1.2 and 1.3 (`struct_displacement` ×2,
  `backbone_sweep` ×5, `dim_sweep` ×6 and ×5, `displacement_vs_ddg` ×6). These are intended
  sweeps, not duplicates, and the flag is a counter rather than a defect.

## 2.3 Verification performed for this step

| check | result |
|---|---|
| `pytest` | **461 passed, 4 skipped** |
| every file cited in `results/claim.md` exists | 17/17 present |
| `git ls-files tools/ models/ data/raw/` | empty — nothing third-party redistributed |
| `LICENSE` present and MIT | yes |
| ESM-3/ESM-C/Cambrian in the dependency path | no — one docstring mention only |
| upstream licences re-read today | ProteinMPNN (MIT), foldseek (GPL-3.0), HypercubeME (GPL-3.0) |
| Kermut repository URL | **not located** — open item, citation only |

### End-to-end reproduction on the committed tree (2026-12-01)

Every CPU-side producer behind the claim was re-run from committed code at commit `83042ee`
and compared against the file in the repository, key by key.

| step | script | keys | result |
|---|---|---:|---|
| **1.1** headroom audit | `scripts/epistasis_audit.py` | 837 | **exact** — 50 differences, all under `/timing_s/`, none numeric |
| **5.2** real ruggedness | `scripts/phase5_real_ruggedness.py` | 387 | **exact** — 0 differences of any kind |
| **5.1/5.2** synthetic | `scripts/phase5_synthetic.py` | 303 | **reproduces to round-off** — max 3.3e-16 absolute, 1.1e-15 relative, ≈ 5 double eps |
| **6.1** trust region | `scripts/phase6_trust_region.py` | 507 | **byte-identical** |
| **6.2** H3 | `scripts/phase6_h3.py` | 706 | **byte-identical** |
| **6.3** H4 | `scripts/phase6_h4.py` | **887** | **byte-identical** |
| **6.4** longer horizon | `scripts/phase6_horizon.py` | 695 | **byte-identical** |
| | | **4,322** | |

Four of the seven came back byte-identical, so `git status` reported no modification at all —
the strongest form this check can take. The two numbers the claim quotes from Step 1.1 came
back unchanged to four decimals: `nonadditive_variance_fraction` max **0.9723** and
`greedy_optimum_hit_rate` min **0.0000**. The H4 re-run reprinted its headline unchanged:
`surrogate_exact` on TrpB4 at fitness **−0.018** and hit **+0.000**, on GB1 **+0.000** and
**+0.000**, with `correlation_with_additive` **+0.7868**.

**Both halves of the claim's bracket are therefore reproduced.** §1.3 of `results/claim.md`
rests on two measurements: that the planner works where the landscape is exact (Phase 5) and
that exact search inside the learned surrogate still fails (6.3). Both now reproduce from
committed code.

### What the reproduction covers, and what it does not

| provenance status | steps |
|---|---|
| **clean flag from the start** | 2.5 (H1's passing configuration), 7.1 (the ten ablations), 7.2, and 22 of 3.2's 35 runs including the three-seed re-read |
| **flag unreadable, closed by reproduction above** | 1.1, 5.1, 5.2, 6.1, 6.2, 6.3, 6.4 |
| **flag unreadable, not reproduced** | 0.x groundwork; 1.2–1.4 (diagnostics D1/D2/D4); 2.1–2.4 (reward-head training); 4.x (World Model A). These are **GPU training runs and one-off data acquisition**, not cheap to re-run, and no headline number in `results/claim.md` rests on them alone |

Two further limits, stated rather than left to be discovered. The reproduction re-derives
**committed code → committed numbers**, which is what a reader checking the claim needs; it
does **not** re-derive the chain back to raw data, because the scripts read committed
intermediate artifacts (`data/processed/mpnn_matrix.npz`, `data/processed/phase6_priors.npz`)
produced earlier under the unreadable flag. Those are tracked and hashed by git, so they are
fixed and checkable, but they are inputs to this reproduction rather than outputs of it.
And three measurement traps were hit while doing this and are recorded so the next person
does not re-hit them: **NaN compares unequal to itself**, so a naive diff claims five
differences in `phase6_horizon.json` where a NaN-aware one finds none; **`/runtime_s` is a
timing field** that a filter keyed on `timing_s` misses, and it alone accounted for a
spurious 57% relative difference; and the `phase6_*` scripts write no tracker runs of their
own (`record_phase6_tracking.py` does), so re-running them added nothing to the ledger.

## 2.4 Reproducing it

```bash
uv venv --python 3.12 .venv && uv pip install -e ".[ml,dev]"
# not pip-installable, needed for SaProt's structure channel and Phase 1:
#   foldseek   (GPL-3.0)  -> tools/foldseek
#   HypercubeME (GPL-3.0) -> clone; see DATA_REGISTER.md
pytest                                  # 461 pass
bdtrack status                          # the ledger, gates, and flags
bdtrack export                          # regenerates results/RESULTS.md
```

Data is not shipped. `DATA_REGISTER.md` carries the URL and licence for every source, and
`scripts/audit_landscapes.py` rebuilds the audits from them.
