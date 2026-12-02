# E4 — does rollout fidelity decay with sequence length?

Registered before the run. Closes `RESEARCH_PLAN` "What remains" item 11: nine-step rollout holds on a 118-residue protein and collapses on a 735-residue one, and two real proteins differ in everything at once. Here only L varies. `fixed-per-site` scales the training budget with L, to separate *longer* from *fewer reads per position*.

## fixed-budget

| L | reads/site | p@100 | k=1 corr | k=2 corr | k=4 corr | k=8 corr | k=9 corr |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 125.0 | 0.160 | 0.9454 | 0.8990 | 0.8155 | 0.6714 | 0.6306 |
| 64 | 62.5 | 0.113 | 0.9649 | 0.9379 | 0.8705 | 0.7554 | 0.7323 |
| 128 | 31.2 | 0.063 | 0.9779 | 0.9616 | 0.9211 | 0.8463 | 0.8318 |
| 256 | 15.6 | 0.043 | 0.9890 | 0.9770 | 0.9574 | 0.9177 | 0.9102 |

## fixed-per-site

| L | reads/site | p@100 | k=1 corr | k=2 corr | k=4 corr | k=8 corr | k=9 corr |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 125.0 | 0.160 | 0.9454 | 0.8990 | 0.8155 | 0.6714 | 0.6306 |
| 64 | 125.0 | 0.147 | 0.9751 | 0.9485 | 0.9055 | 0.8244 | 0.7945 |
| 128 | 125.0 | 0.103 | 0.9836 | 0.9710 | 0.9466 | 0.8993 | 0.8800 |
| 256 | 125.0 | 0.117 | 0.9926 | 0.9849 | 0.9708 | 0.9355 | 0.9330 |

## Registered predictions

- **E4.1** — ❌ FAIL: k=9 correlation by L under fixed-budget: L=32:0.6306, L=64:0.7323, L=128:0.8318, L=256:0.9102
- **E4.2** — ✅ PASS: VACUOUS -- E4.2 compares the size of E4.1's fall, and the correlation RISES in L under both arms, so there is no fall to compare. The arithmetic resolves only because a rise registers as a negative fall. This is not evidence about reads per site. fall from L=32 to L=256: fixed-budget -0.2796, fixed-per-site -0.3024
- **E4.3** — ✅ PASS: min k=1 correlation 0.9454

