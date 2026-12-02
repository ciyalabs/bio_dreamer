# Candidate generation when the action space is the full sequence space

Potts landscapes, 20 residues per site, budget **8,000** oracle calls, rounds of 500, warm-started MLP, 2 seeds. Fitness is exact for ANY sequence, so candidates are not restricted to a measured subset — which is the one thing `results/his3_proposal.md` could not vary.

Higher is better; these are Potts energies, compare within a row.

| sites | random | local | mixed |
|---:|---:|---:|---:|
| 16 | +6.083 | +11.258 | **+11.556** |
| 32 | +6.137 | **+13.913** | +13.813 |

On HIS3 all three sources tied at median rank ~8, because the benchmark restricts candidates to 496,137 already-measured variants and a uniform draw over 14 rounds already surfaces ~84 of the true top 100. Here a uniform draw is over 20^L and contains nothing good. A gap that appears here and not there is a property of the EVALUATION, not of the method.

