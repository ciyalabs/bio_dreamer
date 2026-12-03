# Paper Preparation Plan — the equal-read benchmark paper

*(Filed as the MLCB 2027 plan. MLCB 2027 does not exist: MLCB and MLSB merged into MLBio,
and §3 now carries three dated venue options rather than one. The filename is kept so
links to it keep working.)*

## 0. Which paper this is

The results support **two papers with different ceilings**, and this plan is for the first
one only. Keeping them apart matters, because the second one's subject is a method that did
not work, and mixing them would weaken both.

| | **Paper 1 — this plan** | **Paper 2 — separate** |
|---|---|---|
| Subject | Equal-read re-pricing of published MLDE methods, and what benchmark composition hides | The latent world model, tested on its own terms and found not to pay |
| Depends on our own model? | **No.** Re-prices the published literature with standard model classes | Yes, entirely |
| Evidence | Phases 9 and 11 | Phases 10, 12, 13 |
| Venue | **MLCB 2027**, 8-page track, PMLR-eligible | ICLR 2027 workshop, or a section here |
| Why it carries | A methods contribution with 92 cells of evidence that stands whatever happens to our architecture | Publishable because it was pre-registered, not because it succeeded |

**The central claim of Paper 1** is in `results/claim.md` §A3.3 and should be lifted from
there rather than rewritten from memory. In one line: at equal oracle reads, charging
screening for the model's own cost of confirming its nominations, model-guided selection
beats random screening in 91 of 92 multi-mutant cells; what bounds the advantage is pool
size over budget, mutation-order composition, and model class, **not** the size of the
variable region and not the architecture.

- [ ] Confirm this split with a co-author before writing, since it is the one decision the
      rest of the plan depends on.
- [ ] Decide explicitly whether the world-model negative appears here as a short section or
      not at all. If it appears, it is evidence that architecture is not the lever, which is
      a claim this paper already makes on other grounds.

## Goal

Prepare a rigorous, concise, reproducible MLCB 2027 paper showing that the standard MLDE
evaluation protocol is mispriced, that correcting the pricing changes the ranking of
published methods, and that benchmark composition obscures the result four separate ways.
Every claim traces to a committed result file. **This paper proposes no new method**, and
the plan should not be written as though it does.

## 1. Establish the paper's scope

- [x] Write a one-paragraph statement of the problem and contribution. **Done —**
      `paper/mlbio2027/01_scope.md` §1.1.
- [x] State the research questions as questions the paper settles. **Done —** §1.2, six of
      them, each with its measured answer.
- [x] Specify what the paper does **not** claim. **Done —** §1.3, six items. Two of
      `claim.md` §1.5's entries were world-model claims and are dropped rather than carried,
      since they belong to the other paper and must not be cross-cited as support.
- [~] Position against the MLDE benchmarking literature and its critiques. **Started —**
      §1.4 lists the six entries to write up; none are read and verified yet, which is §2's
      job.
- [x] State the wet-lab ceiling as a scope boundary. **Done —** §1.3 item 1, flagged for
      the introduction rather than the conclusion.
- [x] Keep a running list of assumptions, limitations and unresolved questions. **Done —**
      §1.5, ten items, of which #5 is a must-fix before anything ships.

## 2. Build the literature and citation library

Unchanged from the original plan, and all of it still applies. Additions specific to this
paper:

- [ ] Identify the primary papers that must be cited: foundational methods, directly
      related work, datasets, benchmarks, and relevant critiques.
- [ ] For each paper record full bibliographic information, DOI or stable URL, BibTeX
      entry, and the specific claim or method it supports.
- [ ] Record where each citation belongs: introduction, related work, protocol,
      experimental setup, or discussion.
- [ ] Read the key papers closely enough to verify that the planned description of their
      contributions and limitations is accurate.
- [ ] Track conflicting findings and methodological differences rather than presenting the
      literature as unanimous.
- [ ] Maintain a reference manager library and one canonical `.bib` file.
- [ ] Verify every citation against the original publication before submission: authors,
      title, venue, year, pages, DOI.
