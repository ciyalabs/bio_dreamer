> # ⚠️ SUPERSEDED 2026-12-03 — read `MLCB_2027_paper_preparation_plan.md` §0 first
>
> This file was written for the equal-read re-pricing paper, which no longer exists as a
> separate submission. The two papers were combined into one with the pre-registered
> world-model negative as its spine, and `paper/mlbio2027/paper.tex` is the current draft.
>
> **Sections 1.1, 1.2, 1.2a, 1.2b and 1.4 below state withdrawn claims as contributions.**
> Specifically: pool-to-budget as the governing variable, the crossover at 3.3, library
> mutation-order composition as the explanation, the 40× matched-pool gap (it is 14×), and
> "the metric inversion is the common case" (prediction A1 failed, it is 17 of 68). Do not
> lift text from them. §1.3 and §1.5 largely survive and are the parts still worth reading.

# §1 Scope — MLBio 2027 benchmark paper

Deliverable for §1 of `MLCB_2027_paper_preparation_plan.md`. Numbers here are only those
ticked in the plan's §5 verification table. Prose is draft, not final, and does not yet
follow the plan's punctuation rules.

## 1.1 The problem and the contribution, in one paragraph

**Rewritten 2026-12-03 after the prior-art check. See `PRIOR_ART_ALERT.md`.** The original
paragraph claimed the equal-read accounting as this paper's contribution. It is not: Li et al.
(Cell Systems, 2025) already established it, from the same lab whose protocol this project set
out to re-price.

> Machine-learning-guided directed evolution is now evaluated under honest accounting. Li
> et al. (2025) charge every strategy for the variants it screens, including the 96 nominated
> variants a model-based method must still test and every single-site variant a greedy walk
> evaluates, and SinhaRoy et al. (2026) compare 557,143 simulated campaigns at matched total
> assay budgets. Both studies, however, are confined to combinatorial libraries of three or
> four simultaneously mutated sites, and both say so. Li et al. state that "the real test of
> generalization lies in applying these approaches to a broader range of landscapes", and
> conjecture that where mutations are dispersed across a protein rather than concentrated at a
> few sites, "simple additive models [will] be competitive with more complicated frameworks".
> We test that conjecture. Applying the same accounting to every ProteinGym assay with more
> than one substitution per variant, spanning 4 to 237 variable positions and up to 496,137
> measured variants, the model-guided advantage holds in 91 of 92 multi-mutant cells, but it is
> governed by the ratio of candidate-pool size to measurement budget rather than by landscape
> attributes, and it vanishes once that ratio falls to about 3.3, which is to say once a
> campaign can afford to measure roughly a third of its library. That boundary cannot appear at
> three or four sites, because the pool never grows large relative to the budget. We further
> show that most of the benchmark cannot address the question at all: of the 68 assays large
> enough to use, 48 contain single mutants only, where there is no epistasis for any model to
> exploit, and that the field's usual ranking metric inverts the ordering of model classes on
> the design task, which is why the model-class effect both studies report has been easy to
> miss.

## 1.2 The questions this paper settles

Phrased as settled questions, because the experiments are complete. **Questions 1 to 3 of the
previous draft are deleted: they asked whether honest accounting changes the published picture,
which Li et al. already answered.**

1. **Does the small-library conclusion extend to large, sparse libraries?** **Partly.** Under
   the same accounting, the advantage holds in 227 of 246 (assay, pool, budget) cells overall
   and 91 of 92 multi-mutant cells, p = 1e-46 — but it is not unconditional, which the
   small-library regime could not reveal.
2. **What governs the advantage, once libraries can be large?** **The ratio of candidate-pool
   size to measurement budget.** The model's precision correlates −0.606 with pool-to-budget
   and −0.095 with variable-position count; screening's correlates −0.877 and −0.031. Position
   count, the field's usual proxy, predicts absolute difficulty weakly and tier-dependently
   (−0.345 within the combinatorial tier, +0.024 among single mutants) and the *advantage*
   hardly at all, because both methods degrade with it together.
3. **Where does the advantage vanish?** **At pool/budget ≈ 3.3.** Located by the single
   multi-mutant loss: HIS3 at a 20,000 pool and B = 6,144, 0.170 against 0.310, with screening
   having measured 31 percent of the pool. If you can afford to measure a third of your
   library, measure it.
4. **Why has the model-class effect been easy to miss?** **Because the benchmark
   literature's ranking metric inverts it.** On GB1 with identical data, an additive model scores global ρ 0.495 against
   precision@100 0.077, and a pairwise model scores ρ 0.299 against precision@100 0.227. The
   correlation metric ranks additive first; the design metric ranks pairwise first. Reproduced
   on GB1 and TrpB4, across six feature sets, on 6 of 9 real-landscape cells, and most starkly
   on HIS3 where ρ = 0.83 came with precision at chance.
