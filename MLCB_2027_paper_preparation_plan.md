# Paper Preparation Plan — the combined paper

**Venue: TMLR, decided 2026-12-03.** *(Filed under the MLCB 2027 filename so links keep
working. MLCB 2027 does not exist. MLCB and MLSB merged into MLBio, and §3 records ISMB/ECCB
and MLBio as the options not taken.)*

## 0. Which paper this is — ONE paper, decided 2026-12-03

**Superseded decision.** Earlier versions of this plan split the work into two papers, and
this plan was for the first one, the equal-read re-pricing of published MLDE methods. That
split is withdrawn. The two papers are now one, and the spine is the pre-registered
world-model negative rather than the re-pricing.

### Why the split was abandoned

The re-pricing paper lost four of its contributions to verification between 2026-12-01 and
2026-12-03, and the audit is recorded in `paper/mlbio2027/PRIOR_ART_ALERT.md`:

| original contribution | what happened |
|---|---|
| Equal-read accounting with a confirmation charge | Pre-empted by Li et al. 2025, same accounting, same lab as the protocol being re-priced |
| Adaptive rounds beat one-shot at matched totals | Pre-empted by their ALDE-versus-MLDE comparison |
| One-hot beats PLM embeddings | Pre-empted, and they hold a conditional we cannot state (it reverses below 1% active variants) |
| Pool-to-budget governs the advantage | Refuted by our own data. 24/26 wins below the claimed boundary against 73/76 above it |
| Library mutation-order composition governs the advantage | Refuted by our own data. PHOT has a higher mean order than HIS3 and wins, CAPSD shares its maximum order of 28 and wins, Q8WTC7 at order 43 wins |

What survived was a confirmation of Li et al. at larger scale, a descriptive benchmark census,
a weak pre-registered correlation, and a demoted metric observation. That is a benchmark
limitations section. It is not a paper's thesis.

The world-model results are the opposite case. They were pre-registered, 21 predictions were
committed before any result file existed, the mechanism behind the central cost is located
exactly rather than inferred, and two amendments were registered against the project's own
conclusion. A negative with a located mechanism is the rarer and more useful object.

### What the combined paper is

> A latent world model for protein fitness landscapes, tested on its own terms under
> pre-registered predictions and equal-read accounting, does not beat a one-hot additive
> ridge baseline on any registered test. The cost is located: the inverse-dynamics anchor's
> harm travels entirely through the encoder gradient, and cutting that gradient restores
> precision to numerically identical values in 10 of 10 cells while making the anchor's own
> held-out task learnable. Imagined rollouts deliver what they promise, 87 times cheaper
> policy training for 0.5 of a standard deviation in final fitness, but what imagination
> makes cheap is beaten by greedy hill-climbing on the reward model alone at lower cost. We
> then show that the benchmark and the metrics on which such a model is judged cannot see
> what it was built for.

The second half is load-bearing rather than padding, and that is the whole reason for
combining. A negative result's first objection is that the benchmark was too easy or the
baseline too strong by accident. §6 answers that objection with measurements: the baseline is
strong under honest accounting across 246 cells, 48 of 68 usable assays contain no epistasis
at all, no assay occupies the 5–9 mutation-order band, the reported rank metric orders model
classes oppositely to the design task in 17 of 68 assays, precision@100 against a whole-pool
target mechanically rewards brute-force measurement, and an additive null earns 26-fold lift
on a reciprocal-sign-epistasis metric without representing epistasis.

- [x] Decide the split. **Done 2026-12-03: one paper, world-model spine.**
- [ ] The re-pricing's four survivors appear in §6 only, as what the benchmark cannot show.
      They must not be presented as this paper's contributions.
- [ ] The two halves must not cross-cite as mutual support. §6 constrains how strongly §5's
      negative can be read, which is the opposite of support, and that is the point.

## Goal

Prepare a rigorous, concise, reproducible TMLR paper reporting a pre-registered negative
result about latent world models for protein design, with the mechanism of the central cost
located by intervention, and with an honest account of what the benchmark and metrics can and
cannot establish. Every claim traces to a committed result file. **This paper's central result
is that a proposed method does not work**, so prediction order and verification discipline
carry the argument and must be airtight.

## 1. Establish the paper's scope

- [x] Write a one-paragraph statement of the problem and contribution. **Rewritten
      2026-12-03 for the combined paper** — see §0 above. `paper/mlbio2027/01_scope.md` §1.1
      still carries the superseded re-pricing paragraph and must be updated or marked.
- [ ] **Rewrite `01_scope.md` §§1.1, 1.2, 1.2a and 1.4 for the combined paper.** They are all
      written against the re-pricing framing. §1.3 (what the paper does not claim) and §1.5
      (assumptions) survive with edits.
- [x] State the research questions as questions the paper settles. **Done** — the 21
      registered predictions are the questions, and `scripts/wm_phase13_report.py` prints
      each one's verdict.
- [ ] State what the paper does **not** claim, for the combined scope. New items needed: no
      claim that no world model can work, no claim about scale beyond d = 256, no claim that
      the auxiliary objectives are harmful in other domains.
- [ ] Position against **two** literatures now: model-based RL and latent world models, which
      is new and unread; and MLDE benchmarking, which §2 already covers.
- [x] State the wet-lab ceiling as a scope boundary. **Done** — `01_scope.md` §1.3 item 1.
- [ ] Keep a running list of assumptions, limitations and unresolved questions, updated for
      the combined scope.

### 1a. The claims, in the order the paper makes them

| # | claim | evidence | strength |
|---|---|---|---|
| 1 | No world-model arm beats `additive+count` on held-out mutation order by the project's own pre-registered margin | E1.1, E1.4 — 0 of 5 seeds at both step budgets | **Strong.** Registered, two step budgets, real misspecified landscape plus a correctly specified control |
| 2 | No world-model arm beats the additive null on reciprocal sign epistasis at a matched budget and matched distribution | E2.2, E2.7 | **Strong.** Registered, and E2.6/E2.7 were registered *against* E2.4's apparent pass |
| 3 | The anchor's harm travels entirely through the encoder gradient | E5.1, E5.3 — 10 of 10 cells numerically identical to `direct` | **Decisive.** An intervention, not a correlation |
| 4 | Letting the anchor reshape the encoder makes the anchor's own task unlearnable | `wm_detach.md`, residue accuracy 0.054 → 0.624 | **Measured, not registered.** Must be reported as a measurement |
| 5 | Both mechanisms this project proposed for the cost are ruled out | E3.1 fails (no collapse), E4.1 fails (length raises rollout fidelity) | **Strong.** Registered, and both failures are informative |
| 6 | Imagination is cheap and not worth buying | `wm_rl.md` — 87× cheaper, beaten by greedy search at lower cost | **Strong**, with the under-credited screening baseline disclosed |
| 7 | The verdict holds on a real protein | `wm_real.md` — anchor costs 0.32 global ρ on HIS3 | **Strong.** Larger effect than on the synthetic control |
| 8 | The baseline the model must beat is strong under honest accounting | 227/246 cells, p = 1e-46 | Confirmation of Li et al. at larger scale. **Context, not contribution** |
| 9 | 48 of 68 usable assays contain single mutants only, and none occupies the 5–9 order band | `crossover_real.md` | Descriptive, and verifiable by anyone |
| 10 | Rank correlation and precision@100 order model classes oppositely in 17 of 68 assays | `metric_inversion.md` | **Demoted.** A1 and A2 both FAILED. Report as a minority case with the failed predictions shown |
| 11 | precision@100 against a whole-pool target rewards brute-force measurement | `his3_diagnostic.md` §reconciliation | **Unregistered, post-hoc.** Report as an observation from a diagnostic, never as a finding |
| 12 | An additive null earns 26× lift on an RSE metric without representing epistasis | `wm_rse.md` E2.1 + E2.6 | Registered as a metric-readability check. Strong and underrated |
| 13 | Tail separation correlates +0.322 with the advantage | `tail_separation.md` B1–B3 all PASS | **Weak but registered.** 10% of variance, bar cleared by 0.022. Do not present as actionable |