- [ ] **Re-check the literature review in `PREREGISTRATION.md`** (cross-cutting item 16,
      discharged 2026-12-01). It already cost this project two of its four original
      contributions, so it is the first place to look for prior art that overlaps Paper 1.
- [ ] **Cite the methods being re-priced accurately and without disparagement.** The finding
      is that the published *protocol* leaves margin on the table, not that the methods are
      worse than claimed. That distinction is the difference between a contribution and an
      attack, and `claim.md` §A3.2 states it in the correct form.

**Citation-tracking fields**

| Paper | Main contribution | Relevant claim or method | Planned section | BibTeX verified |
|---|---|---|---|---|
| | | | | |

## 3. Venue and submission requirements

### Verified 2026-12-03 — two findings that change the venue plan

**1. There is no MLCB 2027. MLCB and MLSB have merged into MLBio.** `mlsb.io` now reads
"MLCB & MLSB ARE JOINING FORCES — Machine Learning in Computational Biology (MLCB) and
Machine Learning in Structural Biology (MLSB) are coming together as one meeting", with
"NEXT EDITION 2027". No dates, no call for papers and no format rules are published yet;
the site says these will be announced on the MLBio Google Group. `claim.md` Part 3 was
written before this and describes MLCB as a standalone venue, which is now wrong.

Consequences to carry into the paper plan:

- [ ] **Retarget the venue as MLBio 2027**, and treat every format detail below as the
      *previous* MLCB edition's rather than as this venue's rules.
- [ ] **Join the MLBio Google Group** and watch it, since that is the stated channel for the
      call. There is no deadline to work back from until it appears.
- [ ] Reconsider framing for a **merged MLCB + MLSB audience**. Half the room will be
      structural biology. A paper about oracle-read accounting in directed-evolution
      benchmarks needs its first page to land for people who do not already use
      precision@100.

**2. Dual submission forfeits PMLR eligibility.** The MLCB submit page states it plainly:
the workshop accepts papers "that are under review or have been recently published in a
conference or a journal", and "**Such submissions are not eligible for publication in
PMLR.**" `claim.md` Part 3 concluded the opposite, that taking an ICLR workshop slot "does
not spend the MLCB PMLR option". That reasoning does not hold. It is only safe because
Paper 1 and Paper 2 are *different papers*; routing any single paper through a workshop
first would cost it the archival track.

- [ ] **Do not have Paper 1 under peer review elsewhere while MLBio reviews it**, if the PMLR
      section is the goal. **Preprints are explicitly allowed** and carry no penalty at any
      of the venues below, so going public does not require waiting for anything.

### Venue alternatives, so the MLBio timeline is a choice and not a constraint

Every venue below treats a preprint on arXiv or bioRxiv as **not** prior publication, and
every one of them forbids *simultaneous* peer review elsewhere. So these are sequential
options, not exclusive ones, and a preprint is compatible with all of them.

| venue | deadline | length | **cost to publish** | blinding | where it lands | verified |
|---|---|---|---|---|---|---|
| **ISMB/ECCB 2027 Proceedings** | **14 Jan 2027, 11.59pm AoE. "No extension will be granted"** | 9 pp **inclusive of figures and references** | **$1,052, accepted papers only.** No submission fee, no deposit. Payment system opens 5 Apr 2027, due 6 May, both after decisions — so **nothing is paid unless the paper is accepted and there is nothing to refund on rejection.** Waiver route at `waiver@iscb.org` | **Not blind** | **_Bioinformatics_** (OUP), open access CC-BY, indexed by PMC, Medline and Web of Science. A journal article, not a workshop proceeding | `iscb.org/ismbeccb2027` 2026-12-03 |
| **TMLR** | **None — rolling, year-round** | flexible; over 12 pp gets a longer review clock | **Free.** No author charges; the site lists sponsors as its funding model | **Double blind** | Archival, continuous publication on acceptance, ~9 weeks to decision. **Now part of the NeurIPS/ICML/ICLR Journal-to-Conference Track** (announced 2025-10-21), so an accepted paper can also be certified for presentation at a major ML conference | `jmlr.org/tmlr` 2026-12-03 |
| **MLBio 2027** (merged MLCB + MLSB) | **Unknown — not published.** MLCB's last cycle was July submissions, November meeting | 8 pp excluding references | **Free.** PMLR charges nothing | MLCB 2026 was **single blind** | PMLR section, opt-in | `mlsb.io`, `mlcb.org/submit` 2026-12-03 |

