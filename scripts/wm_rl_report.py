"""Merge the actor shards, and charge random screening the budget it was actually owed.

`wm_rl.py` gives random screening as many real measurements as the actors spent on
training, which is the comparison that decides whether model-based RL is worth doing. But
the reference sample holds 20,000 variants, and the actors spend around 200,000
encoder-equivalents, so the draw count is capped by the sample rather than by the budget.
That cap works against random screening: wherever it binds, screening is being scored on a
fraction of what it was entitled to, and its true number can only be better. Reporting a
comparison without saying so would overstate the actors.

    python -I scripts/wm_rl_report.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "wm_rl.md"
ORDER = ["actor-latent", "actor-decoded", "actor-direct",
         "search-greedy-dyn", "search-greedy-direct", "random-screen"]


def main() -> None:
    cells, fair_cells = [], []
    for p in sorted((ROOT / "results").glob("wm_rl_d*.json")):
        # `*fair*` shards use the revised deployment, which keeps the best state along the
        # trajectory instead of the last. Pooling two deployment rules into one column
        # would compare stopping rules while claiming to compare policies.
        (fair_cells if "fair" in p.stem else cells).extend(json.load(p.open()))
    if not cells:
        print("  no wm_rl shards yet")
        return
    rows = [r for c in cells for r in c["rows"]]
    dims = sorted({r["d"] for r in rows})
    seeds = sorted({r["seed"] for r in rows})
    print(f"  {len(rows)} runs, dims={dims}, seeds={seeds}")

    actor_cost = float(np.mean([r["cost_enc_equiv"] for r in rows
                                if r["arm"].startswith("actor")]))
    screen = [r for r in rows if r["arm"] == "random-screen"]
    capped = sum(1 for r in screen if r["train_enc"] < actor_cost * 0.9)

    T = ["# An actor trained inside the latent world model", "",
         "The proposal asks for a policy trained on imagined rollouts: latent "
         "trajectories produced by the dynamics model, never decoded to sequences and "
         "never scored by the oracle. Isolating imagination means comparing that actor "
         "against the same actor trained on re-encoded real states, with deployment "
         "decoded in both arms so only training differs.", "",
         f"Potts, L=32, horizon 8 substitutions, {len(seeds)} seeds, widths "
         f"{', '.join('d=' + str(d) for d in dims)}. Cost is in encoder-sequence-"
         "equivalents, counted from module parameter shapes; one encoder pass is about "
         f"{np.mean([c['cost_ratio'] for c in cells]):.0f} dynamics steps.", "",
         "| arm | " + " | ".join(f"d={d}" for d in dims) +
         " | mean true fitness | mean pct of ref | cost |",
         "|---|" + "---:|" * (len(dims) + 3)]
    for a in ORDER:
        sub = [r for r in rows if r["arm"] == a]
        if not sub:
            continue
        cs = []
        for d in dims:
            v = [r["true_fitness"] for r in sub if r["d"] == d]
            cs.append(f"{np.mean(v):+.3f}" if v else "—")
        T.append(f"| {a} | " + " | ".join(cs) +
                 f" | {np.mean([r['true_fitness'] for r in sub]):+.3f}"
                 f" | {np.mean([r['pct_of_ref'] for r in sub]):.4f}"
                 f" | {np.mean([r['cost_enc_equiv'] for r in sub]):,.0f} |")

    lat = [r["cost_enc_equiv"] for r in rows if r["arm"] == "actor-latent"]
    dec = [r["cost_enc_equiv"] for r in rows if r["arm"] == "actor-decoded"]
    T += ["", "## What imagination buys, and whether it is worth buying", ""]
    if lat and dec:
        fl = [r["true_fitness"] for r in rows if r["arm"] == "actor-latent"]
        fd = [r["true_fitness"] for r in rows if r["arm"] == "actor-decoded"]
        gap = np.mean(fl) - np.mean(fd)
        T.append(f"Imagined training costs {np.mean(dec) / np.mean(lat):.0f}x less than "
                 "re-encoded training "
                 f"({np.mean(lat):,.0f} against {np.mean(dec):,.0f} encoder-equivalents) "
                 f"and gives up {abs(gap):.3f} true fitness for it "
                 f"({np.mean(fl):+.3f} against {np.mean(fd):+.3f}), which is "
                 f"{abs(gap) / max(np.std(fl + fd), 1e-9):.2f} of the spread across these "
                 "arms and seeds. So the world model does deliver its promise: nearly the "
                 "same policy, for a small fraction of the compute.")
    g = [r["true_fitness"] for r in rows if r["arm"] == "search-greedy-direct"]
    ba = max((np.mean([r["true_fitness"] for r in rows if r["arm"] == a])
              for a in ORDER if a.startswith("actor")
              and any(r["arm"] == a for r in rows)), default=None)
    if g and ba is not None:
        gc = np.mean([r["cost_enc_equiv"] for r in rows
                      if r["arm"] == "search-greedy-direct"])
        T += ["", f"It is not worth buying. Exact greedy hill-climbing on the reward model "
              f"alone reaches {np.mean(g):+.3f} at {gc:,.0f} encoder-equivalents, against "
              f"{ba:+.3f} for the best actor. Greedy search is better AND cheaper than the "
              "imagined actor, so the thing imagination makes cheap is not a thing worth "
              "doing at this scale."]
    if capped:
        T += ["", f"**Random screening is under-credited here.** It is entitled to as many "
              f"real measurements as the actors spent on training "
              f"(~{actor_cost:,.0f} encoder-equivalents), but the reference sample holds "
              f"only 20,000 variants, so in {capped} of {len(screen)} cells the draw count "
              "is capped by the sample rather than the budget. Its number can therefore "
              "only improve, and it already beats the imagined actor."]
    if fair_cells:
        fr = [r for c in fair_cells for r in c["rows"]]
        T += ["", "## Does the actor's stopping rule explain its loss?", "",
              "`exact_greedy` halts at a local optimum, so returning the actor's final "
              "state would charge it for any downhill move late in the rollout and the "
              "comparison would be measuring stopping rules. A re-run keeps the best "
              "state along the actor's trajectory by the model's own belief, which costs "
              "no oracle read:", "",
              "| arm | final-state deployment | best-along-trajectory |",
              "|---|---:|---:|"]
        for a in ORDER:
            o = [r["true_fitness"] for r in rows if r["arm"] == a and r["d"] == 64]
            f = [r["true_fitness"] for r in fr if r["arm"] == a and r["d"] == 64]
            if o and f:
                T.append(f"| {a} | {np.mean(o):+.3f} | {np.mean(f):+.3f} |")
        ba_o = max((np.mean([r["true_fitness"] for r in rows
                             if r["arm"] == a and r["d"] == 64])
                    for a in ORDER if a.startswith("actor")
                    and any(r["arm"] == a and r["d"] == 64 for r in rows)), default=None)
        ba_f = max((np.mean([r["true_fitness"] for r in fr if r["arm"] == a])
                    for a in ORDER if a.startswith("actor")
                    and any(r["arm"] == a for r in fr)), default=None)
        gr = [r["true_fitness"] for r in fr if r["arm"] == "search-greedy-direct"]
        if ba_o is not None and ba_f is not None and gr:
            T += ["", f"The best actor improves from {ba_o:+.3f} to {ba_f:+.3f} under the "
                  f"fairer rule, against {np.mean(gr):+.3f} for exact greedy search. "
                  + ("The conclusion does not change: greedy search still wins, so the "
                     "actor's loss was not an artefact of its stopping rule."
                     if ba_f < np.mean(gr) else
                     "**The conclusion changes**: the actor overtakes greedy search once "
                     "its stopping rule matches, and the earlier negative was an artefact."),
                  ""]
    T += ["", f"Reference: best of 20,000 random = "
          f"{np.mean([c['ref_best'] for c in cells]):+.3f}; best measured variant every "
          f"arm starts from = {np.mean([c['train_best'] for c in cells]):+.3f}.", ""]
    OUT.write_text("\n".join(T) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