- [ ] **Claims 11 and 13 are the two that a reviewer will press.** 11 is post-hoc and must be
      labelled as such in the text, not only in the appendix. 13 cleared its bar by 0.022 and
      must be reported with that margin visible.

## 2. Build the literature and citation library

**`paper/mlbio2027/02_citations.md` has 16 verified entries with zero stubs, and all 16 are
for the re-pricing paper.** The combined paper needs a second block that does not exist yet,
and this is the largest open item in the plan.

- [x] **DONE 2026-12-03. The world-model and model-based-RL block exists: 20 entries, all
      resolved against an authoritative index, all 22 PDFs in
      `paper/mlbio2027/pdfs/worldmodel/` for review.** Each paper was resolved *by title*
      against the arXiv API, so its author list and title are the API's. Venue, volume, pages
      and year come from the official PMLR BibTeX where the paper is in PMLR, from the
      OpenAlex record otherwise, and from the arXiv `journal_ref` where populated. Where two
      sources disagreed the entry's `annote` says which was taken and why.
- [x] **DONE. Each citation is tied to the objective it licenses, not to the general idea.**
      `varcov` is VICReg's two terms verbatim → `bardes2022vicreg`. `ema` at 0.996 is BYOL →
      `grill2020byol`. The detached target is SimSiam's stop-gradient → `chen2021simsiam`.
      `effective_rank` is the exponential of the entropy of the normalised singular-value
      spectrum → `garrido2023rankme`. `sig` is the Cramer-Wold distance
      (`knop2018cramerwold`) via LeJEPA's sketched isotropic-Gaussian regulariser
      (`balestriero2025lejepa`). `inv` is one-step inverse dynamics → `agrawal2016poke`,
      `pathak2017curiosity`, and `brandfonbrener2023inverse`, which is **the positive claim
      E5 contradicts** and is cited at the negative result rather than only in Related Work.
- [x] **DONE. Pokusaeva et al.'s author list replaced from the Crossref record** for
      10.1371/journal.pgen.1008079. **The one that was in the file was a fabrication**: 20
      names against the real 14, with Putintseva duplicated and eight invented. This is why
      the rule exists.
- [x] **DONE. Proceedings pages filled** — only two entries lacked them, not three.
      ProteinNPT 33529--33563 (NeurIPS 36) and Kermut 29514--29565 (NeurIPS 37), from
      OpenAlex, which independently reproduces ProteinGym's already-verified 64331--64379 and
      so agrees with the Curran numbering the peer-reviewed source used.
- [x] **DONE. Decided.** `notin2023proteinnpt` and `groth2024kermut` survive and are cited in
      Related Work. `lite2020uncovering` (ParD3) and `papkou2023rugged` (DHFR) are **not
      cited**: neither landscape appears in the draft and DHFR's nucleotide caveat makes it a
      liability to cite in passing. Both stay in the file, uncited, with the decision recorded
      in their `annote`. BibTeX emits only cited entries.
- [x] **DONE, and it found a defect that would have shipped.** Internal audit notes were in
      BibTeX `note` fields, which `plainnat` and most styles **print**. Thirteen entries would
      have shipped with "VERIFIED 2026-12-03", unresolved TODOs, and on one entry the sentence
      saying its own author list was probably wrong, all inside the reference list. Every
      internal note moved to `annote`; short honest `note = {Preprint, not peer reviewed.}`
      kept on the five genuine preprints. **Check the generated `.bbl`, not the `.bib`.**
- [x] **DONE. Two concurrent-work entries repaired and cited.** `cerebra2026epistasis` carried
      a DOI with the right suffix and the wrong prefix, resolving to 404 at doi.org and
      Crossref; the real one is 10.64898/2026.09.24.753701 and its eight authors are now in.
      `structevo2026` had the placeholder title "StructEvo" and no authors, and would have
      printed as a bare word; it is "Structure-aware Reinforcement Learning for Protein
      Directed Evolution", arXiv 2609.39048.
- [ ] **NOT CITED, deliberately, and this must stay a decision rather than drift.** Two
      sources could not be resolved against any authoritative index on 2026-12-03 and are
      therefore absent rather than written from memory: LeCun's *A Path Towards Autonomous
      Machine Intelligence* (OpenReview 2022), the origin of "JEPA" — `assran2023ijepa` and
      `balestriero2025lejepa` carry that citation instead; and Roy and Vetterli's *The
      effective rank* (EUSIPCO 2007) — `garrido2023rankme` carries it instead. If either is
      wanted, resolve it first.
- [ ] One TODO remains in the new block: the TMLR volume or article id for `lamb2023acstate`,
      which OpenAlex does not carry.
- [ ] Keep Li et al. 2025 cited as the source of the accounting, prominently. The combined
      paper uses their protocol and confirms their result, and must say so in the
      introduction rather than in related work.
- [ ] Keep Visani et al. described correctly. It is a reanalysis of one *Science* paper's
      epistasis claim using an additive null, **not** a critique of MLDE evaluation. The
      repository got this wrong for weeks. It is now the strongest external support for the
      additive-null discipline and for claim 12.
- [ ] Verify every citation against the original publication before submission: authors,
      title, venue, year, pages, DOI.

**Citation-tracking fields** — the world-model block, to be filled as each paper is read.

