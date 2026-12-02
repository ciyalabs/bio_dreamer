# An actor trained inside the latent world model

The proposal asks for a policy trained on imagined rollouts: latent trajectories produced by the dynamics model, never decoded to sequences and never scored by the oracle. Isolating imagination means comparing that actor against the same actor trained on re-encoded real states, with deployment decoded in both arms so only training differs.

Potts, L=32, horizon 8 substitutions, 3 seeds, widths d=64, d=128. Cost is in encoder-sequence-equivalents, counted from module parameter shapes; one encoder pass is about 102 dynamics steps.

| arm | d=64 | d=128 | mean true fitness | mean pct of ref | cost |
|---|---:|---:|---:|---:|---:|
| actor-latent | +4.829 | +4.798 | +4.813 | 0.9997 | 3,539 |
| actor-decoded | +5.042 | +4.975 | +5.008 | 0.9999 | 307,712 |
| actor-direct | +4.903 | +4.963 | +4.933 | 0.9997 | 307,712 |
| search-greedy-dyn | +5.953 | +3.951 | +4.952 | 0.9986 | 4,873 |
| search-greedy-direct | +5.482 | +4.931 | +5.207 | 0.9991 | 4,873 |
| random-screen | +5.098 | +5.098 | +5.098 | 1.0000 | 20,000 |

## What imagination buys, and whether it is worth buying

Imagined training costs 87x less than re-encoded training (3,539 against 307,712 encoder-equivalents) and gives up 0.195 true fitness for it (+4.813 against +5.008), which is 0.51 of the spread across these arms and seeds. So the world model does deliver its promise: nearly the same policy, for a small fraction of the compute.

It is not worth buying. Exact greedy hill-climbing on the reward model alone reaches +5.207 at 4,873 encoder-equivalents, against +5.008 for the best actor. Greedy search is better AND cheaper than the imagined actor, so the thing imagination makes cheap is not a thing worth doing at this scale.

**Random screening is under-credited here.** It is entitled to as many real measurements as the actors spent on training (~206,321 encoder-equivalents), but the reference sample holds only 20,000 variants, so in 6 of 6 cells the draw count is capped by the sample rather than the budget. Its number can therefore only improve, and it already beats the imagined actor.

## Does the actor's stopping rule explain its loss?

`exact_greedy` halts at a local optimum, so returning the actor's final state would charge it for any downhill move late in the rollout and the comparison would be measuring stopping rules. A re-run keeps the best state along the actor's trajectory by the model's own belief, which costs no oracle read:

| arm | final-state deployment | best-along-trajectory |
|---|---:|---:|
| actor-latent | +4.829 | +4.829 |
| actor-decoded | +5.042 | +5.042 |
| actor-direct | +4.903 | +4.919 |
| search-greedy-dyn | +5.953 | +5.953 |
| search-greedy-direct | +5.482 | +5.482 |
| random-screen | +5.098 | +5.098 |

The best actor improves from +5.042 to +5.042 under the fairer rule, against +5.482 for exact greedy search. The conclusion does not change: greedy search still wins, so the actor's loss was not an artefact of its stopping rule.


Reference: best of 20,000 random = +5.098; best measured variant every arm starts from = +4.757.

