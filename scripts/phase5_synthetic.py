"""Phase 5 — planner validation on synthetic landscapes. Steps 5.1 and 5.2.

Three registered experiments, all on Potts landscapes with exact ground truth:

  A  ruggedness sweep   margin over the best baseline vs MEASURED epistasis
  B  horizon sweep      the same, as the number of mutable sites goes past 4
  C  correctness        does the planner find known optima, and cross a valley

Every method -- the planner included -- is held to the same budget of distinct
true-fitness reads, enforced by `CountingOracle(budget=...)`. That is the Step
6.3 decision recorded in `PREREGISTRATION.md` and priced in
`results/oracle_budget.json`.

The x-axis of experiment A is the *measured* order->=2 variance fraction of each
individual landscape, not the coupling knob, because the knob turned out not to
control ruggedness tightly enough to plot against -- see
`PottsLandscape.calibrated_to` and `test_ONE_DRAW_is_a_bad_measure...`.

**No biological claim comes out of this phase.** That is the registered hard rule
and it is not softened by any result below. A Potts model with Gaussian couplings
is not a protein.

Run:  .venv/bin/python scripts/phase5_synthetic.py
Out:  results/phase5_synthetic.json
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

from biodreamer.eval.baselines import (
    AdditiveNull,
    BudgetExhausted,
    CountingOracle,
    GreedyWalk,
    RandomSearch,
    StackTopK,
)
from biodreamer.eval.decompose import walsh_variance_by_order
from biodreamer.eval.landscape import Landscape
from biodreamer.eval.potts import PottsLandscape
from biodreamer.planning.mcts import MCTSPlanner

OUT = Path("results/phase5_synthetic.json")

SEEDS = list(range(10))
BUDGET = 100
SWEEP_D = 12
SWEEP_EPS = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
HORIZON_D = [4, 6, 8, 10, 12, 14, 16]
HORIZON_EPS = 0.3


# --------------------------------------------------------------------------- #
# one run of one method, under an enforced budget
# --------------------------------------------------------------------------- #
def _run(method: str, ls: Landscape, budget: int, seed: int, cap: int) -> dict:
    oracle = CountingOracle(ls, budget=budget)
    wt = ls.wild_type
    try:
        oracle(wt)
        if method == "mcts":
            MCTSPlanner(max_mutations=cap, seed=seed).propose(ls, budget=1, oracle=oracle)
        elif method == "greedy5":
            GreedyWalk(max_steps=20, restarts=5, seed=seed).propose(ls, 10**9, oracle)
        elif method == "stack":
            StackTopK(k=cap).propose(ls, 10**9, oracle)
        elif method == "additive":
            for i in range(ls.n_sites):
                for a in ls.alphabet:
                    if a != wt[i]:
                        oracle(wt[:i] + a + wt[i + 1 :])
            for s in AdditiveNull().fit_on_singles(ls).propose(ls, 10**9):
                oracle(s)
        elif method == "random":
            for s in RandomSearch(seed=seed).propose(ls, 10**9):
                oracle(s)
        else:  # pragma: no cover
            raise ValueError(method)
    except BudgetExhausted:
        pass

    _, best = oracle.best()
    return {"best": float(best), "calls": oracle.distinct}


METHODS = ["mcts", "greedy5", "stack", "additive", "random"]
BASELINES = [m for m in METHODS if m != "mcts"]


def _evaluate(ls: Landscape, budget: int, cap: int) -> dict:
    """All methods on one landscape, across seeds. Returns per-method summaries."""
    _, opt = ls.global_optimum()
    wt_f = ls.wild_type_fitness()
    span = opt - wt_f
    out: dict[str, dict] = {}
    for m in METHODS:
        gains, hits, calls = [], [], []
        for seed in SEEDS:
            r = _run(m, ls, budget, seed, cap)
            gains.append((r["best"] - wt_f) / span if span > 0 else float("nan"))
            hits.append(float(abs(r["best"] - opt) < 1e-9))
            calls.append(r["calls"])
        out[m] = {
            "gain": float(np.mean(gains)),
            "gain_sd": float(np.std(gains)),
            "hit": float(np.mean(hits)),
            "calls": float(np.mean(calls)),
        }
    best_base_gain = max(out[m]["gain"] for m in BASELINES)
    best_base_hit = max(out[m]["hit"] for m in BASELINES)
    out["_margin_gain"] = out["mcts"]["gain"] - best_base_gain
    out["_margin_hit"] = out["mcts"]["hit"] - best_base_hit
    out["_best_baseline"] = max(BASELINES, key=lambda m: out[m]["gain"])
    return out


def _epistasis(ls: Landscape) -> float:
    frac = walsh_variance_by_order(ls.fitness, ls.n_sites)
    return float(sum(v for o, v in frac.items() if o >= 2))


def _draw(d: int, eps: float, seed: int) -> Landscape:
    p = PottsLandscape.random(n_sites=d, n_residues=2, coupling_strength=1.0, seed=seed)
    return p.calibrated_to(eps).to_landscape()


# --------------------------------------------------------------------------- #
def experiment_a() -> list[dict]:
    print(f"\n=== A: ruggedness sweep, d={SWEEP_D}, B={BUDGET}, {len(SEEDS)} seeds ===")
    print(f"{'target':>7} {'measured':>9} {'mcts':>7} {'greedy5':>8} {'stack':>7} "
          f"{'addit':>7} {'random':>7} | {'margin':>7} {'best base':>10}")
    rows = []
    for eps in SWEEP_EPS:
        # one landscape per (eps, seed): the margin is averaged over landscapes
        per_seed = []
        meas = []
        for seed in SEEDS:
            ls = _draw(SWEEP_D, eps, seed)
            meas.append(_epistasis(ls))
            per_seed.append(_evaluate(ls, BUDGET, cap=SWEEP_D))
        agg = {
            m: {
                "gain": float(np.mean([p[m]["gain"] for p in per_seed])),
                "hit": float(np.mean([p[m]["hit"] for p in per_seed])),
            }
            for m in METHODS
        }
        best_base = max(BASELINES, key=lambda m: agg[m]["gain"])
        margin = agg["mcts"]["gain"] - agg[best_base]["gain"]
        margin_sd = float(np.std([p["_margin_gain"] for p in per_seed]))
        row = {
            "target_epistasis": eps,
            "measured_epistasis": float(np.mean(meas)),
            "per_method": agg,
            "margin_gain": margin,
            "margin_gain_sd_over_landscapes": margin_sd,
            "margin_hit": agg["mcts"]["hit"] - max(agg[m]["hit"] for m in BASELINES),
            "best_baseline": best_base,
        }
        rows.append(row)
        print(f"{eps:7.2f} {row['measured_epistasis']:9.4f} "
              f"{agg['mcts']['gain']:7.3f} {agg['greedy5']['gain']:8.3f} "
              f"{agg['stack']['gain']:7.3f} {agg['additive']['gain']:7.3f} "
              f"{agg['random']['gain']:7.3f} | {margin:+7.3f} {best_base:>10}")
    return rows


def experiment_b() -> list[dict]:
    print(f"\n=== B: horizon sweep, epistasis={HORIZON_EPS}, B={BUDGET}, {len(SEEDS)} seeds ===")
    print(f"{'d':>4} {'space':>9} {'mcts':>7} {'greedy5':>8} {'stack':>7} "
          f"{'addit':>7} {'random':>7} | {'margin':>7} {'best base':>10}")
    rows = []
    for d in HORIZON_D:
        per_seed = [_evaluate(_draw(d, HORIZON_EPS, s), BUDGET, cap=d) for s in SEEDS]
        agg = {
            m: {
                "gain": float(np.mean([p[m]["gain"] for p in per_seed])),
                "hit": float(np.mean([p[m]["hit"] for p in per_seed])),
            }
            for m in METHODS
        }
        best_base = max(BASELINES, key=lambda m: agg[m]["gain"])
        margin = agg["mcts"]["gain"] - agg[best_base]["gain"]
        row = {
            "n_sites": d,
            "space": 2**d,
            "budget_fraction_of_space": BUDGET / 2**d,
            "per_method": agg,
            "margin_gain": margin,
            "margin_hit": agg["mcts"]["hit"] - max(agg[m]["hit"] for m in BASELINES),
            "best_baseline": best_base,
        }
        rows.append(row)
        print(f"{d:4d} {2**d:9d} {agg['mcts']['gain']:7.3f} {agg['greedy5']['gain']:8.3f} "
              f"{agg['stack']['gain']:7.3f} {agg['additive']['gain']:7.3f} "
              f"{agg['random']['gain']:7.3f} | {margin:+7.3f} {best_base:>10}")
    return rows


def experiment_c() -> dict:
    print("\n=== C: planner correctness ===")
    # C1 -- the valley greedy cannot cross
    trap = Landscape.synthetic_sign_epistasis()
    greedy_end = GreedyWalk(max_steps=10, restarts=1).propose(trap, budget=10)[-1]
    mcts_best = MCTSPlanner(max_mutations=2, seed=0).propose(trap, budget=1)[0]
    print(f"  reciprocal sign epistasis: greedy ends at {greedy_end}, mcts returns {mcts_best}")

    # C2 -- hit rate against budget, on landscapes whose optimum is known exactly
    curve = []
    print(f"  {'budget':>7} {'mcts hit':>9} {'greedy5 hit':>12} {'mcts gain':>10} {'greedy5 gain':>13}")
    for b in (25, 50, 100, 200, 400, 800):
        res = [_evaluate(_draw(10, 0.3, s), b, cap=10) for s in SEEDS]
        e = {
            "budget": b,
            "mcts_hit": float(np.mean([r["mcts"]["hit"] for r in res])),
            "greedy5_hit": float(np.mean([r["greedy5"]["hit"] for r in res])),
            "mcts_gain": float(np.mean([r["mcts"]["gain"] for r in res])),
            "greedy5_gain": float(np.mean([r["greedy5"]["gain"] for r in res])),
        }
        curve.append(e)
        print(f"  {b:7d} {e['mcts_hit']:9.2f} {e['greedy5_hit']:12.2f} "
              f"{e['mcts_gain']:10.3f} {e['greedy5_gain']:13.3f}")

    return {
        "valley": {"greedy_ends_at": greedy_end, "mcts_returns": mcts_best,
                   "mcts_crosses": mcts_best == "BB"},
        "budget_curve_d10_eps0.3": curve,
    }


def main() -> None:
    t0 = time.time()
    a = experiment_a()
    b = experiment_b()
    c = experiment_c()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "config": {
                    "seeds": SEEDS, "budget": BUDGET, "sweep_d": SWEEP_D,
                    "sweep_epistasis": SWEEP_EPS, "horizon_d": HORIZON_D,
                    "horizon_epistasis": HORIZON_EPS, "alphabet": 2,
                },
                "ruggedness_sweep": a,
                "horizon_sweep": b,
                "correctness": c,
                "runtime_s": round(time.time() - t0, 1),
            },
            indent=2,
        )
    )
    print(f"\nwrote {OUT}  ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