| Paper | Main contribution | Which arm or claim it licenses | Verified |
|---|---|---|---|
| **ha2018worldmodels** — NeurIPS 2018 | A learned environment model stands in for the environment | The premise the paper tests, cited in the Introduction | ✅ arXiv API + OpenAlex |
| **hafner2019planet** — ICML 2019, PMLR 97:2555–2565 | Latent dynamics learned for planning | The `dyn` arm's lineage | ✅ official PMLR BibTeX |
| **hafner2020dreamer** — ICLR 2020 | Policy trained on imagined latent trajectories | §5.5's imagination accounting prices exactly this | ✅ arXiv API + OpenAlex |
| **hafner2023dreamerv3** — *Nature* 640(8059):647–653, 2025 | Current latent world-model practice | Related Work. **Journal title differs from the preprint's** | ✅ OpenAlex, DOI 10.1038/s41586-025-08744-2 |
| **assran2023ijepa** — CVPR 2023, 15619–15629 | Joint-embedding prediction, no decoder, target branch gets no gradient | The `dyn` arm *is* this, and its detached target | ✅ OpenAlex, DOI 10.1109/CVPR52729.2023.01499 |
| **grill2020byol** — NeurIPS 33, 2020 | EMA target encoder | **The `ema` arm of E3, verbatim, at 0.996** | ✅ arXiv API + OpenAlex |
| **chen2021simsiam** — CVPR 2021, 15745–15753 | A stop-gradient alone prevents collapse | **The `sg` arm, and the claim E3 tests** | ✅ OpenAlex, DOI 10.1109/CVPR46437.2021.01549 |
| **bardes2022vicreg** — ICLR 2022 | Variance + covariance regularisation | **THE EXACT SOURCE of the `varcov` arm**, both terms | ✅ arXiv API + OpenAlex |
| **zbontar2021barlow** — ICML 2021, PMLR 139:12310–12320 | Decorrelation against collapse | Context for E3's menu; no arm implements it | ✅ official PMLR record |
| **jing2022dimensional** — ICLR 2022 | Dimensional collapse characterised | Why E3 measures rank and why it refused to *select* on it | ✅ arXiv `journal_ref` + OpenAlex |
| **balestriero2025lejepa** — arXiv 2511.08544, **preprint** | SIGReg: isotropy by sketched random projections | **Source of the name the `sig` arm takes.** Our version matches only two moments, not the characteristic-function test — stated in §3 and Limitations | ✅ arXiv API; preprint, flagged |
| **knop2018cramerwold** — JMLR 21(164):1–28, 2020 | The Cramer-Wold distance | The construction `wm_thesis.py:sigreg` names in its docstring | ✅ arXiv `journal_ref` + OpenAlex |
| **garrido2023rankme** — ICML 2023, PMLR 202:10929–10974 | Rank of a representation as a diagnostic | **`effective_rank` is this quantity exactly** | ✅ official PMLR BibTeX |
| **agrawal2016poke** — NeurIPS 29, 5092–5100 | Inverse dynamics as a representation objective | The earliest precedent for the `inv` arm | ✅ arXiv `journal_ref` + OpenAlex |
| **pathak2017curiosity** — ICML 2017, PMLR 70:2778–2787 | Feature space learned by inverse dynamics keeps what the agent affects | **The strongest precedent for `inv`.** NB: OpenAlex merges a 2-page CVPRW abstract and reports 488–489; PMLR is right | ✅ official PMLR BibTeX |
| **brandfonbrener2023inverse** — NeurIPS 36, 66953–66978 | Inverse-dynamics pretraining learns *good* representations | **THE CLAIM §5.3 CONTRADICTS.** Cited at the negative result, not only in Related Work | ✅ OpenAlex, DOI 10.52202/075280-2925 |
| **lamb2023acstate** — TMLR 2023 | *Multi-step* inverse models recover control-endogenous state; one-step need not | Our `inv` is one-step, so this marks the untested variant → **Limitations** | ⚠️ venue verified; TMLR volume/article id still TODO |
| **chua2018pets** — NeurIPS 31, 4754–4765 | Planning with learned dynamics is sample-efficient | The claim §5.5 puts a read price on | ✅ OpenAlex |
| **schrittwieser2020muzero** — *Nature* 588(7839):604–609 | A latent model trained for value equivalence need not be accurate | The standard §5.5 holds the dynamics model to | ✅ arXiv DOI + OpenAlex agree |
| **janner2019mbpo** — NeurIPS 32, 12498–12509 | Short rollouts from real states are when imagination pays | Directly relevant to §5.5, and to E4's rising-with-horizon fidelity | ✅ OpenAlex |
| **structevo2026** — arXiv 2609.39048, **preprint** | Structure-aware RL for directed evolution | Closest concurrent work; Related Work | ✅ arXiv abs metadata (API `id_list` returns empty) |
| **cerebra2026epistasis** — bioRxiv, **preprint** | Composable epistasis-aware mutation atlas | Concurrent work; Related Work | ✅ Crossref, **DOI corrected** to 10.64898/2026.09.24.753701 |

## 3. Venue and submission requirements

### ✅ VENUE DECIDED 2026-12-03 — TMLR

**Target: Transactions on Machine Learning Research.** Rolling submission with no deadline,
free, archival, CC BY 4.0, reviewed openly on OpenReview, and since October 2025 part of the
NeurIPS/ICML/ICLR Journal-to-Conference Track, so an accepted paper can additionally be
certified for conference presentation.

**The venue fit is better for the combined paper than it was for the re-pricing.** TMLR
accepts on two questions, and both improve:

1. **"Are the claims supported by accurate and convincing evidence?"** A pre-registered
   negative whose predictions were committed before any result existed is the easiest kind of
   claim to support, because the registration bounds what can be claimed. The 8 failed
   predictions of 21 are evidence of the discipline rather than against it, provided each
   failure's registered reading is reported.
2. **"Would some individuals be interested, and does the paper communicate clearly?"** TMLR
   explicitly refuses to reject for lack of novelty, significance or impact. A negative
   result is the case this criterion exists for. TMLR's own worked example of acceptable work
   is "a proper reproducibility report that systematically studies the robustness or
   generalizability of a published method and lays out actionable lessons".

- [ ] Write the introduction against the word **"interest"**, not "significance" or
      "novelty". State plainly what a reader learns and who learns it.

#### Venue alternatives, recorded as the options not taken

| venue | deadline | length | cost | blinding | where it lands | verified |
|---|---|---|---|---|---|---|
| **ISMB/ECCB 2027 Proceedings** | 14 Jan 2027, 11.59pm AoE, no extension | 9 pp inclusive of figures and references | **$1,052, accepted papers only.** Payment opens 5 Apr 2027, after decisions, so nothing is paid on rejection and there is nothing to refund. Waiver route at `waiver@iscb.org` | Not blind | *Bioinformatics* (OUP), CC-BY, PMC/Medline/WoS indexed | `iscb.org/ismbeccb2027` 2026-12-03 |
| **TMLR** | None, rolling | flexible, over 12 pp gets a longer review clock | Free | Double blind | Archival, continuous publication, ~9 weeks to decision | `jmlr.org/tmlr` 2026-12-03 |
| **MLBio 2027** (merged MLCB + MLSB) | Unknown, not published | 8 pp excluding references | Free | MLCB 2026 was single blind | PMLR section, opt-in | `mlsb.io`, `mlcb.org/submit` 2026-12-03 |

**Dual submission forfeits PMLR eligibility** at MLBio, and the combined paper is now a single
paper, so the earlier reasoning that "the two papers are different papers" no longer provides
cover. One paper, one venue at a time.

#### TMLR submission requirements, read from the author guide 2026-12-03

| requirement | detail |
|---|---|
| **Blinding** | **Double blind. The submission *and all supplementary material* must be anonymized.** |
| Length | **No page limit.** Any length "justified by its content". Unusual length invites review delays |
| Template | **TMLR LaTeX stylefile and template**, PDF only |
| Appendix | Allowed, after the references. Reviewers read it at their discretion |
| Supplementary | **Up to 100 MB, PDF or ZIP only**, anonymized, author-created. Encouraged for reproducibility |
| Licence | **CC BY 4.0** from submission through publication, authors retain copyright |
| Preprints | Allowed at any time, anonymous or named, but the PDF must not link to a named version |
| Profiles | Every author needs a complete and active OpenReview profile |
| Also required | Suggested action editors, plus reporting on human subjects/IRB, funding, competing interests |
| Broader impact | Required only if the work carries significant risk of harm. Record the judgement either way |