- [ ] **Decide early whether the $1,052 is acceptable on acceptance**, because it is the only
      cost difference between the three and it is a real one. If it is not, TMLR is free,
      archival, and now carries a route to conference presentation, which was previously the
      main argument against it.
- [ ] **Note the blinding mismatch.** ISMB is not blind and MLCB was single blind, while TMLR
      is double blind. Preparing for the wrong one is wasted effort, and an un-anonymized
      submission to TMLR is a desk-reject risk.
- [ ] **Check whether TMLR is currently paused.** It has suspended new submissions over the
      winter holidays in past cycles (2 Dec to 5 Jan in 2025/26). Confirm before planning a
      December or early-January submission there.

**ISMB/ECCB is the strongest fit and the one that does not wait.** Its
*Macromolecular Sequence, Structure, and Function* area explicitly "includes protein
design", and its COSI list includes MLCSB. Publication in *Bioinformatics* is a better
outcome for this paper's audience than a PMLR workshop section. Specific requirements that
affect the writing, all from the 2027 call:

- [ ] **Structured abstract, max 250 words**, in exactly five subsections: Motivation,
      Results, Availability and Implementation, Contact, Supplementary Information.
- [ ] **A public code repository link is mandatory**, in the "Availability and
      Implementation" subsection, and the repo must be complete and documented enough for
      reviewers **at the submission deadline**. "Lack of code or reproducibility will be
      grounds for rejection." `RELEASE.md` is the head start; the repository still has to be
      made public and clean.
- [ ] **OUP _Bioinformatics_ template only**; font or spacing changes are grounds for
      automatic rejection. Overleaf template linked from the call.
- [ ] Alt text is required for every image.
- [ ] References alphabetical by surname, supplied as a `.bib` file, Oxford SCIMED style.
- [ ] Not double-blind, so no anonymization work.
- [ ] CRediT contributor roles required at submission.
- [ ] **Publication fee $1,052 USD**, due 6 May 2027, with a waiver route at
      `waiver@iscb.org` (name, institute address, 50-word justification).
- [ ] Highly ranked rejects may be offered transfer to *Bioinformatics Advances* with the
      reviews carried over. Authors may opt out at submission.

**The honest constraint on the 14 January route.** That is about six weeks from 2026-12-03.
The results are all in hand, which is most of the work, but the paper is not started, §2's
citation library is empty, the repository is not public, and three defects from §5 need
fixing first, one of which means regenerating committed result documents. Feasible, and
demanding. **TMLR is the no-deadline fallback if it slips**, and MLBio then becomes a
presentation venue rather than the archival target.

### The preprint, which is the thing that does not require waiting for anyone

Every venue above treats a recognized preprint as **not** prior publication. ISMB/ECCB's
call names arXiv, bioRxiv and PeerJ explicitly; TMLR's policy accepts overlap with
preprint servers because they are declared non-archival; MLCB allows "parallel submission to
the preprint servers". So the preprint is the move that establishes priority immediately,
costs nothing anywhere, and makes the choice of archival venue a separate and later
decision.

**Where to post.** This paper has two audiences and should reach both.

| server | why | category |
|---|---|---|
| **bioRxiv** — primary | The protein-engineering and MLDE audience reads it, and it is the server ISMB names first for this field | Bioinformatics |
| **arXiv** — cross-post | The ML methods audience, and the natural home for a benchmarking argument | `q-bio.QM` primary, cross-list `cs.LG` |

