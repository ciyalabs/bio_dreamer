"""Planner sensitivity on synthetic landscapes — the only place tuning is legitimate.

Phase 5 exists so that the planner can be debugged and configured *before* the
held-out landscapes are spent. If `scripts/phase5_synthetic.py` reports that
planning does not beat greedy, the first objection is "you never tuned it", and
that objection deserves a measurement rather than an answer.

So: sweep `c_puct` and `rollout_depth`, pick one configuration, and **fix it**.
The chosen values are then frozen for Phase 6 and recorded in
`PREREGISTRATION.md`. Choosing them here is fair because these landscapes are
synthetic and will never be reported as a result; choosing them on TEV would
not be, and is not done.

The sweep reports the margin over the best baseline, not the raw gain, because a
configuration that is better at everything including doing nothing is not
evidence that planning helps.

Run:  .venv/bin/python -u scripts/phase5_tune.py
Out:  results/phase5_tuning.json
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from biodreamer.eval.baselines import BudgetExhausted, CountingOracle, GreedyWalk
from biodreamer.eval.potts import PottsLandscape
from biodreamer.planning.mcts import MCTSPlanner

OUT = Path("results/phase5_tuning.json")

D = 12
EPISTASIS = 0.3
BUDGET = 100
SEEDS = list(range(10))
C_PUCT = [0.25, 0.5, 1.0, 1.4, 2.0, 4.0]
ROLLOUT = [0, 1, 2, 4]
# The mutational cap also shapes the search: with cap = d the tree spans the
# whole space and UCT spreads a 100-call budget over it. Phase 6's trust region
# will impose a cap anyway, so the right value is a thing to measure here.
MAX_MUT = [2, 4, D]


def _draw(seed: int):
    p = PottsLandscape.random(n_sites=D, n_residues=2, coupling_strength=1.0, seed=seed)
    return p.calibrated_to(EPISTASIS).to_landscape()


def _gain(ls, method, seed: int, **kw) -> float:
    _, opt = ls.global_optimum()
    wt_f = ls.wild_type_fitness()
    oracle = CountingOracle(ls, budget=BUDGET)
    try:
        oracle(ls.wild_type)
        if method == "mcts":
            kw.setdefault("max_mutations", D)
            MCTSPlanner(seed=seed, **kw).propose(ls, 1, oracle)
        else:
            GreedyWalk(max_steps=20, restarts=5, seed=seed).propose(ls, 10**9, oracle)
    except BudgetExhausted:
        pass
    _, best = oracle.best()
    return (best - wt_f) / (opt - wt_f)


def main() -> None:
    landscapes = [_draw(s) for s in SEEDS]

    greedy = float(
        np.mean([_gain(ls, "greedy", s) for ls in landscapes for s in SEEDS])
    )
    print(f"greedy (5 restarts) reference: {greedy:.4f}\n")

    grid = []
    for m in MAX_MUT:
        print(f"\n-- max_mutations = {m} --")
        print(f"{'c_puct':>7} " + " ".join(f"{'roll=' + str(r):>10}" for r in ROLLOUT))
        for c in C_PUCT:
            row = []
            for r in ROLLOUT:
                g = float(
                    np.mean(
                        [_gain(ls, "mcts", s, c_puct=c, rollout_depth=r, max_mutations=m)
                         for ls in landscapes for s in SEEDS]
                    )
                )
                row.append(g)
                grid.append({"c_puct": c, "rollout_depth": r, "max_mutations": m,
                             "gain": g, "margin": g - greedy})
            print(f"{c:7.2f} " + " ".join(f"{v:10.4f}" for v in row))

    best = max(grid, key=lambda e: e["gain"])
    print(
        f"\nbest: c_puct={best['c_puct']} rollout_depth={best['rollout_depth']} "
        f"max_mutations={best['max_mutations']} "
        f"gain {best['gain']:.4f}  margin over greedy {best['margin']:+.4f}"
    )
    spread = max(e["gain"] for e in grid) - min(e["gain"] for e in grid)
    print(f"spread across the whole grid: {spread:.4f}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "config": {"d": D, "epistasis": EPISTASIS, "budget": BUDGET,
                           "seeds": SEEDS, "c_puct": C_PUCT, "rollout_depth": ROLLOUT,
                           "max_mutations": MAX_MUT},
                "greedy_reference": greedy,
                "grid": grid,
                "best": best,
                "grid_spread": spread,
            },
            indent=2,
        )
    )
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
