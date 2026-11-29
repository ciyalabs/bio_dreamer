"""Record the Phase 5 runs in the tracking ledger, from the committed result files.

Unlike `backfill_phase4_tracking.py`, this is not a backfill of work done
elsewhere: Phase 5 ran locally, in this tree, today. The runs are still recorded
after the fact rather than from inside the experiment scripts, and each one says
so and names the JSON it was read from.

Run:  .venv/bin/python scripts/record_phase5_tracking.py
"""

from __future__ import annotations

import json
from pathlib import Path

from biodreamer.tracking import api

SYN = Path("results/phase5_synthetic.json")
TUNE = Path("results/phase5_tuning.json")
SUR = Path("results/phase5_surrogate_real_shape.json")
BUD = Path("results/oracle_budget.json")

NOTE = "Recorded from {src} after the run rather than from inside it. Local CPU, no rental."


def main() -> None:
    syn = json.loads(SYN.read_text())
    tune = json.loads(TUNE.read_text())
    sur = json.loads(SUR.read_text())

    # ---- 5.1 the landscape ----
    with api.run(
        "5.1", "slip_setup",
        variant={"source": "gaussian-couplings", "alphabet": 2},
        notes=NOTE.format(src=SYN)
        + " DEVIATION: Gaussian couplings, not SLIP's alignment-fit ones -- the five SLIP "
          "parameter files are not in the repository. from_slip_npz reads that format and "
          "is tested against SLIP's own fixture, so the swap is one argument.",
    ) as r:
        r.log_metrics({"max_enumerated": 2_000_000, "slip_loader_tested_on_fixture": 1.0})
        r.log_artifact("biodreamer/eval/potts.py", "code", "Potts landscape")
        r.log_artifact("results/synthetic_planner.md", "report", "Phase 5 write-up")

    # ---- 5.1 planner correctness ----
    c = syn["correctness"]
    curve = c["budget_curve_d10_eps0.3"]
    with api.run(
        "5.1", "planner_correctness",
        variant={"planner": "mcts-uct", "d": 10, "epistasis": 0.3},
        notes=NOTE.format(src=SYN)
        + " The planner is correct: it crosses the reciprocal-sign-epistasis valley that "
          "traps greedy, and its optimum hit rate is monotone in budget, overtaking greedy "
          "at B=400 and reaching 1.00 against greedy's saturated 0.83 at B=800.",
    ) as r:
        r.log_metrics({
            "crosses_sign_epistasis_valley": float(c["valley"]["mcts_crosses"]),
            "optimum_hit_rate_at_B100": curve[2]["mcts_hit"],
            "optimum_hit_rate_at_B800": curve[-1]["mcts_hit"],
            "greedy_hit_rate_at_B800": curve[-1]["greedy5_hit"],
        })

    # ---- 5.2 ruggedness ----
    rug = syn["ruggedness_sweep"]
    with api.run(
        "5.2", "ruggedness_sweep",
        variant={"d": syn["config"]["sweep_d"], "budget": syn["config"]["budget"],
                 "economy": "oracle-cost"},
        notes=NOTE.format(src=SYN)
        + " The margin is FLAT at about -0.2 across measured epistasis 0.0 to 0.7; it does "
          "not rise with ruggedness. The additive null falls 1.000 -> 0.668 while greedy "
          "only falls 0.998 -> 0.938.",
    ) as r:
        r.log_metrics({
            "margin_at_epistasis_0": rug[0]["margin_gain"],
            "margin_at_epistasis_0.7": rug[-1]["margin_gain"],
            "additive_null_gain_at_epistasis_0": rug[0]["per_method"]["additive"]["gain"],
            "additive_null_gain_at_epistasis_0.7": rug[-1]["per_method"]["additive"]["gain"],
            "greedy_gain_at_epistasis_0.7": rug[-1]["per_method"]["greedy5"]["gain"],
        })

    # ---- 5.2 horizon ----
    hor = syn["horizon_sweep"]
    with api.run(
        "5.2", "horizon_sweep",
        variant={"epistasis": syn["config"]["horizon_epistasis"],
                 "budget": syn["config"]["budget"]},
        notes=NOTE.format(src=SYN)
        + " d=4 and d=6 measure nothing: the budget of 100 exceeds or nearly exceeds the "
          "whole space (16 and 64 sequences). Registered as prediction 4 before the run.",
    ) as r:
        r.log_metrics({f"margin_at_d{h['n_sites']}": h["margin_gain"] for h in hor})

    # ---- 5.2 tuning ----
    with api.run(
        "5.2", "planner_tuning",
        variant={"grid": "c_puct x rollout_depth x max_mutations", "cells": len(tune["grid"])},
        notes=NOTE.format(src=TUNE)
        + " Chosen and FROZEN for Phase 6. Phase 5 is the only place this project may tune "
          "a planner: synthetic landscapes, never reported as a result, TEV/GB1/TrpB4 "
          "untouched.",
    ) as r:
        r.log_metrics({
            "chosen_c_puct": tune["best"]["c_puct"],
            "chosen_rollout_depth": tune["best"]["rollout_depth"],
            "best_gain": tune["best"]["gain"],
            "greedy_reference": tune["greedy_reference"],
            "grid_spread": tune["grid_spread"],
        })

    # ---- 5.2 the surrogate economy: the H4-relevant one ----
    need = sur["spearman_needed_for_H4_margin"]
    b100 = need["B=100,uniform"]
    b1000 = need["B=1000,uniform"]
    with api.run(
        "5.2", "surrogate_accuracy",
        variant={"shape": "4x20", "economy": "surrogate", "search": "exact top-B"},
        notes=NOTE.format(src=SUR)
        + " THE RESULT THAT BEARS ON H4. At B=100 on the real assay shape, clearing BOTH "
          "registered H4 margins needs a surrogate with spearman ~0.70. This project's "
          "reward head measures +0.409 (Step 2.2) and +0.574 (H1). Search error is removed, "
          "so these are UPPER BOUNDS. At B=1000 the best_fitness margin is unachievable by "
          "anything, including a perfect model.",
    ) as r:
        r.log_metrics({
            "spearman_needed_both_margins_B100": b100["both"],
            "spearman_needed_fitness_margin_B100": b100["fitness_margin_0.05"],
            "spearman_needed_hit_margin_B100": b100["hit_margin_0.10"],
            "project_reward_head_spearman_step22": sur["project_reward_head_spearman"][
                "Step 2.2 reward head (our assay list)"],
            "project_reward_head_spearman_h1": sur["project_reward_head_spearman"][
                "H1 as measured"],
            "additive_r2_of_draws": sur["additive_r2_mean"],
        })
        if b1000["fitness_margin_0.05"] is None:
            r.note(
                NOTE.format(src=SUR)
                + " At B=1000 NOTHING clears the registered best_fitness margin of 0.05: "
                  "greedy reaches 0.969 so the entire headroom is 0.031. Not logged as a "
                  "number because there is no spearman that achieves it."
            )

    # ---- 5.2 the Step 6.3 blocking requirement ----
    bud = json.loads(BUD.read_text())
    with api.run(
        "5.2", "oracle_budget_pricing",
        variant={"shape": "4x20", "singles": bud["shape"]["singles"]},
        notes=NOTE.format(src=BUD)
        + " Discharges the BLOCKING requirement on Step 6.3. DECISION: B counts every "
          "distinct sequence read, by every method, including the single-mutant scan. "
          "B=30 is reported but NOT decisive -- greedy, stack-top-k and the additive null "
          "all return the identical 0.332 there and uniform random beats all three.",
    ) as r:
        per = bud["per_baseline"]
        r.log_metrics({
            "greedy_5restart_median_calls": per["greedy_5restart_20step (as registered)"][
                "median_calls"],
            "singles_scan_cost": float(bud["shape"]["singles"]),
            "registered_budget_B": 100.0,
        })

    print("recorded 7 Phase 5 runs")


if __name__ == "__main__":
    main()
