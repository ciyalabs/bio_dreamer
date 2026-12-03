# §2 Citation library — tracking table

Deliverable for §2 of the plan. The `.bib` is `paper/mlbio2027/refs.bib`.

**Rule enforced in the `.bib`:** an entry is either verified against the original publication
or it is a stub carrying a TODO. Nothing is filled in from memory. This project has already
put two figures into committed documents with no source in any result file; invented
bibliographic metadata is the same failure in an easier place for a reviewer to catch.

| Paper | Main contribution | Relevant claim or method | Planned section | BibTeX verified |
|---|---|---|---|---|
| **MULTI-evolve** (Tran et al., *Science* 2026, `10.1126/science.aea1820`) | Lab-in-the-loop: PLM ensemble proposes, **pairwise combinations physically measured**, 5–7-mutation combinations extrapolated from measured epistasis | Independent support for the framing, from the opposite direction. Also the wet-lab comparison that sets this paper's ceiling | Related Work, Discussion | ✅ DOI and date verified 2026-12-01; author given names, title, volume, pages still TODO |
| **Cerebra-Epistasis** (bioRxiv `2026.09.24.753701`) | Epistasis-aware mutation atlas, strong higher-order extrapolation | Concurrent work. Confirms the published band this project's threshold was grounded in (0.65 / 0.62 / 0.61 / 0.56) | Related Work | ✅ Verified 2026-12-01 against the preprint's own Results text; authors TODO |
| **StructEvo** (arXiv `2609.39048`) | Structure-aware RL for directed evolution on GB1, PhoQ, GFP, AAV | Substantial benchmark overlap; cite as concurrent | Related Work | ✅ Verified 2026-12-01 as preprint with no venue; re-check status |
| **Wittmann et al., MLDE / ftMLDE** | The one-shot train-then-nominate protocol | **The central citation.** The protocol being re-priced, and the source of the `mlde` and `ftmlde` arms | Introduction, Related Work, Protocol, Results | ❌ **STUB** |
| **Visani et al.** | Existing critique of MLDE evaluation | Needed to separate what was already known from what is new here | Introduction, Related Work | ❌ **STUB** |
| **ProteinGym** | The assay benchmark | Its composition is the paper's second finding: 48 of 68 usable assays are singles-only | Experimental Setup, Results | ❌ **STUB** — must cite the exact release and re-verify assay counts against it |
| **Kermut** | Published structure-kernel baseline | Reproduced here at +0.631 against published +0.614, worth stating as a reproduction check | Related Work, Setup | ❌ **STUB** |
| **ProteinNPT** | Published baseline (0.56 in the band) | Part of the grounding band | Related Work | ❌ **STUB** |
| **GB1 (Wu et al. 2016)** | Four-site combinatorial landscape | Used throughout the re-pricing tables | Experimental Setup | ❌ **STUB** |
| **HIS3 (Pokusaeva et al. 2019)** | 496,137 variants, 171 positions, orders 1–28 | Supplies the single multi-mutant loss locating the crossover at pool/budget 3.3 | Setup, Results | ❌ **STUB** |
| **TrpB4** | Four-site landscape | Re-pricing tables; source of the withdrawn prior-beats-measurement reading | Experimental Setup | ❌ **STUB** |
| **Olson et al. GB1** | Mostly singles and doubles over 55 positions | The composition contrast against HIS3 | Results | ❌ **STUB** |

## What has to happen next, in order

1. - [ ] **Read Wittmann et al. closely.** Everything in this paper is relative to that
     protocol, and describing it inaccurately would be fatal. Specifically: how the budget is
     defined, whether nominations are confirmed, and what the directed-evolution baseline is
     charged for.
2. - [ ] **Read Visani et al.** and write one paragraph stating exactly what it already
     established and what this paper adds. If the overlap is larger than expected, the
     contribution needs restating, which is cheaper to discover now than in review.
3. - [ ] **Pin the ProteinGym release** and re-verify the 68 / 48 / 10 / 10 assay split
     against that release rather than against this project's cached copy.
4. - [ ] Verify the four landscape citations against their originals.
5. - [ ] Re-check `PREREGISTRATION.md` cross-cutting item 16, the discharged literature
     re-check. It already cost this project two of its four original contributions, so it is
     the first place to look for prior art that overlaps this paper.
6. - [ ] Re-check whether StructEvo and Cerebra-Epistasis have reached peer-reviewed venues.

## Two things the literature re-check already settled, worth keeping

- **This paper's framing has independent support.** MULTI-evolve reached *Science* by
  measuring a slice of the epistatic landscape rather than predicting it. That is the same
  conclusion reached computationally here, from the opposite direction.
- **The field moved while the project ran.** Cerebra-Epistasis closes the gap on the
  positive-result version of the original claim. That is a further reason the benchmark paper
  is the right one to write, rather than a consolation prize, and it should be said plainly
  rather than hidden.
