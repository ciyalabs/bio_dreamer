# E5 — is the anchor's harm carried by the encoder gradient?

Registered before the run. Phase 12 ruled out both mechanisms this project proposed for the inverse anchor's cost and named exactly one arm that would separate what remains: train the head on latents detached at **both** ends, so the anchor's gradient never reaches the encoder. `test_detaching_both_ends_denies_the_encoder_the_anchors_gradient` verifies the intervention does what it claims, for both head types.

| arm | encoder sees anchor gradient | p@100 | Δ vs `direct` | cells won | sign p | inverse acc (pos / res) |
|---|---|---:|---:|---:|---:|---:|
| `direct` | — | 0.114 | — | — | — | 0.0311 / 0.0506 |
| `inv` | yes | 0.065 | -0.049 | 0/9 | 0.004 | 0.0307 / 0.0542 |
| `inv-pp` | yes | 0.077 | -0.037 | 1/9 | 0.039 | 0.9242 / 0.8994 |
| `inv-detach` | no | 0.114 | +0.000 | 0/0 (10 identical) | — | 0.0369 / 0.6241 |
| `inv-pp-detach` | no | 0.114 | +0.000 | 0/0 (10 identical) | — | 0.9327 / 0.9252 |

chance for the inverse head: 0.0312 position, 0.0500 residue

## Registered predictions

- **E5.1** — ✅ PASS: `inv-pp-detach` − `direct` = +0.0000 over 10 cells; 10 of 10 cells are NUMERICALLY IDENTICAL to `direct`; against the registered bar of −0.010
- **E5.3** — ✅ PASS: `inv-detach` − `direct` = +0.0000 over 10 cells; 10 of 10 cells are NUMERICALLY IDENTICAL to `direct`; against the registered bar of −0.010
- **E5.2** — ✅ PASS: `inv-pp-detach` held-out position accuracy 0.9327 (chance 0.0312) against the registered bar of 0.5

## Not registered: the anchor's gradient degrades the anchor's own task

This was not one of the three predictions and is reported as a measurement, not a claim about mechanism. Holding the head architecture, the data and the pooling fixed, and varying **only** whether the anchor's gradient reaches the encoder:

| pooled inverse head | position accuracy | residue accuracy |
|---|---:|---:|
| `inv` — gradient reaches the encoder | 0.0307 | 0.0542 |
| `inv-detach` — gradient cut | 0.0369 | 0.6241 |
| chance | 0.0312 | 0.0500 |

The residue half goes from chance to 0.624 in 10 of 10 cells (range 0.47–0.78) when the gradient is cut. **Letting the anchor reshape the encoder is what makes the anchor's own residue task unlearnable**, not the mean pooling.

This refines Step 10.4's account rather than contradicting it, and splits it in two:

- **Position** is unlearnable from the pooled latent either way (0.0307 attached, 0.0369 cut, chance 0.0312). Averaging over the sites destroys it, exactly as the probe said.
- **Residue** is learnable from the pooled latent — but only when the anchor is not allowed to reshape the encoder. Pooling was not what stopped it.

The same direction appears in the per-position pair, smaller: `inv-pp-detach` 0.9252 against `inv-pp` 0.8994 on residue, and 0.9327 against 0.9242 on position. In both head types cutting the gradient **improves the anchor's own task**, which is a self-defeating dynamic and is the one thing here worth following up.

