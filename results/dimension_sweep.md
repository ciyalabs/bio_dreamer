# At how many variable sites does planning beat measuring?

Potts landscapes, 20 residues per site, coupling strength 1.0, a fixed budget of 2000 oracle reads, and a synthetic surrogate held at a target Spearman so that the cost of SEARCH is separated from the cost of LEARNING. Mean of 5 seeds. Higher is better; these are Potts energies, not fitnesses, so compare within a row.

A greedy step costs `n_sites x 19` reads. The lookahead planner pays 1.

| sites | reads per greedy step | ρ | greedy | lookahead | sample-topB | winner |
|---:|---:|---:|---:|---:|---:|---|
| 4 | 76 | 0.50 | **+5.599** | +5.508 | +5.493 | greedy |
| 4 | 76 | 0.80 | +5.599 | **+5.661** | +5.539 | lookahead |
| 4 | 76 | 0.95 | +5.599 | **+5.813** | +5.539 | lookahead |
| 8 | 152 | 0.50 | **+7.302** | +6.489 | +5.481 | greedy |
| 8 | 152 | 0.80 | +7.302 | **+8.001** | +5.485 | lookahead |
| 8 | 152 | 0.95 | +7.302 | **+8.399** | +5.485 | lookahead |
| 16 | 304 | 0.50 | **+6.950** | +6.450 | +5.678 | greedy |
| 16 | 304 | 0.80 | +6.950 | **+8.510** | +5.716 | lookahead |
| 16 | 304 | 0.95 | +6.950 | **+11.442** | +5.716 | lookahead |
| 32 | 608 | 0.50 | +3.133 | **+5.511** | +5.278 | lookahead |
| 32 | 608 | 0.80 | +3.133 | **+8.643** | +5.396 | lookahead |
| 32 | 608 | 0.95 | +3.133 | **+13.038** | +5.396 | lookahead |
| 64 | 1216 | 0.50 | +0.867 | +4.753 | **+5.314** | sample-topB |
| 64 | 1216 | 0.80 | +0.867 | **+6.305** | +5.314 | lookahead |
| 64 | 1216 | 0.95 | +0.867 | **+13.466** | +5.314 | lookahead |

