"""The H4 accuracy requirement, at the ruggedness the real landscapes actually have.

`scripts/phase5_surrogate_real_shape.py` got the shape right -- 4 sites x 20
residues -- but took whatever ruggedness a Gaussian draw happened to give, which
was a non-additive variance fraction of 0.477. Step 1.1 has already measured the
real ones, and they are all *more* epistatic than that:

    TEV     0.952   (0.332 of it read noise; reliability ceiling 0.668)
    GB1     0.806   (0.634 among the 8% that are alive)
    TrpB4   0.743
    ParD2   0.158   negative control
    ParD3   0.148   negative control

More epistasis makes greedy weaker, which *lowers* the bar the planner has to
clear. Reporting a requirement derived at 0.477 as though it applied to TEV would
therefore have overstated how hard H4 is -- an error in the conservative
direction, but an error.

So this repeats the measurement with the Potts draws calibrated to each of those
fractions, and sets the result beside the baselines Step 1.1 measured on the real
landscapes themselves.

Nothing here reads a held-out fitness value. The real-landscape numbers are read
from `data/processed/epistasis_audit.json`, which Step 1.1 computed and committed
long ago; this script only reuses those summaries.

Run:  .venv/bin/python -u scripts/phase5_real_ruggedness.py
Out:  results/phase5_real_ruggedness.json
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

OUT = Path("results/phase5_real_ruggedness.json")
AUDIT = Path("data/processed/epistasis_audit.json")

N_SITES, N_RESIDUES = 4, 20
# 24, not 6. With 6 seeds the optimum-hit-rate resolution is 1/6 = 0.167 against a
# REGISTERED threshold of 0.10, so the measurement could not resolve its own bar:
# one seed hitting or missing flipped the verdict, which is exactly what the
# GB1 row did (0.431 against 0.690 everywhere else). Same defect class as Phase
# 4's candidate_diversity_ratio, caught here before it decided anything.
# 24 seeds give a resolution of 0.042.
SEEDS = list(range(24))
BUDGETS = [100]  # the registered decisive budget; B=300 is in the 6-seed run
NOISE = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0]
# matched to Step 1.1's measured non-additive variance fractions
RUGGEDNESS = {"synthetic_default": 0.477, "TrpB4": 0.743, "GB1": 0.806, "TEV": 0.952}

H4_FITNESS_MARGIN = 0.05
H4_HIT_MARGIN = 0.10


def _real_baselines() -> dict:
    """What Step 1.1 measured on the actual landscapes. Read, not recomputed."""
    rows = json.loads(AUDIT.read_text())
    out = {}
    for r in rows:
        if r["name"] not in ("TEV", "GB1", "TrpB4"):
            continue
        a, g, s = r["additive_fit"], r["greedy_reachability"], r["stack_topk_headroom"]
        out[r["name"]] = {
            "nonadditive_variance_fraction": a["nonadditive_variance_fraction"],
            "additive_r2_full": a["additive_r2_full"],
            "greedy5_oracle_calls": g["greedy_oracle_calls_restarts_5"],
            "greedy5_hit_rate": g["greedy_hit_rate_restarts_5"],
            "greedy100_hit_rate": g["greedy_hit_rate_restarts_100"],
            "path_accessibility": g["path_accessibility"],
            "stack_topk_gain_b76": s["stack_topk_gain_fraction"],
            "stack_topk_hit": s["stack_topk_hit_rate"],
            "additive_null_gain_b100": s["additive_null_gain_fraction_b100"],
            "additive_null_hit_b100": s["additive_null_hit_rate_b100"],
            "best_baseline_gain_b100": max(
                s["stack_topk_gain_fraction"], s["additive_null_gain_fraction_b100"]
            ),
            "best_baseline_hit_b100": max(
                s["stack_topk_hit_rate"], s["additive_null_hit_rate_b100"]
            ),
        }
    return out


def _draw(eps: float, seed: int):
    p = PottsLandscape.random(
        n_sites=N_SITES, n_residues=N_RESIDUES, coupling_strength=1.0, seed=seed
    )
    return p.calibrated_to(eps).to_landscape()


def _baseline_gain(ls, budget: int, seed: int) -> tuple[float, float]:
    """Best of greedy / stack / additive null, each hard-stopped at `budget`."""
    _, opt = ls.global_optimum()
    wt = ls.wild_type_fitness()
    span = opt - wt
    best_g, best_h = -np.inf, 0.0

    def _add(l, o):
        for i in range(l.n_sites):
            for a in l.alphabet:
                if a != l.wild_type[i]:
                    o(l.wild_type[:i] + a + l.wild_type[i + 1 :])
        return AdditiveNull().fit_on_singles(l).propose(l, 10**9)

    for fn in (
        lambda l, o: GreedyWalk(max_steps=20, restarts=5, seed=seed).propose(l, 10**9, o),
        lambda l, o: StackTopK(k=4).propose(l, 10**9, o),
        _add,
    ):
        o = CountingOracle(ls, budget=budget)
        try:
            o(ls.wild_type)
            fn(ls, o)
        except BudgetExhausted:
            pass
        _, b = o.best()
        g = (b - wt) / span
        if g > best_g:
            best_g = g
        best_h = max(best_h, float(abs(b - opt) < 1e-9))
    return float(best_g), best_h


def main() -> None:
    real = _real_baselines()
    print("Step 1.1's measured real landscapes (read from the audit, not recomputed):")
    for k, v in real.items():
        print(f"  {k:6s} nonadd {v['nonadditive_variance_fraction']:.3f}  "
              f"greedy5 hit {v['greedy5_hit_rate']:.2f} at {v['greedy5_oracle_calls']:.0f} calls  "
              f"best B=100 baseline gain {v['best_baseline_gain_b100']:.3f} "
              f"hit {v['best_baseline_hit_b100']:.2f}")
    print()

    rows, needed = [], {}
    for label, eps in RUGGEDNESS.items():
        land = [_draw(eps, s) for s in SEEDS]
        for budget in BUDGETS:
            base = [_baseline_gain(ls, budget, s) for s, ls in zip(SEEDS, land)]
            bg = float(np.mean([b[0] for b in base]))
            bh = float(np.mean([b[1] for b in base]))
            print(f"--- {label} (eps {eps:.3f})  B={budget}  "
                  f"best baseline gain {bg:.3f} hit {bh:.2f} ---")
            print(f"{'noise':>6} {'spearman':>9} {'gain':>7} {'hit':>6} "
                  f"{'fit-marg':>9} {'hit-marg':>9}")
            for rho in NOISE:
                gains, hits, sps = [], [], []
                for i, ls in enumerate(land):
                    y = ls.fitness
                    _, opt = ls.global_optimum()
                    wt = ls.wild_type_fitness()
                    rng = np.random.default_rng(30_000 + i)
                    sur = y + rng.normal(0.0, rho * float(np.std(y)), size=len(y))
                    sps.append(float(spearmanr(sur, y).statistic))
                    top = np.argsort(sur)[::-1][:budget]
                    best = float(y[top].max())
                    gains.append((best - wt) / (opt - wt))
                    hits.append(float(abs(best - opt) < 1e-9))
                row = {
                    "landscape_label": label, "epistatic_fraction": eps,
                    "budget": budget, "noise_rho": rho,
                    "surrogate_spearman": float(np.mean(sps)),
                    "gain": float(np.mean(gains)), "hit": float(np.mean(hits)),
                    "best_baseline_gain": bg, "best_baseline_hit": bh,
                    "fitness_margin": float(np.mean(gains)) - bg,
                    "hit_margin": float(np.mean(hits)) - bh,
                }
                rows.append(row)
                print(f"{rho:6.2f} {row['surrogate_spearman']:9.3f} {row['gain']:7.3f} "
                      f"{row['hit']:6.2f} {row['fitness_margin']:+9.3f} "
                      f"{row['hit_margin']:+9.3f}")
            sub = [r for r in rows if r["landscape_label"] == label and r["budget"] == budget]
            both = [r["surrogate_spearman"] for r in sub
                    if r["fitness_margin"] > H4_FITNESS_MARGIN
                    and r["hit_margin"] > H4_HIT_MARGIN]
            needed[f"{label},B={budget}"] = min(both, default=None)
            v = needed[f"{label},B={budget}"]
            print(f"  -> spearman needed for BOTH H4 margins: "
                  f"{v:.3f}" if v is not None else "  -> never clears both")
            print()

    print("summary -- surrogate Spearman needed to clear BOTH registered H4 margins:")
    for k, v in needed.items():
        print(f"  {k:28s} {v:.3f}" if v is not None else f"  {k:28s} NEVER")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "config": {"n_sites": N_SITES, "n_residues": N_RESIDUES, "seeds": SEEDS,
                   "budgets": BUDGETS, "noise": NOISE, "ruggedness": RUGGEDNESS,
                   "planner": "exact top-B of the surrogate (no search error)"},
        "step_1_1_real_landscapes": real,
        "rows": rows,
        "spearman_needed_for_both_H4_margins": needed,
    }, indent=2))
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