5. **Can the benchmark address the question?** **Mostly not.** Of 68 assays with at least 5,000
   variants, 48 contain single mutants only, 10 are doubles, and 10 are genuinely
   combinatorial. Conclusions about *design* drawn from the singles tier are measuring
   variant-effect ranking.

## 1.2a What survives the prior-art check — exactly four things

After reading `li2025evaluation` in full, including the supplementary arms summarised in its
Discussion, **five of the original nine claims are pre-empted.** The accounting, the
confirmation charge, charging DE for every neighbour, adaptive-beats-one-shot, and one-hot
beats embeddings are all theirs. What remains:

**Corrected 2026-12-03, second pass.** The first version of this table said the advantage is
governed by pool-size-over-budget and vanishes at a ratio near 3.3. **That is wrong, and the
data says so plainly.** Split at 3.3, the model wins 24 of 26 multi-mutant cells below the
threshold and 73 of 76 above it — 92 percent against 96 percent, which is no crossover at all.
All five multi-mutant losses are the **same protein**, HIS3, and they span pool-to-budget
ratios from 3.26 to 833. Pool-to-budget predicts how hard a cell is for *both* methods, which
is why it correlates −0.606 with the model's precision and −0.877 with screening's; it does not
predict the advantage. `crossover_real.md` said this already: *"The model is not failing
because the space is large, it is failing because a pairwise model cannot reach order-28
epistasis."*

| # | Surviving contribution | Why they could not have it |
|---|---|---|
| 1 | **Library mutation-order composition, not size or budget, decides whether modelling beats screening.** At an identical pool of 80,000 and an identical budget of 1,536, the model reaches **0.673** on Olson's mostly-singles-and-doubles GB1 library and **0.017** on HIS3, which spans orders 1 to 28 — a 40× gap with pool and budget held fixed. Sorted by maximum mutation order, the model wins **44 of 44** cells at order ≤ 2, **9 of 9** at orders 3–4, and **44 of 49** at order ≥ 10 | All 16 of their landscapes are site-saturation libraries at three or four sites, so maximum mutation order is fixed at 3 or 4 by construction. Composition cannot vary in their design, so this is invisible to them |
| 2 | **It holds across 4 to 237 variable positions and up to 496,137 variants**, 91 of 92 multi-mutant cells, 227 of 246 overall | Their landscapes are small combinatorial libraries. Their Discussion asks for exactly this test and conjectures the answer |
| 3 | **48 of 68 usable ProteinGym assays contain single mutants only**, so most of the benchmark cannot address design at all, and the rest cannot vary composition | They use bespoke landscapes and cite ProteinGym only as a zero-shot predictor benchmark |
| 4 | **The benchmark literature's ranking metric inverts model-class ordering** (GB1, identical data: additive ρ 0.495 with precision@100 0.077; pairwise ρ 0.299 with precision@100 0.227) | They never rank model classes by correlation. Their outcome metrics are maximum fitness achieved and fraction reaching the optimum, so they sidestepped the problem rather than exposing it |

### ⚠️ The limitation that must be stated in the abstract, not the appendix

**The failing side is one protein.** All five multi-mutant losses are HIS3. So the defensible
claim is *"modelling beats honest screening on every library we tested whose maximum mutation
order is at most four, and fails on the one library spanning orders 1 to 28"* — not *"modelling
fails above some order threshold"*, which the data cannot support with n = 1 on the failing
side.

What rescues it from being an anecdote is the **matched comparison**: Olson and HIS3 at an
identical pool and an identical budget differ by 40× in opposite directions, so size and budget
are excluded as explanations by construction rather than by regression. The mechanism is also
stated rather than inferred: a pairwise kernel cannot represent order-28 epistasis.

- [ ] **Do not write the paper around a threshold.** Write it around the matched comparison and
      the mechanism, with the order-sorted win rates as support.
- [ ] Say in the abstract that the negative rests on one protein.
- [ ] Check whether any other ProteinGym assay has order_max between 5 and 9, which would give
      the claim a second point. The order-sorted table shows no cells in that bucket, which is
      itself worth reporting as a gap in the benchmark.

**All four are about what the standard benchmarks cannot tell you.** The metric inverts
model-class ranking; the assay composition cannot test design; and because every benchmark
library is a small site-saturation library, mutation-order composition — the thing that
actually decides the outcome — is held constant by construction and so cannot be seen.

## 1.2b Relationship to concurrent work, stated plainly

