# Stale shards, quarantined 2026-12-03

These eight shards were produced by a version of `scripts/crossover_real.py` that **predates
the `random-screen-fair` method**. Because `run_methods` draws from a single RNG consumed
sequentially across methods, adding a method shifts the stream for every method after it, so
these rows are a different experiment from the rest of the study despite carrying identical
(assay, pool, budget, seed, method, model) keys.

They were found by E-C, the clean-tree reproduction registered in `PREREGISTRATION.md`
Amendment 2026-12-03 (b). C1 predicted every shared row would match to six decimals. It failed
on 28 of 312 shared cells, confined to exactly two assays, and the deviations reached 0.81
against 0.03. The pipeline itself is deterministic: the same configuration run twice agrees to
every digit, and the re-run agrees with itself while the committed rows disagree with both.

Two consequences made quarantining them necessary rather than optional.

1. They carry the **matched-pool comparison** at a pool of 80,000 and a budget of 1,536 that
   the paper was built around, so a headline number came from mixed code versions.
2. They lack `random-screen-fair`, which is the strictly honest screening denominator the sign
   test relies on, so for these cells the merger silently fell back to `random-screen`, a
   different baseline.

They are kept rather than deleted because they are the provenance record of what was reported
before the correction. **They are outside the `results/crossover_real*.json` glob, so no report
reads them.** Do not move them back.

Replacements were re-run with the current code at the identical configuration, recorded in
`results/crossover_real_*pool*.json`.
