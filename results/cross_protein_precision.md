# Does the encoder transfer across proteins, where one-hot cannot?

Embedding `westlake-repl_SaProt_650M_AF2` pooled; prior `MSA_Transformer_ensemble` or `saprot`. Transfer arms train on the other landscapes with fitness z-scored per landscape; local arms train on the held-out protein's own singles + 2000 higher-order variants. **Every arm is scored on the same test rows.** Mean of 3 seeds. **`pair-local` is the bar** -- a campaign can always measure its own target instead of transferring.

| held out | prior | emb-transfer | emb-xfer+prior | pair-local | emb-local |
|---|---:|---:|---:|---:|---:|
| GB1 | 0.000 | 0.043 | 0.043 | 0.227 | 0.153 |
| TrpB4 | 0.000 | 0.000 | 0.000 | 0.177 | 0.083 |
| TEV | 0.100 | 0.000 | 0.140 | 0.270 | 0.133 |
| ParD3 | 0.157 | 0.143 | 0.217 | 0.557 | 0.437 |

**Bold** beats `pair-local` on the same row.

Global Spearman on the same runs, for contrast with the precision above:

| held out | prior | emb-transfer | emb-xfer+prior | pair-local | emb-local |
|---|---:|---:|---:|---:|---:|
| GB1 | 0.170 | 0.122 | 0.164 | 0.299 | 0.474 |
| TrpB4 | 0.212 | 0.048 | 0.165 | 0.207 | 0.184 |
| TEV | 0.190 | 0.088 | 0.173 | 0.169 | 0.202 |
| ParD3 | 0.493 | 0.516 | 0.581 | 0.938 | 0.829 |