- [ ] **Code ships as an anonymized supplementary ZIP, not a named repository link.** 100 MB
      covers the scripts, the result JSON and the shard logs. Strip author and institution
      names, remote URLs and anything identifying.
- [ ] **No page limit means the registration table goes in whole.** All 21 predictions with
      their registered failure readings, plus the 68-assay tables, belong in the appendix in
      full. For a paper whose argument rests on what was predicted in advance, showing every
      prediction is better than summarising them.
- [ ] **The holiday submission pause is UNRESOLVED and today sits inside the historical
      window.** Checked `jmlr.org/tmlr/` and the author guide on 2026-12-03. TMLR announced a
      pause from **2 Dec to 5 Jan in 2024 and again in 2025**, both announced in late
      November, but **no notice for 2026/27 appears** and the fetched homepage's newest item
      is from January 2026, so the copy read may predate a late-November 2026 announcement.
      Two years is a pattern, not a stated policy, and it is not being treated as one.
      **Check `jmlr.org/tmlr/news/` or the OpenReview venue page before relying on a
      submission date**, or ask tmlr-editors@jmlr.org. This does not block drafting.
- [ ] **Anonymize before posting any preprint under your own name.** Post whenever you like,
      but the TMLR PDF must not link to a version carrying your names. No arXiv link, no
      named repo URL, no acknowledgements in the submitted PDF.

### The preprint

| server | why | category |
|---|---|---|
| **arXiv** — primary for this paper | The combined paper's spine is a machine-learning negative result, so the ML audience is the primary one. This is a change from the re-pricing plan, which led with bioRxiv | `cs.LG` primary, cross-list `q-bio.QM` |
| **bioRxiv** — cross-post | The protein-engineering audience reads §6 | Bioinformatics |

- [ ] **Check arXiv endorsement before relying on it.** A first-time submitter to a `cs.LG`
      or `q-bio` archive may need an endorsement from an established author, which takes time
      to arrange. Find this out early rather than on the day.
- [ ] Choose **CC-BY** on the preprint to match TMLR.
- [ ] **Complete the §5 verification table before posting, not after.** A preprint is
      permanent and publicly versioned, and a v2 that corrects a number sits beside the v1
      that got it wrong forever. This project has produced two figures that existed in a
      committed document and in no result file, an averaged read count in the tables carrying
      its central argument, and eight version-mixed shards inflating a headline threefold.
      All were caught by checking values against backing files, none by reading.
- [ ] Record the preprint DOI in §9 and cite it consistently.

## 4. Audit the completed experiments

**The experiments are finished.** Nothing in this paper remains to be run. The task is to
audit what was run and disclose its status accurately.

### 4a. Pre-registration status — much stronger for the combined paper

This is the section the retargeting improves most. The re-pricing paper had to disclose that
its evidence was **not** pre-registered. The combined paper's spine **is**.

- [ ] **State the split precisely, by phase.** Phases 12 and 13 supply §5 and are
      pre-registered, with predictions committed before any result file existed and
      `git log --diff-filter=A` available as proof. Phases 9 and 11 supply §6 and are **not**
      pre-registered. Phases 1–8 carry the original registration. `plan.yaml`'s `honesty:`
      field records this per phase and the paper must agree with it.
- [ ] **Report all 21 predictions, including the 8 failures**, with each failure's registered
      reading. A registration reported selectively is worse than none.
- [ ] **Label E4.2 vacuous in the paper, not only in the reporter.** It compares the size of a
      fall, the quantity rose under both arms, and the arithmetic resolves only because a rise
      registers as a negative fall. The reporter already prints `[VACUOUS]`.
- [ ] **Disclose the E2.4 reversal in full.** E2.4's threshold was crossed, which would have
      been the one registered result favouring the world model. E2.6 and E2.7 were then
      registered *to test that crossing* and showed it came from the additive baseline
      degrading on out-of-distribution data, not from any arm improving. Every arm's recall
      fell when uniform random sequences were added. This is the strongest single piece of
      evidence that the registration was run honestly, and it belongs in the main text.
