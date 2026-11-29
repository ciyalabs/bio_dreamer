"""The surrogate-accuracy question at the REAL assay shape, and with realistic error.

`scripts/phase5_surrogate.py` runs on 12 binary sites. That quietly makes greedy
much stronger than it will be on the landscapes H4 is actually registered on: a
greedy step on 12 binary sites costs 12 oracle calls, while a greedy step on four
20-residue sites costs **76**, so at B = 100 the real assay buys greedy exactly
one step. Measuring the planner against a greedy that gets eight steps, and then
reporting the number as though it bore on H4, would be a shape error dressed up
as a result.

So this repeats the measurement at 4 sites x 20 residues -- TEV's, GB1's and
TrpB4's shape, 160,000 sequences -- and adds the error model the first version
was too kind to use.

**Two surrogate error models.**

  uniform   sd is the same everywhere. This is the most optimistic possible
            assumption about a learned model and is what the first run used.

  distance  sd grows linearly with Hamming distance from the wild type, from 0
            at the wild type to the full value at the furthest point. This is
            the structure Step 6.1 exists to handle: a model is accurate near
            its training data and over-confident away from it, and offline MBO's
            characteristic failure is the optimiser walking straight to the
            place where the surrogate is wrong in the favourable direction.

Both keep the error as a FIXED field, not fresh noise per query, because a model
is wrong the same way each time it is asked.

Search error is still removed -- the planner takes the exact top-B of the
surrogate -- so every number here remains an upper bound on what a real planner
with a model of that accuracy could do.

Run:  .venv/bin/python -u scripts/phase5_surrogate_real_shape.py
Out:  results/phase5_surrogate_real_shape.json
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from biodreamer.eval.baselines import (
    AdditiveNull,
    BudgetExhausted,
    CountingOracle,
    GreedyWalk,
    StackTopK,
)
from biodreamer.eval.potts import PottsLandscape

OUT = Path("results/phase5_surrogate_real_shape.json")

N_SITES, N_RESIDUES = 4, 20  # TEV / GB1 / TrpB4
COUPLING = 1.0
SEEDS = list(range(6))
BUDGETS = [30, 100, 300, 1000]
NOISE = [0.0, 0.1, 0.25, 0.5, 1.0, 2.0, 4.0]
MODELS = ["uniform", "distance"]

# Where this project's own reward head actually sits, for reference lines.
PROJECT_SPEARMAN = {
    "Step 2.2 reward head (our assay list)": 0.409,
    "H1 gate": 0.55,
    "H1 as measured": 0.574,
}


def _draw(seed: int):
    p = PottsLandscape.random(
        n_sites=N_SITES, n_residues=N_RESIDUES, coupling_strength=COUPLING, seed=seed
    )
    return p.to_landscape()


def _baselines(ls, budget: int, seed: int) -> dict[str, tuple[float, float]]:
    """greedy and stack-top-k, each hard-stopped at `budget` distinct reads."""
    _, opt = ls.global_optimum()
    wt_f = ls.wild_type_fitness()
    out = {}
    def _additive(l, o):
        # the scan is what fitting on singles costs, and it is charged
        for i in range(l.n_sites):
            for a in l.alphabet:
                if a != l.wild_type[i]:
                    o(l.wild_type[:i] + a + l.wild_type[i + 1 :])
        return AdditiveNull().fit_on_singles(l).propose(l, 10**9)

    for name, fn in (
        ("greedy5", lambda l, o: GreedyWalk(max_steps=20, restarts=5, seed=seed).propose(l, 10**9, o)),
        ("stack", lambda l, o: StackTopK(k=4).propose(l, 10**9, o)),
        # H4 names the additive null as the DECISIVE baseline, so leaving it out
        # of the baseline set would have measured the margin against the wrong
        # thing -- and on these draws it is sometimes the strongest of the three.
        ("additive", _additive),
    ):
        o = CountingOracle(ls, budget=budget)
        try:
            o(ls.wild_type)
            fn(ls, o)
        except BudgetExhausted:
            pass
        _, best = o.best()
        out[name] = ((best - wt_f) / (opt - wt_f), float(abs(best - opt) < 1e-9))
    return out


def main() -> None:
    print(f"{N_SITES} sites x {N_RESIDUES} residues = {N_RESIDUES**N_SITES} sequences, "
          f"{len(SEEDS)} landscapes")
    print("one greedy step costs", N_SITES * (N_RESIDUES - 1), "oracle calls\n")

    # Pre-compute landscapes, their truths and their error fields once.
    cache = []
    for seed in SEEDS:
        ls = _draw(seed)
        y = ls.fitness
        _, opt = ls.global_optimum()
        wt_f = ls.wild_type_fitness()
        ham = (ls.variants != np.array(list(ls.wild_type))).sum(axis=1).astype(float)
        add_r2 = AdditiveNull().fit(ls).r2(ls)
        cache.append({"ls": ls, "y": y, "opt": opt, "wt_f": wt_f, "ham": ham, "add_r2": add_r2})
    print(f"additive R^2 of these draws: {np.mean([c['add_r2'] for c in cache]):.3f} "
          f"(so {1 - np.mean([c['add_r2'] for c in cache]):.3f} of variance is epistatic)\n")

    rows = []
    for budget in BUDGETS:
        base = [_baselines(c["ls"], budget, s) for s, c in zip(SEEDS, cache)]
        g_gain = float(np.mean([b["greedy5"][0] for b in base]))
        g_hit = float(np.mean([b["greedy5"][1] for b in base]))
        s_gain = float(np.mean([b["stack"][0] for b in base]))
        a_gain = float(np.mean([b["additive"][0] for b in base]))
        a_hit = float(np.mean([b["additive"][1] for b in base]))
        s_hit = float(np.mean([b["stack"][1] for b in base]))
        best_base_hit = max(g_hit, s_hit, a_hit)
        best_base = max(g_gain, s_gain, a_gain)
        which = max((("greedy5", g_gain), ("stack", s_gain), ("additive", a_gain)),
                    key=lambda t: t[1])[0]
        print(f"--- B = {budget}   greedy {g_gain:.3f} (hit {g_hit:.2f})  "
              f"stack {s_gain:.3f}  additive {a_gain:.3f} (hit {a_hit:.2f})  "
              f"-> best baseline {which} {best_base:.3f} ---")
        print(f"{'model':>9} {'noise':>6} {'spearman':>9} {'gain':>7} {'hit':>6} "
              f"{'fit-marg':>8} {'hit-marg':>8} {'over-opt':>9}")

        for model in MODELS:
            for rho in NOISE:
                gains, hits, sps, oos = [], [], [], []
                for i, c in enumerate(cache):
                    y, ham = c["y"], c["ham"]
                    rng = np.random.default_rng(20_000 + i)
                    scale = rho * float(np.std(y))
                    sd = scale * (ham / N_SITES) if model == "distance" else scale
                    sur = y + rng.normal(0.0, 1.0, size=len(y)) * sd
                    sps.append(float(spearmanr(sur, y).statistic))
                    top = np.argsort(sur)[::-1][:budget]
                    best = float(y[top].max())
                    gains.append((best - c["wt_f"]) / (c["opt"] - c["wt_f"]))
                    hits.append(float(abs(best - c["opt"]) < 1e-9))
                    oos.append(float(np.mean(sur[top] - y[top])) / float(np.std(y)))
                gain = float(np.mean(gains))
                row = {
                    "budget": budget, "error_model": model, "noise_rho": rho,
                    "surrogate_spearman": float(np.mean(sps)),
                    "gain": gain, "hit": float(np.mean(hits)),
                    "greedy_gain": g_gain, "stack_gain": s_gain,
                    "additive_gain": a_gain,
                    "best_baseline": which, "best_baseline_gain": best_base,
                    "greedy_hit": g_hit, "additive_hit": a_hit,
                    "best_baseline_hit": best_base_hit,
                    "margin": gain - best_base,
                    # H4 registers BOTH margins and requires both. They do not
                    # move together: the best-fitness margin shrinks as the
                    # budget grows and greedy saturates, while the hit-rate
                    # margin does not, because greedy's hit rate saturates far
                    # lower than its best-fitness fraction.
                    "hit_margin": float(np.mean(hits)) - best_base_hit,
                    "over_optimism_sd_units": float(np.mean(oos)),
                }
                rows.append(row)
                print(f"{model:>9} {rho:6.2f} {row['surrogate_spearman']:9.3f} "
                      f"{gain:7.3f} {row['hit']:6.2f} {row['margin']:+8.3f} "
                      f"{row['hit_margin']:+8.3f} {row['over_optimism_sd_units']:9.3f}")
        print()

    # The number H4 turns on: the weakest model that still clears the registered
    # +0.05 best-fitness margin, per budget and error model.
    # H4 requires BOTH registered margins: best fitness > 0.05 AND optimum hit
    # rate > 0.10. Reporting only the one that passes would be the whole point of
    # pre-registration thrown away.
    print("weakest surrogate (lowest spearman) clearing EACH registered H4 margin:")
    needed = {}
    for budget in BUDGETS:
        for model in MODELS:
            sub = [r for r in rows if r["budget"] == budget and r["error_model"] == model]
            fit_ok = [r["surrogate_spearman"] for r in sub if r["margin"] > 0.05]
            hit_ok = [r["surrogate_spearman"] for r in sub if r["hit_margin"] > 0.10]
            both = [r["surrogate_spearman"] for r in sub
                    if r["margin"] > 0.05 and r["hit_margin"] > 0.10]
            key = f"B={budget},{model}"
            needed[key] = {
                "fitness_margin_0.05": min(fit_ok, default=None),
                "hit_margin_0.10": min(hit_ok, default=None),
                "both": min(both, default=None),
            }
            def fmt(v):
                return f"{v:.3f}" if v is not None else "NEVER"
            print(f"  {key:16s} fitness {fmt(needed[key]['fitness_margin_0.05']):>6s}  "
                  f"hit {fmt(needed[key]['hit_margin_0.10']):>6s}  "
                  f"both {fmt(needed[key]['both']):>6s}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "config": {"n_sites": N_SITES, "n_residues": N_RESIDUES, "coupling": COUPLING,
                   "seeds": SEEDS, "budgets": BUDGETS, "noise": NOISE,
                   "error_models": MODELS,
                   "planner": "exact top-B of the surrogate (no search error)"},
        "additive_r2_mean": float(np.mean([c["add_r2"] for c in cache])),
        "project_reward_head_spearman": PROJECT_SPEARMAN,
        "rows": rows,
        "spearman_needed_for_H4_margin": needed,
    }, indent=2))
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