- [ ] Post to **bioRxiv first**, then arXiv. They are separate submissions; posting to both is
      permitted and common.
- [ ] **Check arXiv endorsement before relying on it.** A first-time submitter to `q-bio`
      may need an endorsement from an established author in that archive, which takes time
      to arrange. Find this out early rather than on the day.

**Which licence.** Choose **CC-BY**. ISMB/ECCB proceedings publish open access under CC-BY,
so matching it on the preprint avoids a licence conflict at acceptance. Avoid CC-BY-NC and
the "no reuse except as permitted" option, which can complicate a later CC-BY journal
version.

**When to post, and why the order matters here more than usual.** A preprint is permanent
and publicly versioned. A v2 that corrects a number is visible forever next to the v1 that
got it wrong.

- [ ] **Complete the §5 verification table before posting, not after.** This project has
      already produced two figures that existed in a committed document and in no result
      file, and an averaged read count printed beside per-budget columns in the tables that
      carry the paper's central argument. All three were found by checking values against
      backing files. Posting before that pass is finished converts a private error into a
      permanent public one.
- [ ] Post at or shortly before archival submission, not months earlier.
- [ ] Record the preprint DOI in the paper-tracking log and cite it consistently.

**Mechanics, once the draft is final.**

- [ ] bioRxiv: the submitting author must be an author; upload PDF plus metadata, pick the
      category and licence, expect roughly 48 hours of screening before it appears.
- [ ] arXiv: prepare a LaTeX source submission rather than a bare PDF where possible, since
      arXiv prefers source.
- [ ] Both assign a DOI or identifier. Use it everywhere the work is referenced from then on,
      including in the repository README.
- [ ] State in the preprint that the code is at the public repository, matching whatever the
      archival submission will claim.

### Format rules from the 2026 MLCB edition, to re-verify against the MLBio call

Read from `mlcb.org/submit` on 2026-12-03. That page still describes the **2026** cycle
(meeting 16–17 November 2026, now past), so these are a reasonable prior and nothing more:

- Two tracks: **8-page full papers** excluding references, eligible for oral or poster and
  for an opt-in **PMLR** section; and **2-page abstracts**, poster only, **not PMLR-eligible**.
  The full-paper track is the target.
- Formatting for 8-page papers: **11 pt font, 1 inch margins, single-column preferred.**
- **Over-length submissions are automatically rejected.**
- Appendices and supplementary material are allowed provided the main paper is
  self-contained and reviewers need not read the appendix.
- Preprint servers are allowed in parallel.
- **Reviewing was single blind, not double blind** — authors were explicitly *not* asked to
  anonymize. Do not spend effort on anonymization until the MLBio call confirms its policy.
- Only PMLR-opted full papers got an author response period.
- Submission was through Microsoft CMT.

- [ ] Re-verify every line above against the MLBio 2027 call once published. The merge is
      exactly the circumstance in which format and policy change.

- [ ] Find the official MLCB 2027 call for papers and author instructions.
- [ ] Confirm deadline, time zone, submission platform, and any abstract or registration
      deadlines.
- [ ] Confirm accepted paper categories and whether proceedings, extended abstracts and
      workshop papers have separate requirements.
- [ ] Download the official template and use it from the first draft.
- [ ] Check page limits, reference limits, appendix rules, and whether appendices count
      toward the limit.
- [ ] Check formatting: margins, font sizes, anonymization, figures, tables, supplementary
      files.
- [ ] Review policies on preprints, prior publication, dual submission, anonymity, ethics
      and generative-AI use.
- [ ] Check requirements for code, data and model availability.
- [ ] Recheck the official instructions before submission.

Do not rely on previous MLCB editions for requirements that may change in 2027. Treat the
official 2027 instructions as authoritative.

## 4. Audit the completed experiments

**The experiments are finished.** Nothing in this paper remains to be run, so the original
plan's "finalize the experimental plan" does not apply and has been replaced. The task is to
audit what was already run and disclose its status accurately. This section is where this
paper is most likely to be attacked, and it is cheap to get right.

