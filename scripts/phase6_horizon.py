"""Step 6.4 -- does the planner's advantage survive past four sites?

H4 is decided on four-site landscapes because those are the combinatorially
complete assays that exist. The obvious objection is that four sites is a toy: a
160,000-point space is enumerable, so "planning" there may be a statement about a
regime nobody cares about. Step 6.4 answers it with HIS3 hypercubes at dimension
5-9, the project's only real data with that reach.

**The economy here is oracle-cost, not surrogate, and that is a deliberate
difference from Step 6.3.** H4 runs in the surrogate economy, where the model is
free and the budget limits verification only. Reproducing that at dimension 9 would
need embeddings for every HIS3 hypercube corner, which do not exist -- the cache
holds H1's split, and hypercube corners at order <= 2 are mostly outside it. So
this measures the other economy, where every node a search visits is a true
measurement, and says so. That is the economy Phase 5's horizon sweep used, which
makes this its real-data counterpart rather than an unlabelled mixture.

Caveats that belong on every number here, per RESEARCH_PLAN.md: one protein,
segment-local hypercubes, heavily overlapping samples, and a measurement floor.

Run:  .venv/bin/python -I scripts/phase6_horizon.py
Out:  results/phase6_horizon.json
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from biodreamer.eval.baselines import (  # noqa: E402
    AdditiveNull,
    BudgetExhausted,
    CountingOracle,
    GreedyWalk,
    RandomSearch,
    StackTopK,
)
from biodreamer.eval.hypercube import load_genotype_table, sample  # noqa: E402
from biodreamer.planning.mcts import MCTSPlanner  # noqa: E402

OUT = Path("results/phase6_horizon.json")
HC = Path("data/processed/hypercubeme")
SEGMENT = "6_40"          # the only segment reaching dimension 9
DIMS = [4, 5, 6, 7, 8, 9]  # 4 included as the bridge to Step 6.3's regime
N_CUBES = {4: 120, 5: 120, 6: 120, 7: 120, 8: 120, 9: 120}
SEEDS = list(range(5))     # per hypercube; the hypercube sample carries the variance


def _budgets(d: int) -> list[int]:
    """Budgets that scale with the space, plus the scan, which every method pays.

    A fixed B does not transfer across dimensions: B = 100 is 0.06% of a four-site
    assay and 20% of a dimension-9 hypercube, so holding it fixed would measure the
    space shrinking rather than the horizon growing.
    """
    full = 2 ** d
    return sorted({d + 1, max(d + 2, full // 8), full // 4, full // 2})


def run(method: str, ls, B: int, seed: int) -> dict:
    o = CountingOracle(ls, budget=B)
    try:
        if method == "random":
            for s in RandomSearch(seed=seed).propose(ls, B):
                o(s)
        elif method == "additive_null":
            o(ls.wild_type)
            for i in range(ls.n_sites):
                for a in ls.alphabet:
                    if a != ls.wild_type[i]:
                        c = ls.wild_type[:i] + a + ls.wild_type[i + 1 :]
                        if c in ls.index():
                            o(c)
            for s in AdditiveNull().fit_on_singles(ls).propose(ls, 10**9):
                o(s)
        elif method == "stack_topk":
            StackTopK(k=ls.n_sites).propose(ls, 10**9, o)
        elif method == "greedy5":
            GreedyWalk(max_steps=20, restarts=5, seed=seed).propose(ls, 10**9, o)
        elif method == "mcts":
            MCTSPlanner(seed=seed, max_mutations=ls.n_sites).propose(ls, B, o)
        else:
            raise ValueError(method)
    except BudgetExhausted:
        pass
    wt = ls.wild_type_fitness()
    _, opt = ls.global_optimum()
    _, best = o.best()
    span = opt - wt
    return {
        "gain_fraction": float((best - wt) / span) if span > 0 else float("nan"),
        "hit_optimum": float(abs(best - opt) < 1e-9),
        "distinct_reads": int(o.distinct),
    }


def main() -> int:
    table = load_genotype_table(HC / "his3_genotypes.txt")
    print(f"{len(table):,} HIS3 genotypes")
    methods = ["random", "additive_null", "stack_topk", "greedy5", "mcts"]
    rows = []
    for d in DIMS:
        path = HC / f"out_{SEGMENT}" / f"hypercubes_{d}.txt"
        if not path.exists():
            print(f"  d={d}: {path} missing, skipped")
            continue
        t0 = time.time()
        cubes, rejected = sample(path, table, N_CUBES[d], seed=0)
        if not cubes:
            print(f"  d={d}: no complete hypercubes ({rejected})")
            continue
        for B in _budgets(d):
            per = {}
            for m in methods:
                vals = [run(m, ls, B, s) for ls in cubes for s in SEEDS]
                g = np.array([v["gain_fraction"] for v in vals])
                per[m] = {
                    "gain_mean": float(np.nanmean(g)),
                    "gain_sd": float(np.nanstd(g)),
                    "hit_mean": float(np.mean([v["hit_optimum"] for v in vals])),
                    "reads_mean": float(np.mean([v["distinct_reads"] for v in vals])),
                }
            base = [m for m in methods if m != "mcts"]
            bg = max(per[b]["gain_mean"] for b in base)
            bh = max(per[b]["hit_mean"] for b in base)
            per["mcts"]["fitness_margin"] = per["mcts"]["gain_mean"] - bg
            per["mcts"]["hit_margin"] = per["mcts"]["hit_mean"] - bh
            rows.append({"dimension": d, "budget": B, "space": 2 ** d,
                         "n_hypercubes": len(cubes), "methods": per,
                         "best_baseline_gain": bg, "best_baseline_hit": bh})
            print(f"  d={d} |space|={2**d:5d} B={B:4d}  best baseline gain {bg:.3f} "
                  f"hit {bh:.2f}  |  mcts gain {per['mcts']['gain_mean']:.3f} hit "
                  f"{per['mcts']['hit_mean']:.2f}  margins "
                  f"{per['mcts']['fitness_margin']:+.3f}/{per['mcts']['hit_margin']:+.3f}")
        print(f"  d={d}: {len(cubes)} hypercubes, {time.time() - t0:.0f}s "
              f"(rejected {rejected})", flush=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "config": {"segment": SEGMENT, "dimensions": DIMS, "n_cubes": N_CUBES,
                   "seeds": SEEDS,
                   "economy": "oracle-cost: every search node is a true measurement",
                   "caveats": ["one protein", "segment-local hypercubes",
                               "heavily overlapping samples", "measurement floor"]},
        "rows": rows,
    }, indent=2))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
