# Does the learned representation beat one-hot pairwise at precision@100?

Same split, same ridge, same metric for every feature set. Embedding is `westlake-repl_SaProt_650M_AF2` pooled; prior is the registered `MSA_Transformer_ensemble` where ProteinGym covers the landscape and `saprot` where it does not. Train is wild type + all singles + N sampled higher-order variants. Mean of 3 seeds. **The bar is 0.10**, and **`pair` is the baseline to beat.**

### GB1

| N extra | onehot | pair | emb | emb+pair | prior | prior+pair |
|---:|---:|---:|---:|---:|---:|---:|
| 500 | 0.030 | 0.130 | 0.027 | 0.130 | 0.000 | 0.127 |
| 2000 | 0.077 | 0.227 | 0.153 | 0.227 | 0.000 | 0.227 |

### TrpB4

| N extra | onehot | pair | emb | emb+pair | prior | prior+pair |
|---:|---:|---:|---:|---:|---:|---:|
| 500 | 0.080 | 0.143 | 0.050 | **0.147** | 0.000 | 0.140 |
| 2000 | 0.080 | 0.177 | 0.083 | 0.177 | 0.000 | 0.173 |

### TEV

| N extra | onehot | pair | emb | emb+pair | prior | prior+pair |
|---:|---:|---:|---:|---:|---:|---:|
| 500 | **0.180** | 0.137 | 0.123 | **0.140** | 0.103 | **0.140** |
| 2000 | 0.230 | 0.270 | 0.133 | 0.263 | 0.100 | 0.263 |

### ParD3

| N extra | onehot | pair | emb | emb+pair | prior | prior+pair |
|---:|---:|---:|---:|---:|---:|---:|
| 500 | **0.493** | 0.420 | 0.373 | **0.437** | 0.137 | **0.473** |
| 2000 | **0.593** | 0.557 | 0.437 | 0.557 | 0.157 | **0.563** |

**Bold** beats the `pair` baseline on the same row.