- **Li et al. 2025** is the foundation. The accounting is theirs. This paper applies it outside
  the regime they could test, and answers a question their Discussion poses.
- **SinhaRoy et al. 2026 (MLDEx)** is concurrent, posted 25 November 2026, and reaches a
  compatible conclusion from a different direction: the ML advantage "diminished with larger
  sets". Their landscapes are also 16 combinatorial ones, so the pool-to-budget boundary is
  outside their design too.
- **One point of genuine disagreement to engage with.** MLDEx reports that at 200 total assays
  zero-shot screening succeeds 56.2 percent of the time against 44.6 percent for MLDE. This
  project found the same prior-beats-measurement effect and **withdrew it**, because it is a
  property of the weak regressor: on TrpB4 the zero-shot prior beats every method given 96
  reads when they use additive one-hot (0.100 against at best 0.072), and loses once they use
  an exact pairwise kernel, where ftMLDE reaches 0.174. That is a substantive contribution to a
  live question and should be in the Results, not the Related Work.

## 1.3 What this paper does not claim

Carried from `claim.md` §1.5 and re-checked against Phases 10 to 13. The first item is
unchanged and absolute. Items 2 and 3 below are rewritten, because the world-model entries
in §1.5 belong to the other paper and must not appear here at all.

1. **No wet-lab validation exists in this project. Nothing here is a biological claim.**
   Every result is computational, computed on already-measured assays. This belongs in the
   introduction as a scope boundary, not in the conclusion as an apology.
2. **This paper makes no claim that any architecture helps.** It makes no architectural claim
   in either direction. The world-model results are a separate submission and the two must
   not be cross-cited as mutual support.
3. **The re-pricing is not a claim that published methods are worse than reported.** The
   finding is that the published *protocol* is mispriced and leaves margin on the table. The
   methods largely do what their papers say within the protocol they were evaluated under.
4. **Deviations from the published setups being compared against must be stated.** One
   encoder (SaProt), ESMFold structures rather than ProteinGym's AlphaFold2 ones, and
   ProteinMPNN run with `--unconditional_probs_only` where Kermut averages ten decodes. All
   three are recorded at the top of `scripts/structure_kernel.py`. Check which of these the
   final table actually depends on, and drop the ones it does not.
5. **"91 of 92" is the multi-mutant tier at pools 5,000 and 20,000 only.** Three
   combinatorial cells at larger pools are losses, two of them on the floor. Never quote the
   figure without its pools.
6. **Phases 9 and 11, which supply most of this paper's evidence, are not pre-registered.**
   Phases 12 and 13 are. This must be stated, not left for a reviewer.

## 1.4 Position relative to existing work

Against the MLDE benchmarking literature and its critiques. **Not** against protein language
models, latent world models or reinforcement learning, which belong to the other paper.

- [ ] Wittmann et al. on MLDE and zero-shot-informed MLDE: the protocol being re-priced.
- [ ] Visani et al.: the critique this project's own re-pricing extends.
- [ ] MULTI-evolve (Tran et al., *Science*): the wet-lab-validated point of comparison that
      sets this paper's ceiling and is why no biological claim is made here.
- [ ] ProteinGym: the benchmark whose composition is the second finding.
- [ ] Kermut and the structure-kernel line: the published setups the comparison deviates
      from, per §1.3 item 4.
- [ ] Check `PREREGISTRATION.md` cross-cutting item 16, the discharged literature re-check.
      It already cost this project two of its four original contributions, so it is the first
      place to look for prior art overlapping this paper.

## 1.5 Running list of assumptions, limitations, unresolved questions

| # | Item | Status |
|---|---|---|
| 1 | All evidence computational; no wet lab | Permanent scope boundary, state up front |
| 2 | Phases 9 and 11 not pre-registered | Must be disclosed |
| 3 | 334 runs with unreadable git provenance, 83 known-dirty | Disclose, or re-run the headline cells clean |
| 4 | Phases 9 to 13 absent from the run ledger; provenance is result JSON, shard logs and commit order | Disclose; do not call the ledger the project's record |
| 5 | `reads` column in both re-pricing tables is an average | **Must fix before anything ships** |
| 6 | Unstable sort reorders table rows between runs | Fix so the paper's table is byte-stable |
| 7 | "One-hot beats embeddings 3 to 6x" is a range over selected cells; one cell is 2.58x | Name one cell, or give the table and a median |
| 8 | Venue is MLBio 2027, merged MLCB + MLSB; no call published | Watch the MLBio Google Group |
| 9 | Submitting this paper anywhere before MLBio forfeits PMLR | Do not pre-submit; preprints are fine |
| 10 | Audience is half structural biology after the merge | Framing, page one |
