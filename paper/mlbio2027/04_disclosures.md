> # ⚠️ PARTLY SUPERSEDED 2026-12-03 — read `MLCB_2027_paper_preparation_plan.md` §4 first
>
> §4a's draft paragraph says the experiments reported here were not pre-registered. After the
> combination into one paper that is true only of the paper's §6, the benchmark-limitations
> section. The paper's spine, §5, **is** pre-registered, with 21 predictions committed before
> any result file existed, 13 holding and 8 failing. §4b and §4c still apply as written, with
> one addition: the headline cells of the paper's §6 were re-run after a registered
> reproduction check found eight version-mixed shards, which moved the matched-pool gap from
> 40× to 14×.

# §4 Disclosures — pre-registration status, provenance, and the protocol

Deliverable for §4 of the plan. Written as paper-ready text for the Limitations section and
the reproducibility statement, not as notes.

## 4a. Pre-registration status

**Draft text for the paper.**

> The experiments reported here were not pre-registered. This project maintains a
> pre-registration document with dated amendments, and the phases supplying this paper's
> evidence were written alongside their runs rather than before them. Two later phases of the
> same project were pre-registered, with the predictions committed before any result file
> existed and the commit order available as evidence, but those phases concern a different
> question and are reported separately. We state this because the distinction is not visible
> from the results and a reader cannot infer it.

**Why it matters less here than it would elsewhere, which the paper may also say.** This paper
re-prices published methods under an accounting rule fixed in advance of the comparison. It
makes no claim that depends on the order in which a hypothesis and its test were written
down. A negative result about one's own method is the case where prediction order carries
real weight, and that is the other paper.

- [ ] Check the final phrasing against `plan.yaml`'s `honesty:` fields so the paper and the
      repository say the same thing.
- [ ] Do not claim pre-registration for anything in this paper, including by implication
      through phrases like "as predicted".

## 4b. Provenance and reproducibility

**Draft text for the paper.**

> **Run provenance.** Results were produced by standalone scripts writing JSON under
> `results/`, with per-shard stdout retained alongside. An experiment tracker covers earlier
> phases of the project and does not cover the runs reported here, so for these results the
> record is the result JSON, the shard logs, and the commit history, rather than the tracker.
> We state this rather than describing the tracker as the project's record.
>
> **Working-tree cleanliness.** The tracker flags runs made from a dirty working tree. A
> defect in how cleanliness was detected, fixed partway through the project, caused a clean
> tree to be recorded as dirty for every run before that fix. Reading the flag at face value
> therefore overstates the problem. The accurate split is 334 runs whose provenance cannot be
> determined either way, 83 runs genuinely made from a dirty tree, and 1,393 clean.

- [ ] **Decide whether to re-run this paper's headline cells on a clean tree.** The headline
      cells are the crossover runs. Re-running them clean removes this caveat from the
      paper's main table rather than disclosing it, which is the better outcome if the
      compute is affordable. Estimate the cost before deciding.
- [ ] State code and data availability accurately. TMLR takes supplementary material up to
      100 MB as PDF or ZIP, anonymized. Bundle the scripts, the result JSON and the shard
      logs; do not promise a public repository in the submitted version, because a named
      repository link breaks double blind.

## 4c. The equal-read protocol, stated precisely

This is the paper's methodological core and needs a definition a reader can apply, not a
description. **Draft text.**

> **Protocol.** Each method receives a budget B of distinct oracle reads. A read is one
> variant whose fitness is revealed. A method may spend its budget however it likes, in one
> round or adaptively. At the end it nominates 100 variants, and it is scored on
> precision@100 against the true top 100 of the candidate pool it ranked.
>
> **The confirmation charge.** A method that nominates variants it has not measured has not
> yet delivered a protein; the nominations must still be made and assayed. We therefore
> report, for every method and budget, both the reads spent and the total reads to deliver,
> which adds 100 for such methods. Screening and directed evolution nominate variants they
> have already measured and pay no confirmation charge.
>
> **Directed evolution is charged for every neighbour it evaluates.** A single greedy step on
> a library of four sites over twenty residues evaluates 76 neighbours and therefore costs 76
> reads. A directed-evolution baseline reported as "given 100 evaluations" has taken one step
> and a fraction of a second.

**Verified figures for this section.** All reads columns in the re-pricing tables are now
per budget, after a defect that printed the mean across budgets was fixed. At B = 1,536 on
GB1 the exact pairwise kernel with 16 adaptive rounds spends **1,636** total reads to reach
precision@100 of **0.710**, while random screening spends **1,536** to reach **0.010**.

- [ ] Carry the project's standing rules into the paper where they apply: report the additive
      null with its margin and model-null correlation on every epistasis claim; report the
      dead fraction and reliability ceiling with any non-additive figure; no headline number
      from a single seed.
- [ ] Describe the leakage firewall and the two-instance rule, since GB1 appears both as
      training data and as a benchmark elsewhere in the project.

## 4d. Statistical reporting

- [x] Ratio of means, never mean of ratios. This project published a 4.5x figure that was a
      mean of ratios over two seeds, one with a 0.010 denominator; the honest number was
      2.2x.
- [x] Ratios reported as win rates over all matched cells plus a median, not as ranges. The
      "3-6x" embedding comparison became "21 of 24 cells, median 2.5x" under this rule.
- [x] Small-denominator cells flagged. `crossover_real.md` marks them with a dagger; keep the
      convention in the paper.
- [ ] Exact ties excluded from any sign test rather than counted as losses.
- [ ] Seeds, run counts and uncertainty reported for every headline number.
- [ ] State that the 246-cell sign test counts a 0.000 against 0.000 cell as a loss, which is
      conservative, and say so rather than letting a reader discover it.
