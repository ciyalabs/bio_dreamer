# §1 Scope — MLBio 2027 benchmark paper

Deliverable for §1 of `MLCB_2027_paper_preparation_plan.md`. Numbers here are only those
ticked in the plan's §5 verification table. Prose is draft, not final, and does not yet
follow the plan's punctuation rules.

## 1.1 The problem and the contribution, in one paragraph

Machine-learning-guided directed evolution is evaluated with a protocol that charges its
methods unequally. A model-based method nominates variants that have not been measured, so
delivering a protein costs the nomination budget plus the reads needed to confirm the
nominations, while a screening or directed-evolution baseline nominates variants it has
already measured and is charged nothing further. Published comparisons do not make this
adjustment, and they also allow a directed-evolution baseline "given 100 evaluations" to
have taken a single 76-read step on a four-site library. We re-price published MLDE methods
under an accounting in which every method is charged the same number of distinct oracle
reads and every method pays for confirming what it nominates. The published advantage does
not shrink under honest accounting, it grows, and the ranking changes: adaptive rounds beat
the standard one-shot protocol by 4.9 times at identical total reads, one-hot features beat
protein-language-model embeddings, and an exact pairwise kernel more than doubles the
additive ceiling. Separately, we show that benchmark composition hides most of this, because
48 of the 68 ProteinGym assays large enough to use contain single mutants only, where no
model can exploit epistasis and precision@100 measures variant-effect ranking rather than
design.

## 1.2 The questions this paper settles

Phrased as settled questions rather than hypotheses, because the experiments are complete.

1. Does the published MLDE advantage survive equal oracle-read accounting? **Yes, and it
   grows.** 227 of 246 (assay, pool, budget) cells favour the model against the strictly
   honest screening denominator, p = 1e-46.
2. Does honest accounting change which methods look best? **Yes.** Adaptive rounds beat
   one-shot 4.9x at identical total reads (GB1, B = 1,536, exact pairwise kernel: 0.710
   against 0.146, both at the same budget).
3. Does the model class or the representation matter more? **The model class.** An exact
   pairwise kernel reaches 0.710 where additive one-hot reaches 0.320, and one-hot beats
   PLM embeddings throughout. *(Exact comparison cell to be named per the plan's §5 item.)*
4. What bounds the advantage? **Candidate-pool size over measurement budget, library
   mutation-order composition, and model class.** Not the size of the variable region, which
   predicts absolute difficulty weakly and tier-dependently and the advantage hardly at all.
   *(Row pending re-verification.)*
5. Where does the advantage vanish? **At pool/budget around 3.3**, located by the single
   multi-mutant loss: HIS3 at a 20,000 pool and B = 6,144, 0.170 against 0.310, with
   screening having measured 31 percent of the pool.
6. What does benchmark composition hide? **That most of the benchmark cannot test the
   claim.** 48 of 68 usable assays are single mutants only; ten are doubles; ten are
   genuinely combinatorial.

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