- [ ] **Disclose the H1 threshold defect.** The HIS3 diagnostic registered a threshold against
      a held-out-set chance baseline while the study scores against a whole-pool target. Both
      statements it conflates are true, and the registered failure reading ("the model does
      not learn HIS3 at all") is refuted by the data, since HIS3's global ρ is +0.802. Recorded
      as a defect in the registration, not as a finding.
- [ ] **Do not claim pre-registration for §6.** Including by implication through phrases like
      "as predicted". E-A, E-B and E-C *are* registered (Amendment 2026-12-03 (b)); the
      Phase 9 and 11 material they query is not.

### 4b. Provenance and reproducibility, disclosed not buried

- [ ] Report the dirty-tree count **correctly**. The ledger shows 1,810 runs with 417 flagged
      dirty, but before commit `9f5757b` a clean tree was recorded as dirty for every run.
      The real split is **334 runs with unreadable provenance**, **83 genuinely dirty**, and
      1,393 clean. `RELEASE.md` §2.2 has the detail.
- [ ] Disclose that **Phases 9–13 are absent from the run ledger.** `tracking.db` stops at
      step 9.5. Those results' provenance is result JSON, the shard logs under
      `results/shard_logs/`, and commit order. Do not describe the ledger as the project's
      record.
- [x] ~~Decide whether to re-run the headline numbers on a clean tree.~~ **Done 2026-12-03,
      and it found a real defect.** E-C's registered reproduction check failed on 28 of 312
      shared cells. Eight shards predated the `random-screen-fair` method, and because
      `run_methods` consumes one RNG sequentially across methods, adding a method shifted the
      stream for every method after it. Those shards are a different experiment despite
      identical keys. They are quarantined in `results/stale_shards_2026-12-03/` with a
      README, outside every report's glob, and replaced by re-runs on the current code.
      **One headline number moved: the matched-pool gap was 40× and is 14×.** It is now
      computed by the reporting script rather than hardcoded.

### 4c. The protocol and the system under test

- [ ] Describe the **system under test** precisely enough to reproduce. Two-layer transformer
      encoder, 4 heads, width d ∈ {32, 64, 128, 256}, mean-pooled reward head, action
      embedding over (position, residue), a latent dynamics head predicting the next latent
      from the pooled current latent and the action, an inverse-dynamics head predicting the
      action from a pair of pooled latents, and a Cramer-Wold isotropy penalty on residue
      embeddings. `scripts/wm_thesis.py` is the reference implementation and the paper's
      description must match it line for line.
- [ ] **State why the encoder must be a transformer**, since it is a design constraint and not
      a preference. With a per-residue lookup table the next latent is the current one with a
      single row swapped, so dynamics prediction is trivial and the anchor has nothing to
      learn, and the test would pass vacuously. This is in `wm_objectives.md` and must survive
      into the paper.
- [ ] Write the equal-read accounting as a named protocol with a precise definition, **citing
      Li et al. as its source**. Every method gets the same budget of distinct oracle reads. A
      method whose nominations are unmeasured is charged 100 extra reads to deliver a protein.
      Directed evolution is charged for every neighbour it evaluates.
- [ ] Give the illustration that makes it land. Honestly charged, **one directed-evolution
      step on a four-site library over 20 residues is 76 reads**, so a baseline "given 100
      evaluations" has taken one step and a bit.
- [ ] **State the cost accounting for the actor comparison separately.** `wm_rl.md` counts in
      encoder-sequence-equivalents from module parameter shapes, which is a different currency
      from oracle reads and must not be conflated with it in the same table.
- [ ] Include the additive null on every epistasis claim, with its margin and the model–null
      correlation. Standing rule 1, not optional.
- [ ] Report the dead fraction and reliability ceiling with any non-additive figure (standing
      rules 8 and 2).
- [ ] Confirm the leakage firewall and the two-instance rule are described, since GB1 is both
      training data and benchmark.

### 4d. Statistical reporting

- [ ] Report seeds, run counts and uncertainty for every headline number. Standing rule 2: no
      headline number from a single seed.
- [ ] **Ratio of means, not mean of ratios.** This project published a 4.5× figure that was a
      mean of ratios over two seeds, one with a 0.010 denominator. The honest number was 2.2×.
- [ ] **Report ratios as win rates over all matched cells plus a median**, not as ranges. The
      "3–6×" embedding comparison became "21 of 24 cells, median 2.5×" under this rule.
- [ ] Flag every small-denominator cell. `crossover_real.md` marks them with a dagger. Keep
      the convention.
- [ ] Exclude exact ties from any sign test rather than counting them as losses, **or** state
      that they are counted as losses and that this is conservative. The 246-cell test counts
      a 0.000 against 0.000 cell as a loss, and §6 must say so.
- [ ] **Report the `wm_rl.md` under-crediting explicitly.** Random screening is entitled to as
      many reads as the actors spent on training (~206,321 encoder-equivalents) but the
      reference sample holds only 20,000 variants, so its draw count is capped by the sample
      in 6 of 6 cells. Its number can only improve, and it already beats the imagined actor.
      Disclosing this strengthens the conclusion rather than weakening it.

## 5. Prepare results and paper assets

**Claim-to-evidence map. Every number in the paper needs a row here.**

### 5a. The world-model spine — §5 of the paper

| Claim | Backing file | Verified |
|---|---|---|
| 21 registered predictions, 13 pass and 8 fail | `scripts/wm_phase13_report.py` output | ✅ regenerated 2026-12-03 |
| E1: no arm beats `additive+count` by > +0.019 on held-out order ≥ 3 in 0 of 5 seeds. HIS3 `additive+count` +0.509, best arm `sig0.1` +0.437 | `results/wm_order.md` | ✅ |
| E1.4: the negative survives at 6,400 matched optimiser steps, 0 of 5 seeds, d = 128 as declared | `results/wm_order.md` addendum | ✅ |
| E1.2 FAIL: rollout error rises with order, 0.729 at order 3 to 1.118 at orders 9–28 | `results/wm_order.md` | ✅ |
| E2: additive RSE recall 0.238 at lift 28.96, best arm `sig0.1` 0.127 at lift 14.00 | `results/wm_rse.md` | ✅ |
| E2.7: at 4,000 local reads, 0 of 5 seeds clear the margin. Additive 0.211, best arm 0.207 | `results/wm_rse.md` second addendum | ✅ |
| E2.4 crossed its bar at 4,000 uniform reads, and E2.6 shows every arm's recall *fell*, additive by 0.208 | `results/wm_rse.md` both addenda | ✅ |
| **E5: `inv-detach` and `inv-pp-detach` are numerically identical to `direct` in 10 of 10 cells**, both at 0.114 against `inv` 0.065 and `inv-pp` 0.077 | `results/wm_detach.md` | ✅ |
| E5 unregistered: cutting the gradient raises the anchor's own held-out residue accuracy from 0.054 to 0.624, chance 0.050, in 10 of 10 cells, range 0.47–0.78 | `results/wm_detach.md` | ✅ **label as a measurement, not a registered claim** |
| E3.1 FAIL: `none` effective-rank ratio 0.598 against the bar of 0.5, so there is no collapse to prevent | `results/wm_anticollapse.md` | ✅ |
| E3.3 FAIL: no anti-collapse mechanism pays for itself on precision, best `sg+sigreg` +0.014 at p = 0.344 | `results/wm_anticollapse.md` | ✅ |
| E4.1 FAIL: nine-step rollout correlation *rises* with length, 0.6306 at L = 32 to 0.9102 at L = 256 | `results/wm_length.md` | ✅ |
| E4.2 VACUOUS | `results/wm_length.md` | ✅ labelled in the reporter |
| Imagined training costs 3,539 encoder-equivalents against 307,712 re-encoded, 87× cheaper, and gives up 0.195 true fitness, 0.51 of the spread | `results/wm_rl.md` | ✅ |
| Greedy hill-climbing on the reward model reaches +5.207 at 4,873 encoder-equivalents, beating the best actor's +5.008 at 307,712 | `results/wm_rl.md` | ✅ |
| HIS3: the inverse anchor costs 0.32 of global Spearman, +0.469 against `direct` +0.789. `additive-ridge` +0.797 | `results/wm_real.md` | ✅ |

### 5b. What the benchmark cannot show — §6 of the paper

| Claim | Backing file | Verified |
|---|---|---|
| **227 of 246** cells favour the model against the strictly honest screening denominator, p = 1e-46 | `results/crossover_real.md` | ✅ regenerated after the stale-shard replacement |
| Win rate by maximum mutation order: 44/44 at order 2, 9/9 at orders 3–4, **no assay in the 5–9 band**, 46/49 at order ≥ 10 | `results/crossover_real.md` | ✅ regenerated, same win criterion as the sign test |
| 48 of 68 usable assays are single mutants only, 10 doubles, 10 combinatorial | `results/crossover_real.md` | ✅ |
| Matched pool 80,000 and budget 1,536: Olson 0.653 against HIS3 0.047, a **14×** gap | `results/crossover_real.md`, computed by the reporter | ✅ **was 40× from stale shards** |
| The advantage is largest where the budget is smallest: median ratio 4.9× at B = 96 against 2.1× at B = 6,144 | `results/crossover_real.md` | ✅ |
| 17 of 68 assays invert, 31 both prefer pairwise, 7 both prefer additive. **A1 and A2 both FAIL** | `results/metric_inversion.md` | ✅ |
| Tail separation correlates **+0.322** with the advantage, bar +0.30. B1, B2, B3 all PASS | `results/tail_separation.md` | ✅ |
| HIS3: H2 PASS (tail 0.89 SD against controls 1.63–2.68), H3 PASS (co-observation 23 against 1898/3/7/7), H1 FAIL on a mis-specified threshold | `results/his3_diagnostic.md` | ✅ |
| Screening at a budget covering 31% of a pool holds 31% of the whole-pool top 100 by construction | `results/his3_diagnostic.md` §reconciliation | ⚠️ **post-hoc, unregistered. Label it** |
| An additive null earns 26.02× lift on RSE recall at 4,000 local reads without representing epistasis | `results/wm_rse.md` | ✅ |

### 5c. Withdrawn claims that must not reappear

Every one of these was in a committed document and is refuted. The paper must not contain
them, and a reviewer who reads the repository will find the history.

| withdrawn claim | why |
|---|---|
| "The published protocol is mispriced" | Li et al. 2025 published the honest accounting |
| Pool-to-budget governs the advantage, crossover at 3.3 | 24/26 wins below against 73/76 above |
| Library composition governs the advantage | PHOT higher mean order wins, CAPSD order 28 wins, Q8WTC7 order 43 wins |
| "A pairwise model cannot reach order-28 epistasis" | Contradicted by CAPSD and Q8WTC7 in the same file |
| Variable-region size governs the advantage | Withdrawn earlier, standardised coefficient −0.058 |
| One-hot beats embeddings 3–6× | A range over four favourable cells. Across 24: median 2.54×, spread 0.05–26× |
| Directed evolution reaches 0.931 `pct` on GB1 | Appears in no result file. It is `best_true` on TrpB4. The real figure is 0.9717 |
| The matched-pool gap is 40× | Came from eight version-mixed shards. It is 14× |
| E2.5's reading, that extra data helps the arms | Withdrawn by E2.6/E2.7, later registered experiments |
| "The metric inversion is the common case" | A1 FAILED. It is 17 of 68 |

- [ ] **Keep withdrawn claims visibly withdrawn.** State current positions cleanly in the main
      text, and put the history in an appendix where it belongs.

### 5d. Figures

**All four are built. `scripts/paper_figures.py` generates every one from committed result
files and from the git history; regenerate rather than edit. Sources are the script, not the
PDFs.**

- [x] **The one essential figure: the intervention** (`fig_intervention.pdf`, paper Figure 2).
      **Deviation from this plan, deliberately.** The plan said to put the anchor's own
      accuracy "on the second axis". That would be a dual-axis chart, which invites the reader
      to compare slopes of two quantities that are not commensurable. It is **two panels**
      instead: left, the paired change in precision@100 per cell against `direct`, where the
      detached arms sit exactly on zero in all 10 cells; right, the anchor's own held-out
      residue accuracy with the chance line drawn. Same message, no invalid comparison.
- [x] **A figure for the equal-read protocol** (`fig_accounting.pdf`, Figure 4). Panel A: a
      method at B = 384 owes 484 reads to deliver, so screening is scored at 484. Panel B,
      which is the better half: the median advantage ratio against budget, 4.9× at 96 falling
      to 2.1× at 6,144. The accounting and its consequence in one view.
- [x] **A figure for the registration timeline** (`fig_registration.pdf`, Figure 1). Panel A
      plots, per registering commit, how many files under `results/` it contains — and that
      is **how the overclaim below was found**. Panel B is all 21 predictions with their
      scored outcome.
- [x] **A figure for benchmark composition** (`fig_composition.pdf`, Figure 3), with the 5–9
      band shaded and labelled. Order 3 is also unoccupied, which the caption states.
- [x] Every figure is referenced in the text, and an automated check confirms no float is
      unreferenced and no `\ref` lacks a label. `tab:rl` was unreferenced and now is not.
- [x] **No architecture schematic was drawn.** §3 already matches `wm_thesis.py` component for
      component in prose, and a diagram would have added flattery rather than information.
- [x] Palette checked rather than eyeballed: two series colours only, vermillion for "the
      gradient reaches the encoder / the prediction failed" and blue for "cut / held", at
      OKLab ΔE 21.9 (protan) and 31.2 (normal vision). Every use also carries a text label or
      a ✓/✗ glyph, so nothing is colour-alone. Grey is reserved for reference lines.
- [x] Every caption states the message and stands alone, and each names its backing file.
- [x] Editable source is `scripts/paper_figures.py`, committed. The PDFs are build output.

### 5e. Mechanical verification before anything ships

- [ ] **Check every value in the paper against the underlying result file, mechanically.**
      This project has had eight bugs produce reported numbers, two figures that existed in a
      committed report and in no backing file, an averaged read count in the tables carrying
      its central argument, an unstable table sort, and eight version-mixed shards inflating a
      headline threefold. Reading did not catch any of them. Regeneration did.
- [x] **DONE and it is now a build step, not a review step.** `scripts/paper_pred_table.py`
      takes every verdict from `wm_phase13_report.py`'s own output and every threshold and
      outcome reading from `PREREGISTRATION.md`, and exits non-zero if a prediction was scored
      but not registered or registered but not scored. 21 predictions, 13 hold, 8 fail.
- [x] **DONE. The per-assay appendix is generated too.** `scripts/paper_appendix_tables.py`
      reads all 20 tables out of the committed result markdown: 453 rows after reshaping the
      wide budget columns to one row per budget, with the 131 unrun (assay, budget)
      combinations omitted and that omission stated in each caption. Nothing transcribed.
- [x] **DONE. Regeneration is byte-stable.** Running the reporters with `BD_REPORT_ONLY=1`
      left `git status results/` empty.
- [ ] Re-run `scripts/crossover_real_report.py`, `scripts/metric_inversion.py`,
      `scripts/tail_separation.py` and `scripts/his3_diagnostic.py` with `BD_REPORT_ONLY=1`
      and confirm byte-stability.

## 6. Write the paper

Write from the evidence and the central argument, not in the order the experiments ran.

**TMLR specifics.** Use the TMLR stylefile. No page limit, so nothing has to be cut, but
length must be justified by content, so keep the main body tight and push the full tables to
the appendix. Write the introduction against TMLR's word "interest".

### Structure

**SUPERSEDED 2026-12-05.** The structure below was the drafting outline. The author reviewed the
draft through §3, judged that it read as an experiment report rather than a journal paper, and
rewrote §§1–3 personally. The rest of the paper was then brought into line with that revision.
The structure that now ships is a conventional journal structure, with numbered subsections
throughout and no `\paragraph{}` result-log headings in the body:

1. **Abstract** — three paragraphs, qualitative. Specific figures live in the body, not here.
2. **Introduction**, ending in six enumerated contributions.
3. **Related work** — five subsections, each a narrative review closing on a bridge to this work.
4. **Methods** (was "The system under test" + "Protocol", now one section):
   4.1 Model architecture · 4.2 Auxiliary objectives · 4.3 Baselines ·
   4.4 Policy learning in the latent model · 4.5 Budget-matched read accounting ·
   4.6 Pre-registration protocol · 4.7 Statistical analysis.
   Baselines were previously scattered across the text and are now collected in one subsection.
5. **Results** — 5.1 generalisation across mutation order · 5.2 recall of reciprocal sign
   epistasis · 5.3 locating the cost of the inverse-dynamics objective · 5.4 two candidate
   explanations tested and rejected · 5.5 the cost and the benefit of latent imagination ·
   5.6 evaluation on a measured protein landscape.
6. **The limits of current benchmarks and metrics** — 6.1 the screening baseline under
   budget-matched accounting · 6.2 mutation-order composition · 6.3 reported metrics and the
   design objective · 6.4 a diagnostic analysis of the resistant assay.
7. **Discussion** — what the results establish · what they do not establish · implications for
   method development · implications for benchmark design · **Limitations** (now a subsection of
   Discussion rather than a top-level section).
8. **Conclusion.**
9. **Appendices** A–E, unchanged in content: all 21 predictions with registered failure readings,
   the defect log, full per-assay tables, the leakage firewall, reproducibility.

Numbered section titles now describe what was measured rather than what was concluded. "Imagination
is cheap, and not worth buying" became "The cost and the benefit of latent imagination"; "The verdict
on a real protein" became "Evaluation on a measured protein landscape". The conclusions are unchanged
and still stated in the body.

### Writing principles

- [ ] **Prose must be rewritten, not lifted.** The result documents use em dashes and colons
      heavily, which the principles below forbid. Numbers and structure transfer; sentences do
      not.
- [ ] **A negative result must not be written defensively.** State what was predicted, what
      happened, and what it means. Do not hedge a measured result, and do not apologise for
      one.
- Use a natural, concise academic tone that remains fully professional and respectful.
- Avoid formulaic or clichéd expressions, including "taught me", "not only ... but also", and
  "sits at the intersection".
- Avoid habitual rhetorical punctuation, including colons, semicolons and em dashes. Use
  ordinary sentence structures instead.
- Prefer precise scientific language over promotional or exaggerated claims.
- Make the reasoning clear without spelling out every obvious connection.
- Distinguish demonstrated results from hypotheses, interpretations and future possibilities.
- Avoid implying biological or experimental validation when the evidence is computational.
- Use terminology consistently and define specialized terms at first use.
- Keep paragraphs focused on one point.
- Support claims with primary sources and cite contrary evidence when relevant.
- Do not use citations as decoration.

## 7. Check scientific rigor and reproducibility

- [ ] Verify every result can be regenerated from documented code, data, configurations and
      seeds. `RELEASE.md` is the existing package.
- [ ] Confirm splits prevent leakage, including through homologous proteins, related variants
      and preprocessing.
- [ ] **Check that the baseline receives fair tuning.** For a negative result this is the
      whole argument in reverse: the risk is not that the baseline was flattered but that the
      world model was crippled. The ridge coefficient is chosen on the training split only,
      the parameter budget, data budget, optimiser and seed are held fixed across arms, and
      E1.4 was added specifically because E1 fixed epochs rather than optimiser steps. Say all
      of this explicitly.
- [ ] **State how tightly each arm is paired.** `sigreg` draws its projection directions from
      the same generator as the epoch's `randperm`, so a SIGReg arm's batch ordering diverges
      from `direct`'s after the first batch, while the `dyn`, `inv` and reconstruction arms
      consume no randomness and share `direct`'s ordering exactly. The harmful finding rests
      on the strictly paired arms. This is in `wm_objectives.md` and must survive.
- [ ] Confirm metrics are computed consistently and uncertainty is reported.
- [ ] Check for unsupported causal claims and conclusions that exceed the experiments. The
      claim is that *this* system does not pay on *these* landscapes at *this* scale.
- [ ] Make clear which components are frozen, trainable, training-only or used at inference.
- [ ] Document code and data availability accurately. Do not promise release unless feasible.

## 8. Review, revise, and submit

- [ ] Check the title, abstract, introduction, results and conclusion tell the same story.
- [ ] Verify every stated contribution is supported by a result.
- [ ] **Verify every registered prediction in the appendix matches the reporter's output
      exactly**, by diff rather than by reading.
- [ ] Ask at least one technically knowledgeable reader to assess argument and design.
- [ ] Ask a separate reader to review clarity and organization.
- [ ] Check all citations, equations, figure references, table references.
- [ ] Run the template's compilation and formatting checks.
- [ ] **Anonymize fully: TMLR is double blind.** The PDF and the supplementary bundle. No
      author names, no acknowledgements, no institution, no named repository URL, and no link
      to a preprint version carrying your names.
- [ ] Confirm submitted files open correctly and satisfy format requirements.
- [ ] **No deadline exists.** Submit when ready via OpenReview. First confirm TMLR is not in a
      holiday submission pause; it suspended new submissions 2 Dec to 5 Jan in the 2025/26
      cycle, **which includes today's date, so check before counting on submitting now.**
- [ ] Every author needs a complete and active OpenReview profile before submission. Start
      early, because it blocks submission.
- [ ] Prepare the extra submission fields: suggested action editors, human subjects/IRB,
      funding, competing interests, conflicts.
- [ ] Decide whether a Broader Impact statement applies. Record the judgement either way.
- [ ] Retain the OpenReview submission confirmation.

## 9. Paper-tracking log

| Date | Decision or completed work | Evidence or reason | Follow-up |
|---|---|---|---|
| 2026-12-03 | Plan retargeted from the world model to the equal-read re-pricing | The world-model results are a negative and belonged to a separate paper | Superseded the same day |
| 2026-12-03 | **Venue decided: TMLR** | Free, no deadline, archival, and it declines to reject for lack of novelty. Its own example of acceptable work is a systematic robustness study with actionable lessons | Holiday pause UNRESOLVED, see below; start OpenReview profiles |
| 2026-12-03 | `reads` column fixed to report per budget | It printed the mean across budgets (672 and 772) beside per-budget columns, where the true figure at B = 1,536 is 1,636. The worst cell to get wrong in a paper about read accounting | Done. No measured value changed |
| 2026-12-03 | Assay sort stabilised to (L, assay) | Rows reordered between runs on ties, so the table was not byte-stable | Done, verified across two runs |
| 2026-12-03 | "One-hot beats embeddings 3–6×" replaced by "21 of 24 cells, median 2.5×" | The range was read off four favourable cells | `claim.md` corrected |
| 2026-12-03 | `claim.md`'s 0.931 figure corrected to 0.9717 | It appears in no result file. It is `best_true` on TrpB4, not `pct` on GB1 | Second unbacked figure found in a committed document |
| 2026-12-03 | Composition explanation withdrawn | PHOT has a higher mean order than HIS3 and wins, CAPSD shares its max order of 28 and wins, Q8WTC7 at order 43 wins | Third successive repositioning refuted by the project's own data |
| 2026-12-03 | HIS3 diagnostic run. H2 and H3 pass, H1 fails on a mis-specified threshold | Tail separation 0.89 SD against controls 1.63–2.68; co-observation 23 against 1898/3/7/7 | The threshold defect is disclosed, not presented as a finding |
| 2026-12-03 | E-A fails, E-B passes. The metric claim is demoted, the tail claim holds | 17 of 68 assays invert, against a registered bar of a majority. Tail separation ρ +0.322 against a bar of +0.30 | Report both with the bars visible |
| 2026-12-03 | E-C fails. Eight shards quarantined and replaced | 28 of 312 shared cells mismatched. The shards predate `random-screen-fair`, and one RNG consumed sequentially across methods shifts the stream for every later method | Matched-pool gap corrected from 40× to 14× and made computed |
| 2026-12-03 | **Decision: one paper, not two. World-model spine, benchmark limitations folded in** | The re-pricing lost 4 of its contributions to prior art and 2 more to its own data. What survived is a confirmation, a census, a weak correlation and a demoted observation, which is a section rather than a thesis. The world-model negative is pre-registered with the mechanism located by intervention | Rewrite `paper.tex`; add the world-model citation block, which does not exist yet |
| 2026-12-03 | **World-model citation block built: 20 entries, 22 PDFs downloaded for review** | Every paper resolved *by title* against the arXiv API, so author lists are the API's; venue/pages from official PMLR BibTeX or OpenAlex, with the source named in each `annote` | Only open item: the TMLR article id for `lamb2023acstate` |
| 2026-12-03 | **A fabricated author list was caught and replaced** | The Pokusaeva entry carried 20 names against the real 14, duplicated Putintseva and invented eight others. Replaced from the Crossref record for 10.1371/journal.pgen.1008079 | The "nothing from memory" rule earned its keep |
| 2026-12-03 | **The bibliography was typesetting its own audit notes; fixed** | Internal notes sat in BibTeX `note`, which `plainnat` prints. 13 entries would have shipped "VERIFIED 2026-12-03" and TODOs into the reference list, one of them the sentence saying its own authors were probably wrong. All moved to `annote` | **Check the generated `.bbl`, not the `.bib`** |
| 2026-12-03 | One DOI corrected, one placeholder entry completed | `cerebra2026epistasis` had the right DOI suffix and wrong prefix, so it 404'd at doi.org while the paper exists (10.64898/…). `structevo2026` had the title "StructEvo" and no authors | Both now cited as concurrent work |
| 2026-12-03 | **The paper's own pre-registration claim was too strong and was narrowed** | It said the predictions "were committed in changes containing no result files". Auditing all eight registering commits: seven contain none, but `c769826` also added two shards of the 608-read experiment its predictions extend. E2.4's own 4,000-read shards came the next day, so the order holds for the prediction; the stronger property does not | Narrowed in §1 and §4, and **Figure 1 marks the exception rather than averaging it away** |
| 2026-12-03 | Four figures built, all generated from committed files | `scripts/paper_figures.py`. The intervention figure is **two panels, not the dual axis this plan specified**, because a shared axis would invite comparing two incommensurable quantities | Plan §5d records the deviation |
| 2026-12-03 | Appendices B–E written; the per-assay appendix is generated | Defect log now has 11 entries, 5 of them found while preparing this paper. Wide tables reshaped to long form: overfull boxes fell from 83 (72 of them past 100pt, worst 383pt) to 11, worst 35pt | `scripts/paper_appendix_tables.py` |
| 2026-12-03 | Compiles clean at 34 pages | 0 errors, 0 undefined references or citations, bibtex clean, and 0 internal notes reaching the bibliography. Needed `\usepackage[T1]{fontenc}` for the Polish names | Against a stub stylefile; the real `tmlr.sty` is still needed |
| 2026-12-03 | TMLR holiday pause: **checked, unresolved** | Pauses ran 2 Dec–5 Jan in 2024 and 2025, both announced in late November; no 2026/27 notice is visible and the page read may predate one. Two years is a pattern, not a policy | Check `jmlr.org/tmlr/news/` or OpenReview before relying on a submission date |
| 2026-12-05 | **Author review through §3: "its much like an experiment report". §§1–3 rewritten by the author** | The draft used `\paragraph{E1.1 holds.}`-style headings, telegraphic declaratives and editorialising section titles. The author rewrote the abstract, introduction and related work into a formal journal register with five Related Work subsections | The rest of the paper was brought into line with that revision, not re-conceived |
| 2026-12-05 | Body restructured into Methods / Results / Benchmark limits / Discussion / Conclusion | "The system under test" and "Protocol" merged into **Methods** with 7 subsections; Baselines collected into one subsection instead of being scattered; **Limitations** demoted to a Discussion subsection; every result-log `\paragraph` heading in the body converted to prose | 0 `\paragraph` headings remain in the body apart from the author's own "Contributions." |
| 2026-12-05 | Citation format changed to numeric and hyperlinked, then **reversed the same day** | Numeric `[1]` was built and verified, then the author asked for `(author, year)` instead. Superseded by the row below | Kept here because the preamble comment history refers to it |
| 2026-12-05 | Rewrite verified against number loss, not read for it | Multiset of every numeric token in the old body vs the new: 4 deltas, all duplicated numbers from deleted paragraph headings (`17`, `26`, one `precision@100`) plus one thousands-separator normalisation (`4,000` → `4{,}000`). No measurement changed | Regenerate this check before any further wholesale rewrite |
| 2026-12-05 | Two inherited defects fixed in passing | A literal `## Abstract` markdown heading was sitting inside `\begin{abstract}` and would have typeset. Limitations said "four bear on the main claims" and then named six; it now names all eight failures, including E2.5 and E3.3, which had gone unmentioned | E2.5's failure is what diagnosed the E2.4 crossing as baseline degradation |
| 2026-12-05 | Compiles clean at 37 pages | 0 errors, 0 undefined references or citations, bibtex clean, 34 `\bibitem`s, 11 overfull boxes (worst 39.3pt, all in the generated appendix tables). The compiled source is now **byte-identical** to the working tree, since `plainnat` is set in the file | `paper/mlbio2027/build/paper-draft-stubstyle-20261205.pdf`. Still a stub stylefile; the real `tmlr.sty` is still needed |
| 2026-12-05 | **The real `tmlr.sty` and `tmlr.bst` fetched and committed** | From `github.com/JmlrOrg/tmlr-style-file` (the repo `jmlr.org/tmlr` points at), 6.6 KB and 27 KB. `fancyhdr`, `eso-pic` and `lmodern` are already in TeX Live, so nothing else was needed | The stub stylefile is retired. `paper/mlbio2027/tmlr.sty`, `tmlr.bst` |
| 2026-12-05 | **Citations are author-year in round parentheses, as the journal specifies** | `tmlr.sty` line 18 is `\setcitestyle{authoryear,round,citesep={;},aysep={,},yysep={;}}`, so the fix was to *remove* the natbib options rather than add any. `\citep` → `(Notin et al., 2023a)`, `\citet` → `Li et al. (2025)`, multiple cites separated by `;` | Verified in the PDF: zero square-bracket citations remain, 201 `/Link` annotations, 196 `cite.*` targets |
| 2026-12-05 | Two things the real stylefile does for free | It anonymises the title block itself in default mode ("Anonymous authors / Paper under double-blind review") and sets the "Under review as submission to TMLR" running head. `\documentclass[10pt]`, matching the official template | Camera-ready needs `\usepackage[accepted]{tmlr}` plus `\month`, `\year`, `\openreview` |
| 2026-12-05 | **Rebuilt under the real layout: 38 pages, clean** | 0 errors, 0 undefined references or citations, bibtex clean, 34 `\bibitem`s, 0 hyperref warnings, 10 overfull boxes (worst 39.4pt, all in the generated appendix longtables, none in body prose). Text width is 6.5in, the same as the retired stub, so the box count did not move | `paper/mlbio2027/build/paper-tmlr-20261205.pdf`. **This is the first build with true TMLR layout**; the two `-stubstyle-` PDFs are superseded |

At each milestone, update the claim list, the experiment status, the citation library, the
figure list and the unresolved issues. Treat this document as the living checklist.