### 4a. Pre-registration status, stated prominently

- [ ] **State plainly that Phases 9, 10 and 11 are not pre-registered.** The steps were
      written alongside the runs and some results were read before the phase was recorded.
      Phases 12 and 13 **are** pre-registered and the commit order is the evidence.
      `plan.yaml` carries this in each phase's `honesty:` field.
- [ ] Note that **Paper 1's evidence is mostly from Phases 9 and 11, the non-pre-registered
      ones.** This matters less here than it would for a negative result, because re-pricing
      published methods does not depend on prediction order, but it must be said rather
      than left for a reviewer to notice.
- [ ] State which claims *are* covered by the original Phase 1–8 pre-registration. Those are
      unchanged and are the strongest-provenance claims in the paper.

### 4b. Provenance and reproducibility caveats, disclosed not buried

- [ ] Report the dirty-tree count **correctly**, not at face value. The ledger shows 1,810
      runs with 417 flagged dirty, but before commit `9f5757b` a clean tree was recorded as
      dirty for every run. The real split is **334 runs with unreadable provenance** plus
      **83 genuinely dirty** and 1,393 clean. `RELEASE.md` §2.2 has the detail.
- [ ] Disclose that **Phases 9–13 are absent from the run ledger.** `tracking.db` stops at
      step 9.5. Those results' provenance is result JSON, the shard logs under
      `results/shard_logs/`, and commit order. Do not describe the ledger as the record of
      the whole project.
- [ ] Decide whether to re-run the headline numbers on a clean tree. For Paper 1 the
      headline cells are the Phase 11 crossover runs, and re-running them clean would remove
      this caveat from the paper's main table.

### 4c. The protocol itself is the contribution

- [ ] Write the equal-read accounting as a **named protocol with a precise definition**,
      because it is the paper's methodological core rather than a baseline detail. Every
      method gets the same budget of *distinct* oracle reads; a method whose nominations are
      unmeasured is charged 100 extra reads to deliver a protein; directed evolution is
      charged for every neighbour it evaluates.
- [ ] Give the concrete illustration that makes it land: honestly charged, **one directed
      evolution step on a four-site library over 20 residues is 76 reads**, so a baseline
      "given 100 evaluations" has taken one step and a bit.
- [ ] Carry forward standing rule 9 from `PREREGISTRATION.md`: every baseline reports its
      oracle cost in distinct evaluations, in the same currency as the method under test.
- [ ] Include the additive null on every epistasis claim, with its margin and the
      model–null correlation. This is standing rule 1 and is not optional.
- [ ] Report the dead fraction and reliability ceiling with any non-additive figure
      (standing rules 8 and 2).
- [ ] Confirm the leakage firewall and the two-instance rule are described, since GB1 is
      both training data and benchmark.

### 4d. Statistical reporting

- [ ] Report seeds, number of runs and uncertainty for every headline number. Standing rule
      2: no headline number from a single seed.
- [ ] Use **ratio of means, not mean of ratios.** This project already published a 4.5×
      figure that was a mean of ratios over two seeds, one with a 0.010 denominator; the
      honest number was 2.2×.
- [ ] Flag every small-denominator cell. `crossover_decomposition.md` already marks these
      with a dagger; keep that convention in the paper.
- [ ] Exclude exact ties from any sign test rather than counting them as losses.

## 5. Prepare results and paper assets

Create a dedicated directory for final paper assets, separate from raw experiment outputs.

**Claim-to-evidence map, to be filled in before any figure is drawn.** Every number in the
paper needs a row here. Starting set:

**Verification status: done 2026-12-03 for the Phase 11 numbers.** `crossover_real.md` was
regenerated from `scripts/crossover_real_report.py` and reproduces **every value
identically**; only row order inside tables changed, because the sort key has ties and the
sort is unstable. Fix that sort before submission so the table in the paper is byte-stable
against a re-run.

