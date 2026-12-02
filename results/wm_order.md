# E1 — does a mutation-conditioned latent model generalise to unseen mutation orders?

Registered in `PREREGISTRATION.md` Amendment 2026-12-02 (c) **before the run**. `results/claim.md` row 11 named this as the one experiment that would change the project's answer: *a surrogate that beats ridge+count by more than +0.019 on held-out order ≥ 3*. Training sees orders 1–2 only.

## HIS3 (primary — real misspecification)

| arm | order 3 | order 4 | order 5-6 | order 7-8 | order 9-28 | mean ρ |
|---|---:|---:|---:|---:|---:|---:|
| `additive` | +0.487 | +0.542 | +0.549 | +0.504 | +0.403 | +0.497 |
| `additive+count` | +0.491 | +0.547 | +0.558 | +0.516 | +0.433 | +0.509 |
| `kernel-order2` | +0.428 | +0.448 | +0.411 | +0.387 | +0.298 | +0.394 |
| `direct` | +0.364 | +0.401 | +0.420 | +0.409 | +0.389 | +0.397 |
| `dyn` | +0.373 | +0.413 | +0.410 | +0.394 | +0.376 | +0.393 |
| `dyn-pp` | +0.355 | +0.385 | +0.374 | +0.332 | +0.299 | +0.349 |
| `inv-pp` | +0.284 | +0.314 | +0.295 | +0.281 | +0.291 | +0.293 |
| `sig0.1` | +0.415 | +0.456 | +0.464 | +0.444 | +0.404 | +0.437 |
| `all-pp` | +0.393 | +0.422 | +0.403 | +0.365 | +0.322 | +0.381 |

### E1.1 — the bar `results/claim.md` row 11 set

best world-model arm beats `additive+count` by > +0.019 in 0 of 5 seeds; per-seed margins -0.053(sig0.1), -0.053(sig0.1), -0.059(direct), -0.012(direct), -0.075(sig0.1)

### E1.2 — does composing the transition degrade with order?

rollout error vs the fixed reference by order: 3=0.729, 4=0.703, 5-6=0.709, 7-8=0.891, 9-28=1.118

### E1.3 — per-position versus broadcast dynamics

`dyn-pp` +0.349 vs `dyn` +0.393

## Potts (control — an order-2 kernel is correctly specified here)

| arm | order 3 | order 4 | order 5-6 | order 7-8 | order 9-28 | mean ρ |
|---|---:|---:|---:|---:|---:|---:|
| `additive` | +0.974 | +0.961 | +0.941 | +0.913 | +0.702 | +0.898 |
| `additive+count` | +0.974 | +0.961 | +0.941 | +0.913 | +0.702 | +0.898 |
| `kernel-order2` | +0.980 | +0.968 | +0.951 | +0.928 | +0.704 | +0.906 |
| `direct` | +0.896 | +0.869 | +0.827 | +0.774 | +0.476 | +0.768 |
| `dyn` | +0.943 | +0.917 | +0.879 | +0.831 | +0.541 | +0.822 |
| `dyn-pp` | +0.957 | +0.933 | +0.899 | +0.851 | +0.557 | +0.839 |
| `inv-pp` | +0.639 | +0.596 | +0.559 | +0.507 | +0.287 | +0.518 |
| `sig0.1` | +0.957 | +0.933 | +0.899 | +0.850 | +0.560 | +0.840 |
| `all-pp` | +0.598 | +0.560 | +0.506 | +0.451 | +0.261 | +0.475 |


## Addendum — the step-matched arms (E1.4, E1.5)

E1 fixed *epochs*, not optimiser steps: HIS3's 1,643 order-<=2 variants give 2,800 steps where the Potts control gets 6,400, against closed-form baselines that are not under-trained at all. The confound runs **toward** the registered conclusion, so the original arms are kept and a step-matched set at `BD_STEPS=6400` is reported beside them. Registered in the E1 addendum before these arms ran, including the declared narrowing to **d = 128 only**.

| arm | order 3 | order 4 | order 5-6 | order 7-8 | order 9-28 | mean rho (6,400 steps) | mean rho (2,800, d=128) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `additive` | +0.487 | +0.542 | +0.549 | +0.504 | +0.403 | +0.497 | — |
| `additive+count` | +0.491 | +0.547 | +0.558 | +0.516 | +0.433 | +0.509 | — |
| `kernel-order2` | +0.428 | +0.448 | +0.411 | +0.387 | +0.298 | +0.394 | — |
| `direct` | +0.249 | +0.284 | +0.264 | +0.237 | +0.224 | +0.252 | +0.352 |
| `dyn` | +0.396 | +0.448 | +0.489 | +0.475 | +0.450 | +0.452 | +0.332 |
| `dyn-pp` | +0.331 | +0.363 | +0.348 | +0.339 | +0.307 | +0.338 | +0.264 |
| `inv-pp` | +0.208 | +0.223 | +0.216 | +0.188 | +0.201 | +0.207 | +0.219 |
| `sig0.1` | +0.407 | +0.442 | +0.453 | +0.436 | +0.352 | +0.418 | +0.424 |
| `all-pp` | +0.351 | +0.375 | +0.346 | +0.304 | +0.233 | +0.322 | +0.386 |

at 6,400 steps (d=128 only, as declared): best world-model arm beats `additive+count` by > +0.019 in 0 of 5 seeds; per-seed margins -0.081(direct), +0.016(sig0.1), -0.049(dyn), -0.034(sig0.1), -0.036(dyn-pp)

`direct` mean rho on order >= 3: +0.2517 at 6,400 steps vs +0.3516 at 2,800 steps (both d=128); the 2,800-step figure over both widths is +0.3967

