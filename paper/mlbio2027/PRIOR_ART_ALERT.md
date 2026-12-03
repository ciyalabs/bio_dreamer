# ⚠️ Prior-art collision found 2026-12-03 — the contribution must be restated

**Paper:** Li, F.-Z., Yang, J., Johnston, K. E., Gürsoy, E., Yue, Y., Arnold, F. H.
*Evaluation of Machine Learning-Assisted Directed Evolution Across Diverse Combinatorial
Landscapes.* **Cell Systems**, 2025. DOI `10.1016/j.cels.2025.101387`.
Open copy read in full: `par.nsf.gov/servlets/purl/10635592`, saved at
`paper/mlbio2027/pdfs/cels2025_mlde_evaluation.pdf`.

This is from **Frances Arnold's lab** — the same group that published the ftMLDE protocol this
paper set out to re-price, with Yisong Yue as co-corresponding author.

## What they already did, quoted from their Methods

> "The total number of unique variants is given by **n_total = n_sample + n_test**, where
> **n_sample = 19 × n_site + 1 for all strategies**. The number of test variants n_test is 1
> for recomb DE, **96 for top96 recomb DE**, and 0 for single-step DE."
>
> MLDE: "Implemented in two rounds: training-validation round (with n_train = n_total − n_test
> variants) and **testing round (with n_test = 96 variants)**."

And on the comparison itself: ALDE is compared to MLDE "with the same total number of variants
screened."

## Against this paper's claimed contributions

| This paper claimed | Status |
|---|---|
| Equal accounting in **distinct oracle reads** | ❌ **Pre-empted.** `n_total` is exactly that, defined per strategy |
| **The confirmation charge** — a method that nominates unmeasured variants must pay to test them | ❌ **Pre-empted.** `n_test = 96` is charged to MLDE, ftMLDE, ALDE and top96-recomb |
| **Directed evolution charged for every neighbour it evaluates** ("one step on four sites over 20 residues is 76 reads") | ❌ **Pre-empted.** `n_sample = 19 × n_site + 1 for all strategies` is the same accounting |
| **Adaptive rounds beat the one-shot protocol at identical total reads** | ❌ **Pre-empted.** ALDE at n_round = 2, 3, 4 with n_batch = n_total/n_round, compared at matched n_total |
| **One-hot beats PLM embeddings** | ❌ **Largely pre-empted.** One-hot is their main-text encoding; ESM-2 with three pooling options and ESM-2 fine-tuning are in their Supplement |
| **ProteinGym composition: 48 of 68 usable assays contain single mutants only** | ✅ **Survives.** They use 16 bespoke combinatorial landscapes and cite ProteinGym only as a ZS-predictor benchmark |
| **Scale beyond small combinatorial libraries** | ✅ **Survives.** Every one of their 16 landscapes is **three or four sites**. This project spans 4 to 237 variable positions and a 496,137-variant assay |
| **The crossover at pool/budget ≈ 3.3** | ✅ **Survives, and they could not have found it.** At three or four sites the candidate pool never gets large relative to budget, so no crossover exists in their design |
| **Pool-size-over-budget as the governing variable** | ✅ **Survives as a distinct explanation.** They explain variation with six *landscape attributes* (percent active, local optima, epistasis prevalence), not with pool-to-budget |
| **The metric inverts model-class ranking** (ρ 0.495 vs precision@100 0.077 for additive; 0.299 vs 0.227 for pairwise) | ✅ **Survives.** Not addressed by them |

## What this means

**The paper cannot be "the field's protocol is mispriced".** That claim is now false as stated:
one of the field's own leading groups published the honest accounting in Cell Systems in 2025,
and did it carefully.

**What is left is still a paper, and it is a narrower and more defensible one:**

> The honest read accounting established for three- and four-site combinatorial libraries does
> not settle the question for the libraries a real campaign faces. Extending it from 16 small
> landscapes to every ProteinGym assay with more than one substitution per variant — 4 to 237
> variable positions, up to 496,137 measured variants — the model-guided advantage holds in 91
> of 92 multi-mutant cells but **vanishes at a candidate-pool-to-budget ratio of about 3.3**,
> which is a scope condition the small-library regime cannot express. Most of the benchmark
> cannot test this at all: 48 of the 68 assays large enough to use contain single mutants
> only, where there is no epistasis for any model to exploit.

That is an **extension plus a scope condition plus a benchmark-composition critique**, with
Li et al. as the foundation rather than the target.

## Actions, in order

- [ ] **Rewrite §1.1 and §1.2 of `01_scope.md`.** The contribution paragraph and questions 1–3
      are all written against the pre-empted framing.
- [ ] **Cite Li et al. as foundational, prominently, in the introduction.** Not buried in
      related work. A reviewer from that community will know this paper immediately, and the
      only safe position is to build on it visibly.
- [ ] **Drop "the published protocol is mispriced" everywhere**, including from
      `results/claim.md` §A3.2, which states it as the field-level finding.
- [ ] **Re-examine whether the 4.9× adaptive-versus-one-shot result adds anything** over their
      ALDE-versus-MLDE comparison. It may only be a replication at larger scale. If so, report
      it as a replication, which has value, and not as a finding.
- [ ] **Read their Discussion and Supplement** for the ridge-regression and ESM-2 arms before
      claiming anything about model class or representation.
- [ ] **Check the MLDEx preprint** (`2026.11.24.769005`, 557,143 simulated campaigns over 16
      landscapes) for the same collision before rewriting anything.
- [ ] Reconsider whether the remaining contribution still merits a full paper, or whether it is
      better as a focused note on benchmark composition and the pool-to-budget scope condition.

**This is the check working.** The plan put "read Visani et al. and state exactly what it
already established" as item 2 of §2 precisely because this was the risk, and finding it now
costs a rewrite instead of a desk rejection.
