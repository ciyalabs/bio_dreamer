# §2 Citation library — 36 entries, all verified

**Updated 2026-12-03:** the original 16 entries are below under *The benchmark and
landscape block*; the 20-entry world-model block added for the combined paper is at the
end, with how each one was resolved.

The `.bib` is `paper/mlbio2027/refs.bib`. PDFs are in `paper/mlbio2027/pdfs/` (gitignored).

**Rule enforced:** an entry is verified against the original publication or a peer-reviewed
reference list, or it is a stub with a TODO. Nothing from memory. **As of 2026-12-03 there are
no stubs.** Six papers were downloaded and read; the rest were verified against bibliographic
records or the reference list of `li2025evaluation`, a peer-reviewed Cell Systems paper.

| Paper | What it is | Why it is cited here | Section | Verified |
|---|---|---|---|---|
| **li2025evaluation** — Li, Yang, Johnston, Gürsoy, Yue, Arnold. *Cell Systems* 2025 | Honest accounting over 16 combinatorial landscapes, all 3–4 sites | **The foundation.** The accounting is theirs. Its Discussion poses the question this paper answers | Introduction, Related Work, Protocol, Discussion | ✅ **read in full** |
| **sinharoy2026mldex** — SinhaRoy, Tauber, Künze. bioRxiv 2026 | MLDEx: 557,143 campaigns, matched budgets, 16 landscapes | Concurrent. Compatible conclusion; one live disagreement to engage | Related Work, Results | ✅ **read in full** |
| **visani2026additive** — Visani, Verma, DeWitt. bioRxiv 2026 | MULTI-evolve's predictions are additive; its networks "do not even represent epistasis" | Supports the additive-null discipline and the metric-inversion result | Introduction, Related Work, Discussion | ✅ **read in full** |
| **wittmann2021informed** — Wittmann, Yue, Arnold. *Cell Systems* 2021 | ftMLDE: zero-shot predictors avoid training-set "holes" | Source of the `mlde`/`ftmlde` arms | Introduction, Protocol, Results | ✅ preprint read; published metadata verified |
| **tran2026multievolve** — Tran et al. *Science* 2026 | Lab-in-the-loop; measures pairwise combinations physically | Independent support, and the wet-lab ceiling | Related Work, Discussion | ✅ DOI + title verified |
| **cerebra2026epistasis** — bioRxiv 2026 | Epistasis-aware mutation atlas | Concurrent; confirms the published band | Related Work | ✅ Results text verified |
| **structevo2026** — arXiv 2026 | Structure-aware RL for directed evolution | Concurrent, benchmark overlap | Related Work | ✅ verified as preprint |
| **notin2023proteingym** — Notin et al. NeurIPS 2023 | The assay benchmark | Its composition is the second finding | Setup, Results | ✅ from li2025 ref 25 |
| **notin2023proteinnpt** — Notin, Weitzman, Marks, Gal. NeurIPS 2023 | Non-parametric transformers for fitness | Part of the published band | Related Work | ✅ venue + authors verified |
| **groth2024kermut** — Groth, Kerrn, Olsen, Salomon, Boomsma. NeurIPS 2024 | GP with a composite structure/sequence kernel | Reproduced here at +0.631 vs published +0.614 | Related Work, Setup | ✅ venue + authors verified |
| **wu2016adaptation** — Wu, Dai, Olson, Lloyd-Smith, Sun. *eLife* 2016 | Four-site GB1 (`SPG1_STRSG_Wu_2016`) | The landscape most MLDE work was benchmarked on | Setup, Results | ✅ from li2025 ref 38 |
| **olson2014comprehensive** — Olson, Wu, Sun. *Current Biology* 2014 | 55-position GB1, all singles + ~536k doubles (`SPG1_STRSG_Olson_2014`) | Carries the library-composition argument against HIS3 | Setup, Results | ✅ verified; attribution checked |
| **pokusaeva2019experimental** — Pokusaeva et al. *PLoS Genetics* 2019 | HIS3, >4M genotypes, 171 positions, orders 1–28 | **The large sparse landscape this paper's extension rests on.** Supplies the crossover cell | Setup, Results | ⚠️ record verified; **author list must be copied from the article** |
| **johnston2024combinatorially** — Johnston et al. *PNAS* 2024 | TrpB landscapes incl. TrpB4 | Ten of Li et al.'s sixteen landscapes | Setup, Results | ✅ from li2025 ref 45 |
| **lite2020uncovering** — Lite et al. *eLife* 2020 | ParD-ParE landscapes | ParD3, if it reaches the final paper | Setup | ✅ from li2025 ref 41 |
| **papkou2023rugged** — Papkou et al. *Science* 2023 | DHFR landscape | **Cite only with the nucleotide caveat** | Setup | ✅ from li2025 ref 42 |

## Three things the reading changed

1. **The contribution was pre-empted and is restated.** `li2025evaluation` already does the
   equal-read accounting with the confirmation charge, charges DE for every neighbour, and
   compares adaptive against one-shot at matched totals. See `PRIOR_ART_ALERT.md`.
2. **Visani et al. was being mis-described in this repository.** `RESEARCH_PLAN.md` and
   `claim.md` call it a "critique of MLDE evaluation". It is a reanalysis of one *Science*
   paper's epistasis claim using an additive null. It is not prior art on read accounting, and
   it is strong support for the additive-null discipline and the metric-inversion result.
3. **One suspected attribution error was checked and cleared.** The 55-position "Olson"
   landscape really is a different paper from the four-site Wu landscape, even though Olson
   co-authors both. The prose was right.

