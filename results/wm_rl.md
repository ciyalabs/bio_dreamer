# An actor trained inside the latent world model

The proposal asks for a policy trained on imagined rollouts: latent trajectories produced by the dynamics model, never decoded to sequences and never scored by the oracle. Isolating imagination means comparing that actor against the same actor trained on re-encoded real states, with deployment decoded in both arms so only training differs.

Potts, L=32, horizon 8 substitutions, 3 seeds, widths d=64. Cost is in encoder-sequence-equivalents, counted from module parameter shapes; one encoder pass is about 99 dynamics steps.

| arm | d=64 | mean true fitness | mean pct of ref | cost |
|---|---:|---:|---:|---:|
| actor-latent | +4.829 | +4.829 | 0.9995 | 3,614 |
| actor-decoded | +5.042 | +5.042 | 0.9999 | 307,712 |
| actor-direct | +4.903 | +4.903 | 0.9996 | 307,712 |
| search-greedy-dyn | +5.953 | +5.953 | 1.0000 | 4,873 |
| search-greedy-direct | +5.482 | +5.482 | 0.9998 | 4,873 |
| random-screen | +5.098 | +5.098 | 1.0000 | 20,000 |

## What imagination buys, and whether it is worth buying

Imagined training costs 85x less than re-encoded training (3,614 against 307,712 encoder-equivalents) and gives up 0.213 true fitness for it (+4.829 against +5.042), which is 0.43 of the spread across these arms and seeds. So the world model does deliver its promise: nearly the same policy, for a small fraction of the compute.

It is not worth buying. Exact greedy hill-climbing on the reward model alone reaches +5.482 at 4,873 encoder-equivalents, against +5.042 for the best actor. Greedy search is better AND cheaper than the imagined actor, so the thing imagination makes cheap is not a thing worth doing at this scale.

**Random screening is under-credited here.** It is entitled to as many real measurements as the actors spent on training (~206,346 encoder-equivalents), but the reference sample holds only 20,000 variants, so in 3 of 3 cells the draw count is capped by the sample rather than the budget. Its number can therefore only improve, and it already beats the imagined actor.

Reference: best of 20,000 random = +5.098; best measured variant every arm starts from = +4.757.

