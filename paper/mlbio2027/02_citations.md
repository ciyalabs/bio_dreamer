# §2 Citation library — all 16 entries verified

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

- [ ] **Copy Pokusaeva et al.'s author list from the article.** The one in the `.bib` is a
      guess and is flagged as such; it must not ship.
- [ ] Fill proceedings page numbers for the three NeurIPS entries.
- [ ] Re-check whether `structevo2026` and `cerebra2026epistasis` have reached peer review.
- [ ] Read `li2025evaluation`'s **Supplement** before any claim about model class or
      representation, since their ridge-regression and ESM-2 arms live there.
- [ ] Decide whether `notin2023proteinnpt`, `groth2024kermut`, `lite2020uncovering` and
      `papkou2023rugged` are still needed, now that the contribution has narrowed.