| Claim | Backing file | Verified |
|---|---|---|
| **227 of 246** (assay, pool, budget) cells favour the model, against the strictly honest screening denominator, p = 1e-46 | `results/crossover_real.md` | ✅ regenerated |
| **91 of 92** multi-mutant cells — 51/52 combinatorial (30/30 at pool 5,000 + 21/22 at pool 20,000) and 40/40 double (30/30 + 10/10) | `results/crossover_real.md` | ✅ regenerated, components reconcile exactly |
| 48 single-mutant assays, 266–1,368 positions, **129 of 144** cells | `results/crossover_real.md` | ✅ regenerated |
| The single multi-mutant loss locates the crossover at pool/budget ≈ 3.3 (HIS3, 20,000 pool, B = 6,144, 0.170 against 0.310, screening having measured 31% of the pool) | `results/crossover_real.md` | ✅ regenerated |

- [ ] **State the pool restriction wherever "91 of 92" appears.** That figure covers the
      multi-mutant tier **at pools 5,000 and 20,000 only**. Three combinatorial cells at
      larger pools are losses, two of them on the floor (one is 0.000 against 0.000, a tie
      scored as a loss) and one the real crossover defeat. `crossover_real.md` names all
      three; `claim.md` §A3.3 says "the 92 cells measured", which reads as a complete count
      and is the phrasing a reviewer will catch. **Lead with 227 of 246 as the headline sign
      test and give 91 of 92 as the multi-mutant breakdown with its pools named.**
| Adaptive rounds beat the one-shot protocol **4.9×** at identical total reads — GB1, B = 1,536, exact pairwise kernel: `active-16r` 0.710 against `mlde` 0.146, both at 772 reads | `results/mlde_baselines_kern.md` | ✅ 0.710/0.146 = 4.86 |
| The exact pairwise kernel **more than doubles** the additive one-hot ceiling, 0.710 against 0.320 | `_kern.md` (kernel2) + `_small.md` (onehot) | ✅ ratio 2.22× — note it spans **two files** |
| On TrpB4 the zero-shot prior with zero measurements beats every method given 96 **when they use additive one-hot** (0.100 against 0.072), but not with the pairwise kernel, where `ftmlde` reaches 0.174. Prior-beats-measurement reading **withdrawn** | `_small.md`, `_kern.md` | ✅ all three values |
| Honestly charged directed evolution reaches **0.9717** `pct` at B = 96 on GB1, against 0.9995+ for model-based methods | `results/mlde_baselines_small.md` | ⚠️ **was wrong in `claim.md`** — see below |
| What bounds the advantage: pool/budget, mutation order, model class — not variable-region size (−0.345 within the combinatorial tier, +0.024 among singles) | `results/crossover_decomposition.md` | ⏳ not yet re-verified |
| The metric ranks model classes backwards for design | `results/precision_translation.md`, `RESEARCH_PLAN.md` Step 9.2 | ⏳ not yet re-verified |

**⚠️ One unbacked figure found and corrected, 2026-12-03.** `claim.md` §A3.2 stated that
honestly charged directed evolution "reaches 0.931 `pct` at B = 96 on GB1". That number
appears in **no result file**. It is `best_true` — a raw fitness value, not a percentile — on
**TrpB4**, at budgets 384 and 1,536. The correct GB1 figure is **0.9717** over 5 seeds. Wrong
quantity, wrong landscape, wrong budget, and the claim still stands with the real number.
`claim.md` is corrected in place with the diagnosis recorded.

This is the **second** figure found in a committed document with no source in any result
file; the first was `PROJECT_REPORT.md`'s singles tier, dropped on 2026-12-02. Both were
caught by checking values against backing files, not by reading.

- [ ] **Verify the remaining two rows marked ⏳ before drafting.** Every number entering the
      paper gets a row here with a tick.
- [ ] **Name the exact cell for any ratio quoted as a range.** "One-hot beats embeddings
      3–6×" is a range over selected cells, and at least one cell is 2.58× (GB1
      `active-16r`, B = 1,536, 0.320 against 0.124). A range without its cells is the kind of
      claim that gets a paper desk-rejected in review. Quote one named comparison, or give
      the full table and the median.
