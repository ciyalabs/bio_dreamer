"""Price every baseline in distinct oracle calls — the BLOCKING requirement on Step 6.3.

`RESEARCH_PLAN.md` Step 6.3 carries a blocking requirement added by Step 1.1:

    H4 is registered as a margin at B = 100 true evaluations; "greedy" is
    registered as 5 restarts x 20 steps, which Step 1.1 measured at order 10^3
    distinct evaluations on a four-site landscape. Left as it stands, H4 is won
    trivially by holding the planner to 100 calls and the baseline to none.
    Decide and record whether B counts the single-mutant scan.

This script answers it by measurement rather than by argument. It runs every
baseline through `CountingOracle` on synthetic Potts landscapes shaped like the
real four-site assays (4 sites, 20 residues, so 76 single mutants) and reports
what each one actually spends.

**It deliberately does not touch TEV, GB1 or TrpB4.** Those are held out for H4
and the question here is about counting, not about their fitness values. The
shapes are all that matter and they are public: four mutable sites over the
twenty amino acids.

Run:  .venv/bin/python scripts/price_baselines.py
Out:  results/oracle_budget.json
"""

from __future__ import annotations

import json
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
from biodreamer.eval.potts import PottsLandscape

OUT = Path("results/oracle_budget.json")

# The real four-site assays: 4 mutable sites over 20 amino acids.
N_SITES, N_RESIDUES = 4, 20
SINGLES = N_SITES * (N_RESIDUES - 1)  # 76

# The registered sweep, plus two points that let the registered greedy run at all.
BUDGETS = [30, 100, 300, 1000, 3000]
SEEDS = [0, 1, 2]


def _landscape(seed: int):
    """A four-site, twenty-residue Potts draw at moderate ruggedness."""
    p = PottsLandscape.random(
        n_sites=N_SITES, n_residues=N_RESIDUES, coupling_strength=1.0, seed=seed
    )
    return p.to_landscape()


def _price(fn, ls) -> tuple[int, float]:
    """Run one baseline against a fresh counter; return (distinct calls, best found)."""
    oracle = CountingOracle(ls)
    proposals = fn(ls, oracle)
    # A campaign must measure what it proposes, so proposals are charged too.
    for s in proposals:
        oracle(s)
    _, best = oracle.best()
    return oracle.distinct, float(best)


def main() -> None:
    rows = []
    for seed in SEEDS:
        ls = _landscape(seed)
        opt_seq, opt = ls.global_optimum()
        wt = ls.wild_type_fitness()

        def greedy_registered(l, o):
            return GreedyWalk(max_steps=20, restarts=5, seed=seed).propose(l, 10**9, o)

        def greedy_one(l, o):
            return GreedyWalk(max_steps=20, restarts=1, seed=seed).propose(l, 10**9, o)

        def stack(l, o):
            return StackTopK(k=4).propose(l, 10**9, o)

        def additive(l, o):
            # the scan is what fitting on singles costs; charge it explicitly
            for i in range(l.n_sites):
                for a in l.alphabet:
                    if a != l.wild_type[i]:
                        o(l.wild_type[:i] + a + l.wild_type[i + 1 :])
            return AdditiveNull().fit_on_singles(l).propose(l, 20)

        def random_search(l, o):
            return RandomSearch(seed=seed).propose(l, 100)

        for name, fn in [
            ("greedy_5restart_20step (as registered)", greedy_registered),
            ("greedy_1restart_20step", greedy_one),
            ("stack_top_k", stack),
            ("additive_null_on_singles", additive),
            ("random_100", random_search),
        ]:
            calls, best = _price(fn, ls)
            rows.append(
                {
                    "seed": seed,
                    "baseline": name,
                    "distinct_oracle_calls": calls,
                    "best_found": best,
                    "global_optimum": float(opt),
                    "wild_type": float(wt),
                    "found_optimum": bool(abs(best - opt) < 1e-9),
                    "fraction_of_B100": calls / 100.0,
                }
            )
            print(f"seed {seed}  {name:40s} {calls:6d} calls   best {best:+.4f} / {opt:+.4f}")

    # What each budget can actually buy.
    affordability = []
    for b in BUDGETS:
        affordability.append(
            {
                "budget": b,
                "singles_scan_affordable": b >= SINGLES,
                "calls_left_after_scan": b - SINGLES,
                "greedy_steps_affordable": b // SINGLES,
            }
        )
        print(
            f"B={b:5d}  scan({SINGLES}) affordable: {str(b >= SINGLES):5s} "
            f"| left after scan {b - SINGLES:5d} | complete greedy steps {b // SINGLES}"
        )

    med = {}
    for name in sorted({r["baseline"] for r in rows}):
        c = [r["distinct_oracle_calls"] for r in rows if r["baseline"] == name]
        med[name] = {"median_calls": float(np.median(c)), "min": min(c), "max": max(c)}

    # ---- the curve H4 actually needs: every baseline HARD-STOPPED at B ----
    # Unbounded costs above say what a method wants to spend. This says what it
    # achieves when it may not. These are the numbers a margin is read against.
    print("\n--- budget-truncated: best fitness reached as a fraction of the optimum ---")
    truncated = []
    for b in BUDGETS:
        line = {"budget": b}
        for name, fn in [
            ("greedy_5restart_20step", lambda l, o, s=0: GreedyWalk(max_steps=20, restarts=5, seed=s).propose(l, 10**9, o)),
            ("stack_top_k", lambda l, o, s=0: StackTopK(k=4).propose(l, 10**9, o)),
            ("additive_null_on_singles", None),
            ("random", lambda l, o, s=0: RandomSearch(seed=s).propose(l, 10**9)),
        ]:
            fracs, hits = [], []
            for seed in SEEDS:
                ls = _landscape(seed)
                _, opt = ls.global_optimum()
                wt = ls.wild_type_fitness()
                oracle = CountingOracle(ls, budget=b)
                try:
                    oracle(ls.wild_type)
                    if name == "additive_null_on_singles":
                        for i in range(ls.n_sites):
                            for a in ls.alphabet:
                                if a != ls.wild_type[i]:
                                    oracle(ls.wild_type[:i] + a + ls.wild_type[i + 1 :])
                        for s in AdditiveNull().fit_on_singles(ls).propose(ls, 10**9):
                            oracle(s)
                    else:
                        for s in fn(ls, oracle, seed):
                            oracle(s)
                except BudgetExhausted:
                    pass
                _, best = oracle.best()
                # fraction of the achievable gain above the wild type
                fracs.append((best - wt) / (opt - wt) if opt > wt else float("nan"))
                hits.append(float(abs(best - opt) < 1e-9))
            line[name] = {
                "frac_of_optimum_gain": round(float(np.mean(fracs)), 4),
                "optimum_hit_rate": round(float(np.mean(hits)), 4),
            }
        truncated.append(line)
        parts = " ".join(
            f"{k.split('_')[0]:>8s} {v['frac_of_optimum_gain']:.3f}/{v['optimum_hit_rate']:.2f}"
            for k, v in line.items()
            if k != "budget"
        )
        print(f"B={b:5d}  {parts}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "shape": {"n_sites": N_SITES, "n_residues": N_RESIDUES, "singles": SINGLES},
                "note": "synthetic Potts draws; the held-out real landscapes are NOT touched",
                "per_run": rows,
                "per_baseline": med,
                "affordability": affordability,
                "budget_truncated": truncated,
            },
            indent=2,
        )
    )
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
