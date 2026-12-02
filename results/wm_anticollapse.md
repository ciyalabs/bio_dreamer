# E3 — which anti-collapse mechanism, judged on prediction and rollout?

Registered before the run, **with the selection rule fixed in advance**: a mechanism is preferred only if it improves one-step latent error and rollout and does not cost precision@100. Effective rank and latent variance are diagnostics and are explicitly **not** selection criteria — selecting on rank is the mistake Step 3.2 had to be re-scoped around.

| arm | p@100 | one-step latent MSE | rel. to do-nothing | rollout k=8 | eff. rank ratio | latent var |
|---|---:|---:|---:|---:|---:|---:|
| `direct` | 0.114 | 0.1013 | 1.039 | 1.552 | 0.675 | 0.969 |
| `none` | 0.090 | 0.0005 | 0.984 | 0.944 | 0.598 | 0.672 |
| `sg` | 0.110 | 0.0013 | 0.995 | 0.971 | 0.636 | 0.667 |
| `sg+sigreg` | 0.128 | 0.0047 | 1.006 | 1.025 | 0.534 | 1.013 |
| `ema` | 0.127 | 0.0104 | 1.004 | 1.115 | 0.660 | 0.632 |
| `ema+varcov` | 0.113 | 0.0561 | 0.986 | 1.022 | 0.988 | 1.037 |

## Paired against `direct` on precision@100

- `none` -0.024 (2/9, 1 exact ties, p=0.180)
- `sg` -0.004 (3/9, 1 exact ties, p=0.508)
- `sg+sigreg` +0.014 (7/10, p=0.344)
- `ema` +0.013 (5/7, 3 exact ties, p=0.453)
- `ema+varcov` -0.001 (4/9, 1 exact ties, p=1.000)

## Registered predictions

- **E3.1** — ❌ FAIL: `none` effective_rank_ratio 0.598 against the Step 3.2 bar of 0.5
- **E3.2** — ✅ PASS: `sg` 0.971 against best 0.944 (none), gap +0.027
- **E3.3** — ❌ FAIL: `none` -0.024 (2/9, 1 exact ties, p=0.180); `sg` -0.004 (3/9, 1 exact ties, p=0.508); `sg+sigreg` +0.014 (7/10, p=0.344); `ema` +0.013 (5/7, 3 exact ties, p=0.453); `ema+varcov` -0.001 (4/9, 1 exact ties, p=1.000)

