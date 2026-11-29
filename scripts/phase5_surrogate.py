"""How accurate must the world model be for planning to beat greedy? — Phase 5.

`scripts/phase5_synthetic.py` charges the planner one true fitness read per tree
node. That is the right way to ask "is tree search better than hill-climbing per
laboratory measurement", and the answer there is a clear no. But it is **not the
economy H4 runs in**, and conflating the two would make Phase 5 answer a question
nobody asked.

H4's planner searches a *learned world model*, which is free to query, and spends
its B true evaluations only on the candidates it finally proposes. Under that
economy the budget does not limit search at all; it limits verification. The
thing that limits the planner is the **model's error**.

So this measures the quantity H4 actually turns on:

    given a surrogate with a known accuracy, how much true fitness does
    model-based proposal recover, against greedy spending the same B on the
    real oracle?

Search error is deliberately removed. The planner takes the exact top-B of the
surrogate by enumeration, which is perfect planning inside an imperfect model.
Whatever this reports is therefore an **upper bound** on what any search
algorithm could achieve with a model of that accuracy -- including a well-tuned
MCTS. If the bound is below greedy, no amount of planner engineering rescues H4
at that model accuracy, and that is worth knowing before the held-out landscapes
are spent rather than after.

The surrogate's error is a **fixed random field**, not fresh noise per query: a
model is wrong in the same way every time you ask it the same question, and
re-sampling the error per call would let averaging wash it out and quietly
flatter the planner.

Also reported: the over-optimism of the proposals, which is the premise of Step
6.1's trust region -- the optimiser finds precisely the points where the
surrogate is wrong in the favourable direction.

Run:  .venv/bin/python -u scripts/phase5_surrogate.py
Out:  results/phase5_surrogate.json
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from biodreamer.eval.baselines import BudgetExhausted, CountingOracle, GreedyWalk
from biodreamer.eval.potts import PottsLandscape

OUT = Path("results/phase5_surrogate.json")

D = 12
EPISTASIS = 0.3
SEEDS = list(range(10))
BUDGETS = [10, 30, 100, 300]
# Surrogate error as a multiple of the landscape's own fitness sd.
NOISE = [0.0, 0.05, 0.1, 0.2, 0.35, 0.5, 1.0, 2.0]


def _draw(seed: int):
    p = PottsLandscape.random(n_sites=D, n_residues=2, coupling_strength=1.0, seed=seed)
    return p.calibrated_to(EPISTASIS).to_landscape()


def _greedy_gain(ls, budget: int, seed: int) -> tuple[float, float]:
    _, opt = ls.global_optimum()
    wt_f = ls.wild_type_fitness()
    o = CountingOracle(ls, budget=budget)
    try:
        o(ls.wild_type)
        GreedyWalk(max_steps=20, restarts=5, seed=seed).propose(ls, 10**9, o)
    except BudgetExhausted:
        pass
    _, best = o.best()
    return (best - wt_f) / (opt - wt_f), float(abs(best - opt) < 1e-9)


def main() -> None:
    rows = []
    print(f"d={D}, epistasis={EPISTASIS}, {len(SEEDS)} landscapes")
    print("'planner' = exact top-B of the surrogate (perfect search, imperfect model)\n")

    for budget in BUDGETS:
        greedy = [_greedy_gain(_draw(s), budget, s) for s in SEEDS]
        g_gain = float(np.mean([a for a, _ in greedy]))
        g_hit = float(np.mean([b for _, b in greedy]))
        print(f"--- B = {budget}   greedy: gain {g_gain:.3f}  hit {g_hit:.2f} ---")
        print(f"{'noise':>7} {'spearman':>9} {'gain':>7} {'hit':>6} {'margin':>8} "
              f"{'over-optimism':>14}")

        for rho in NOISE:
            gains, hits, rhos, opts = [], [], [], []
            for seed in SEEDS:
                ls = _draw(seed)
                y = ls.fitness
                _, opt = ls.global_optimum()
                wt_f = ls.wild_type_fitness()

                rng = np.random.default_rng(10_000 + seed)
                err = rng.normal(0.0, rho * float(np.std(y)), size=len(y))
                surrogate = y + err

                # rank correlation of the surrogate with the truth: the number a
                # Phase 6 report would actually have in hand about its model
                from scipy.stats import spearmanr

                rhos.append(float(spearmanr(surrogate, y).statistic))

                # perfect planning inside the model: the exact top-B
                top = np.argsort(surrogate)[::-1][:budget]
                true_of_top = y[top]
                best = float(true_of_top.max())
                gains.append((best - wt_f) / (opt - wt_f))
                hits.append(float(abs(best - opt) < 1e-9))
                # what the model promised minus what it delivered, on its picks
                opts.append(float(np.mean(surrogate[top] - true_of_top)) / float(np.std(y)))

            gain = float(np.mean(gains))
            row = {
                "budget": budget,
                "noise_rho": rho,
                "surrogate_spearman": float(np.mean(rhos)),
                "gain": gain,
                "hit": float(np.mean(hits)),
                "greedy_gain": g_gain,
                "greedy_hit": g_hit,
                "margin": gain - g_gain,
                "over_optimism_sd_units": float(np.mean(opts)),
            }
            rows.append(row)
            print(f"{rho:7.2f} {row['surrogate_spearman']:9.3f} {gain:7.3f} "
                  f"{row['hit']:6.2f} {row['margin']:+8.3f} "
                  f"{row['over_optimism_sd_units']:14.3f}")
        print()

    # The decision-relevant number: the worst surrogate that still beats greedy.
    thresholds = {}
    for budget in BUDGETS:
        ok = [r for r in rows if r["budget"] == budget and r["margin"] > 0]
        thresholds[budget] = (
            max(r["noise_rho"] for r in ok) if ok else None
        )
    print("largest surrogate error that still beats greedy, by budget:")
    for b, t in thresholds.items():
        sp = [r["surrogate_spearman"] for r in rows if r["budget"] == b and r["noise_rho"] == t]
        print(f"  B={b:4d}  rho={t}" + (f"  (spearman {sp[0]:.3f})" if sp else "  -- never"))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "config": {"d": D, "epistasis": EPISTASIS, "seeds": SEEDS,
                           "budgets": BUDGETS, "noise": NOISE,
                           "planner": "exact top-B of the surrogate (no search error)"},
                "rows": rows,
                "max_noise_beating_greedy": thresholds,
            },
            indent=2,
        )
    )
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