- [x] ~~**Flag that the 0.710-against-0.320 comparison spans two result files.**~~
      **Resolved 2026-12-03.** The two sweeps share **90** (landscape, method, feature,
      budget, seed) cells with **zero** value mismatches, identical seeds 0–4 and identical
      budgets {96, 384, 1,536}. The shared `random-screen` and `directed-evolution` arms
      reproduce exactly across both files, which is what establishes one protocol. The
      comparison is legitimate and can be presented as a single table.

### ⚠️ The `reads` column in the re-pricing tables is an average, and must not ship

**Found 2026-12-03, and it matters more here than anywhere else because read accounting is
this paper's whole thesis.** `mlde_baselines_small.md` and `_kern.md` print a single `reads`
value per method row — 672 for `random-screen` and `directed-evolution`, 772 for every
model-based method — while the other columns in the same row are per-budget. Those numbers
are the **mean of the three budgets**: (96 + 384 + 1,536) / 3 = 672, and 672 + 100 = 772 for
methods charged the confirmation cost.

A reader looking at the `B=1536 p@100 = 0.710` cell and the `reads = 772` cell in the same
row will read 772 as the reads spent at that budget. The true figure is **1,636**. The JSON
has it right and carries both quantities per cell:

| field | meaning |
|---|---|
| `reads` | the budget actually spent measuring: 96, 384 or 1,536 |
| `reads_with_confirmation` | `reads` + 100 for methods whose nominations are unmeasured: 196, 484, 1,636. `random-screen` and `directed-evolution` are **not** charged the extra 100, because their nominations are already measured |

- [ ] **Report reads per budget, never averaged.** Either give a `reads` figure in every
      per-budget cell, or drop the column from the table and state the accounting rule in
      the caption. An averaged read count in a paper about read accounting is the single
      most quotable error a reviewer could find in this submission.
- [ ] **Show both columns.** `reads` and `reads_with_confirmation` are the quantities the
      argument turns on, and the gap between them *is* the contribution. Collapsing them
      into one number hides it.
- [ ] Fix `scripts/mlde_baselines*.py` reporting so the committed documents stop printing
      the average, then regenerate both files.

- [ ] Produce publication-quality tables for the main quantitative comparisons.
- [ ] Prepare a figure explaining the **equal-read protocol**, since the whole paper turns on
      a reader understanding it in one look. This is the paper's one essential figure.
- [ ] Prepare a figure for benchmark composition: the mutation-order census, and that 48 of
      68 usable assays are singles-only.
- [ ] Prepare the crossover plot as a function of pool size over budget.
- [ ] **Do not prepare an architecture or latent-transition schematic.** That belongs to
      Paper 2 and would misrepresent this paper as proposing a method.
- [ ] Prepare supplementary tables for per-assay detail.
- [ ] Include sample sizes and uncertainty wherever needed.
- [ ] Give every figure and table a message, readable labels, consistent terminology, and a
      caption that stands alone.
- [ ] **Check every value in the paper against the underlying result file**, mechanically
      where possible. This project has had eight bugs produce reported numbers, and one
      figure that existed in a committed report and in no backing file at all.
- [ ] Keep editable sources for plots and diagrams, not only exported images.
- [ ] Decide what goes in the appendix.

## 6. Write the paper

Write from the evidence and the central argument, not in the order the experiments ran.

Structure, adjusted for a paper with no proposed method:

1. **Abstract.** The mispricing, the corrected ranking, the composition finding, the scope.
2. **Introduction.** The problem, the gap, the questions this paper settles, the
   contributions, and the computational-only boundary.
3. **Related Work.** MLDE benchmarking and its critiques. Not world models, not RL.
4. **The equal-read protocol.** The definition, the accounting rules, the directed-evolution
   charge, and why the standard protocol differs. This replaces a Method section.