## What remains

- [x] ~~Copy Pokusaeva et al.'s author list from the article.~~ **DONE 2026-12-03, and the one
      that was there was a fabrication**: 20 names against the real 14, Putintseva duplicated,
      eight invented. Replaced from the Crossref record for 10.1371/journal.pgen.1008079.
- [x] ~~Fill proceedings page numbers for the three NeurIPS entries.~~ **DONE** — there were
      two, not three. ProteinNPT 33529–33563, Kermut 29514–29565, from OpenAlex, which
      independently reproduces ProteinGym's already-verified 64331–64379.
- [x] ~~Re-check whether `structevo2026` and `cerebra2026epistasis` have reached peer review.~~
      **DONE: both are still preprints**, and both entries were broken. `cerebra2026epistasis`
      had a DOI whose suffix was right and prefix was wrong (404 at doi.org and Crossref; the
      real one is 10.64898/2026.09.24.753701) and no authors. `structevo2026` had the
      placeholder title "StructEvo" and no authors. Both repaired and now cited.
- [x] ~~Decide whether `notin2023proteinnpt`, `groth2024kermut`, `lite2020uncovering` and
      `papkou2023rugged` are still needed.~~ **DONE.** The first two are cited. ParD3 and DHFR
      are **not** cited — neither landscape appears in the draft — and stay in the file,
      uncited, with the decision in their `annote`.
- [ ] Read `li2025evaluation`'s **Supplement** before any claim about model class or
      representation, since their ridge-regression and ESM-2 arms live there. Still open.
- [ ] `lamb2023acstate` needs its TMLR volume or article identifier; OpenAlex does not carry it.
- [ ] Verify every citation against the original publication before submission. The world-model
      block is verified against authoritative *indexes*; the PDFs are downloaded and awaiting
      the author's read.

## The defect this pass found in the bibliography itself

**Internal notes were being typeset into the reference list.** They lived in BibTeX `note`
fields, which `plainnat` and most styles print. Thirteen entries would have shipped with
"VERIFIED 2026-12-03", unresolved TODOs, and — on the Pokusaeva entry — the sentence stating
that its own author list was probably wrong, all inside the published bibliography. Found by
reading the generated `.bbl` rather than the `.bib`.

Every internal note is now in `annote`, which no standard style prints. A short, honest
`note = {Preprint, not peer reviewed.}` is kept on the five genuine preprints, where a reader
should see it. **The lesson: check the generated `.bbl`, not the `.bib`.**

## The world-model and model-based-RL block — 20 entries, added 2026-12-03

PDFs are in `paper/mlbio2027/pdfs/worldmodel/` (22 files, including the two concurrent-work
preprints). **Resolution method, so it can be audited:** each paper was found by *title* against
the arXiv API, so its author list and title are the API's rather than anyone's recollection.
Venue, volume, pages and year came from the official PMLR BibTeX where the paper is in PMLR, the
OpenAlex record otherwise, and the arXiv `journal_ref` where populated. Where sources disagreed
the `annote` records which was taken.

**The point of this block is that each citation licenses a specific line of code, not a general
idea:**

| Code | Citation | Relationship |
|---|---|---|
| `wm_anticollapse.py:varcov` | `bardes2022vicreg` | **Exact.** VICReg's variance hinge at std 1 plus its off-diagonal covariance term, divided by the dimension. The invariance term is unused because `dyn`'s prediction loss plays that role |
| `wm_anticollapse.py` arm `ema` | `grill2020byol` | **Exact.** EMA target encoder, 0.996 |
| `Zb = Zb.detach()` in `wm_thesis.py:fit` | `chen2021simsiam`, `assran2023ijepa` | The stop-gradient target, and the no-decoder predictive architecture |
| `wm_anticollapse.py:effective_rank` | `garrido2023rankme` | **Exact.** exp(entropy of the normalised singular-value spectrum). Origin is Roy & Vetterli 2007, which could not be resolved and is therefore not cited |
| `wm_thesis.py:sigreg` | `knop2018cramerwold`, `balestriero2025lejepa` | The Cramer-Wold distance, via SIGReg. **Ours matches only two moments, not the characteristic-function test** — said so in §3 and Limitations |
| `m.inv` cross-entropy on (pos, res) | `agrawal2016poke`, `pathak2017curiosity`, `brandfonbrener2023inverse` | One-step inverse dynamics. The third is **the positive claim §5.3 contradicts** |
| the untested variant | `lamb2023acstate` | Multi-step inverse models recover control-endogenous state; ours is one-step → Limitations |
| §5.5's cost accounting | `hafner2020dreamer`, `chua2018pets`, `schrittwieser2020muzero`, `janner2019mbpo` | Imagination, sample efficiency, value equivalence, and when short rollouts pay |

### Two sources deliberately NOT cited

Neither could be resolved against Crossref or OpenAlex on 2026-12-03, so under this file's rule
they are absent rather than written from memory:

1. **LeCun, *A Path Towards Autonomous Machine Intelligence* (OpenReview 2022)** — the origin of
   "JEPA". Not indexed; the OpenReview PDF endpoint returned HTML. `assran2023ijepa` and
   `balestriero2025lejepa` carry the JEPA citation instead.
2. **Roy and Vetterli, *The effective rank* (EUSIPCO 2007)** — the origin of the effective-rank
   definition. `garrido2023rankme` carries it instead.

If either is wanted in the final paper, resolve it against the publisher first.