5. **Experimental Setup.** Assays, pools, budgets, model classes, splits, leakage
   safeguards, seeds, metrics.
6. **Results.** Organized by question: does the ranking change, what bounds the advantage,
   what does benchmark composition hide.
7. **Discussion.** What this establishes and what it does not.
8. **Limitations.** Computational only; the pre-registration split; the provenance caveats
   from §4b; no wet lab.
9. **Conclusion.** The supported contribution, nothing beyond it.
10. **Appendix.** Extended methods, per-assay results, implementation detail.

### Writing principles

All of the original principles stand. Two notes specific to this project:

- [ ] **Prose must be rewritten, not lifted.** `RESEARCH_PLAN.md`, `claim.md` and the result
      documents use em dashes and colons heavily, which the principle below forbids. Numbers
      and structure transfer; sentences do not.
- [ ] **Keep withdrawn claims visibly withdrawn.** Several conclusions in this project were
      published internally and then refuted. The paper should state current positions
      cleanly, and the appendix is the right place for anything that needs its history.

- Use a natural, concise academic tone that remains fully professional and respectful.
- Avoid formulaic or clichéd expressions, including "taught me", "not only ... but also",
  and "sits at the intersection".
- Avoid habitual rhetorical punctuation, including colons, semicolons, and em dashes. Use
  ordinary sentence structures instead.
- Prefer precise scientific language over promotional or exaggerated claims.
- Make the reasoning clear without spelling out every obvious connection.
- Distinguish demonstrated results from hypotheses, interpretations and future
  possibilities.
- Avoid implying biological or experimental validation when the evidence is computational.
- Use terminology consistently and define specialized terms at first use.
- Keep paragraphs focused on one point.
- Support claims with primary sources and cite contrary evidence when relevant.
- Do not use citations as decoration.

## 7. Check scientific rigor and reproducibility

- [ ] Verify every result can be regenerated from documented code, data, configurations and
      seeds, subject to data-access restrictions. `RELEASE.md` is the existing package.
- [ ] Confirm splits prevent leakage, including through homologous proteins, related
      variants and preprocessing.
- [ ] Check that baselines receive fair tuning and comparable information. For this paper
      that is the whole point, so it needs to be airtight: the re-priced methods must be
      given their best model class, not a weak one that flatters the conclusion. The TrpB4
      withdrawal happened for exactly this reason.
- [ ] Confirm metrics are computed consistently and uncertainty is reported.
- [ ] Check for unsupported causal claims, overgeneralization, and conclusions that exceed
      the experiments.
- [ ] Make clear which components are frozen, trainable, training-only, or used at
      inference.
- [ ] Ensure the protocol description is detailed enough to reproduce independently.
- [ ] Document code and data availability accurately. Do not promise release unless it is
      feasible and permitted.

## 8. Review, revise, and submit

- [ ] Check the title, abstract, introduction, results and conclusion tell the same story.
- [ ] Verify every stated contribution is supported by a result.
- [ ] Ask at least one technically knowledgeable reader to assess argument and design.
- [ ] Ask a separate reader to review clarity and organization.
- [ ] Check all citations, equations, figure references, table references, supplementary
      references.
- [ ] Run the template's compilation and formatting checks.
- [ ] Check the MLBio call's blinding policy. MLCB 2026 was **single blind** and asked
      authors *not* to anonymize, so do not assume double-blind effort is needed.
- [ ] Confirm submitted files open correctly and satisfy format requirements.
- [ ] Submit before the deadline and retain the confirmation.

## 9. Maintain a paper-tracking log

| Date | Decision or completed work | Evidence or reason | Follow-up |
|---|---|---|---|
| 2026-12-03 | Plan retargeted from the world model to the equal-read re-pricing | The world-model results are a negative and belong to Paper 2; Paper 1's evidence (Phases 9, 11) does not depend on our architecture at all | Confirm the split with a co-author |

At each milestone, update the research questions, experiment status, citation library,
figure list and unresolved issues. Treat this document as the living checklist.
