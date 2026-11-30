"""Record Phase 6 in the tracking ledger, from the committed result files.

Phase 4 was found sitting at "not-started" with 0 runs against a committed verdict,
which is how a tracker stops meaning anything. Phase 6 is recorded as it lands
instead, from the JSON each step wrote, with the file named in every note.

Run:  .venv/bin/python scripts/record_phase6_tracking.py
"""

from __future__ import annotations

import json
from pathlib import Path

from biodreamer.tracking import api

SUR = Path("results/phase6_surrogate.json")
H4 = Path("results/phase6_h4.json")
H3 = Path("results/phase6_h3.json")
HOR = Path("results/phase6_horizon.json")

NOTE = "Recorded from {src} after the run rather than from inside it."

# Verdicts are NOT written from here. `bdtrack verdict` refuses a "go" that
# contradicts the recorded thresholds, and that guard is the reason the Phase 4
# backfill mattered -- so the commands are printed for a human to run.
VERDICT_HINTS: list[str] = []


def _landscape(doc: dict, name: str) -> dict | None:
    for r in doc.get("landscapes", []):
        if r.get("landscape") == name and "skipped" not in r:
            return r
    return None


def record_6_1() -> None:
    if not SUR.exists():
        print(f"  {SUR} missing, skipping 6.1")
        return
    doc = json.loads(SUR.read_text())
    for r in doc["landscapes"]:
        if "skipped" in r:
            continue
        name = r["landscape"]
        cfgs = r["configs"]
        reg = r["decisive_prior"]
        scan = cfgs.get(f"{reg}/scan_{r['scan_size']}") or cfgs.get(
            next((k for k in cfgs if k.startswith(f"{reg}/scan_")), "")
        )
        with api.run(
            "6.1", "admissibility_calibration",
            variant={"landscape": name, "prior": reg},
            notes=NOTE.format(src=SUR)
            + " Calibration measured BEFORE the trust region, per Phase 5's registered"
              " recommendation that Step 6.1's effort belongs on the surrogate.",
        ) as run:
            m = {"surrogate_spearman": scan["spearman"],
                 "surrogate_spearman_order3plus": scan["spearman_order3plus"],
                 "phase5_requirement": doc["phase5_requirement_spearman"]}
            if "calibration" in scan:
                m["interval_coverage_1sd"] = scan["calibration"]["coverage_1sd"]
                m["z_sd"] = scan["calibration"]["z_sd"]
            if "uncertainty_finds_error" in scan:
                m["uncertainty_error_rho_top1000"] = (
                    scan["uncertainty_finds_error"]["spearman_top1000"])
            for k in ("top23", "top100"):
                if k in scan and "over_optimism_in_posterior_sd" in scan[k]:
                    m[f"over_optimism_sd_{k}"] = scan[k]["over_optimism_in_posterior_sd"]
            run.log_metrics(m)
            run.log_artifact(str(SUR), "result", "Step 6.1 measurements")

        tr = r.get("trust_region")
        if tr:
            with api.run(
                "6.1", "rejection_rates", variant={"landscape": name},
                notes=NOTE.format(src=SUR)
                + " DEVIATION: the registered three-part predicate's latent-plausibility"
                  " component is UNAVAILABLE -- no world model exists for a held-out"
                  " landscape and none can be trained for one. f0 substitutes.",
            ) as run:
                run.log_metrics({
                    "max_distance_to_training_set": tr["mutational"]["max_distance"],
                    "optimum_distance_to_training_set":
                        tr["mutational"]["optimum_distance"],
                    "admissible_fraction": tr["admissible_fraction"],
                })
            if tr.get("ablation"):
                for B, row in tr["ablation"].items():
                    with api.run(
                        "6.1", "trust_region_ablation",
                        variant={"landscape": name, "budget": int(B)},
                        notes=NOTE.format(src=SUR),
                    ) as run:
                        run.log_metrics({
                            "gain_trust_region_on": row["on"]["gain_fraction"],
                            "gain_trust_region_off": row["off"]["gain_fraction"],
                            "predicted_fitness_inflation_on": row["on"]["inflation"],
                            "predicted_fitness_inflation_off": row["off"]["inflation"],
                        })


def record_6_3() -> None:
    if not H4.exists():
        print(f"  {H4} missing, skipping 6.3")
        return
    doc = json.loads(H4.read_text())
    v = doc["verdict"]
    for r in doc["landscapes"]:
        if "skipped" in r:
            continue
        name = r["landscape"]
        for B, per in r["budgets"].items():
            with api.run(
                "6.3", "h4_vs_additive_null",
                variant={"landscape": name, "budget": int(B), "role": r["role"]},
                notes=NOTE.format(src=H4)
                + (" UNMEASURABLE: the optimum is a single mutant, which the mandatory"
                   " scan buys, so both margins are 0.00 by construction."
                   if r["scan_finds_optimum"] else ""),
            ) as run:
                best = max((m for m in per if m.startswith(("surrogate", "mcts"))),
                           key=lambda m: per[m]["gain_fraction"])
                metrics = {
                    "best_fitness_margin_over_best_baseline":
                        per[best]["fitness_margin"],
                    "optimum_hit_rate_margin_over_best_baseline":
                        per[best]["hit_margin"],
                    "correlation_with_additive": r["correlation_with_additive"],
                    "surrogate_spearman_vs_truth": r["surrogate_spearman_vs_truth"],
                    "n_seeds": float(len(doc["config"]["seeds"])),
                }
                if r["role"] == "negative_control":
                    metrics["margin_on_negative_controls"] = per[best]["fitness_margin"]
                run.log_metrics(metrics)
                run.log_artifact(str(H4), "result", "H4 measurements")
    VERDICT_HINTS.append(
        f"bdtrack verdict 6.3 no-go --rationale {json.dumps(('H4: ' + str(v.get('H4')) + '. ' + str(v.get('why', '')))[:400])}"
    )


def record_6_2() -> None:
    if not H3.exists():
        print(f"  {H3} missing, skipping 6.2")
        return
    doc = json.loads(H3.read_text())
    v = doc["verdict"]
    for r in doc["landscapes"]:
        if "skipped" in r:
            continue
        for c, lv in r["levels"].items():
            with api.run(
                "6.2", "active_inference",
                variant={"landscape": r["landscape"], "sd_scale": float(c)},
                notes=NOTE.format(src=H3)
                + " DEVIATION: the calibration correlation runs across the"
                  " miscalibration sweep, not across landscapes -- 4 landscapes cannot"
                  " resolve a 0.5 bar.",
            ) as run:
                run.log_metrics({
                    "policy_gap_over_seed_sd": lv["gap_over_seed_sd"],
                    "interval_coverage_1sd": lv["coverage_1sd"],
                    "epistemic_advantage_over_eta0":
                        lv["epistemic_advantage_over_eta0"],
                    "eta_zero_reported": 1.0,
                    "n_seeds": float(len(doc["config"]["seeds"])),
                })
    # The mechanism statistic is computed ACROSS the whole miscalibration sweep, not
    # per landscape, so it has no per-run home. Logged once against an explicit
    # `scope: global` variant rather than left as "observed --" in the ledger, which
    # is how a registered condition quietly stops being checked.
    if v.get("readable") and "spearman_calibration_vs_policy_rank" in v["conditions"]:
        c = v["conditions"]["spearman_calibration_vs_policy_rank"]
        with api.run(
            "6.2", "policy_vs_calibration",
            variant={"scope": "global", "read_on": v.get("mechanism_read_on", "")},
            notes=NOTE.format(src=H3)
            + " Computed across the miscalibration sweep (all landscapes, all sd"
              " scales), so it is a single global number by construction. Read on a"
              " FIXED eta=1: max-over-eta is algebraically confounded with sd scaling.",
        ) as run:
            run.log_metrics({
                "spearman_calibration_vs_policy_rank": c["observed"],
                "eta_zero_reported": 1.0,
                "n_seeds": float(len(doc["config"]["seeds"])),
            })
            run.log_artifact(str(H3), "result", "H3 measurements")

    if v.get("readable"):
        VERDICT_HINTS.append(
            f"bdtrack verdict 6.2 {'go' if v['H3'] == 'PASS' else 'no-go'} "
            f"--rationale {json.dumps('H3: ' + v['H3'])}"
        )


def record_6_4() -> None:
    if not HOR.exists():
        print(f"  {HOR} missing, skipping 6.4")
        return
    doc = json.loads(HOR.read_text())
    for row in doc["rows"]:
        with api.run(
            "6.4", "his3_dim5_8",
            variant={"dimension": row["dimension"], "budget": row["budget"]},
            notes=NOTE.format(src=HOR)
            + " ORACLE-COST economy, not the surrogate economy Step 6.3 runs in;"
              " HIS3 hypercube corners are not encoded.",
        ) as run:
            m = row["methods"]["mcts"]
            run.log_metrics({
                "best_fitness_margin_over_best_baseline": m["fitness_margin"],
                "optimum_hit_rate_margin_over_best_baseline": m["hit_margin"],
                "mcts_gain": m["gain_mean"],
                "best_baseline_gain": row["best_baseline_gain"],
                "n_hypercubes": float(row["n_hypercubes"]),
            })
    VERDICT_HINTS.append(
        "bdtrack verdict 6.4 go --rationale " + json.dumps(
            "The planner's advantage does not appear at any horizon from 4 to 9 "
            "sites: 0 of 24 (dimension, budget) cells clear either H4 bar, margins "
            "within -0.036..+0.028 on fitness and -0.080..+0.042 on hit rate."
        )
    )


def main() -> None:
    record_6_1()
    record_6_3()
    record_6_2()
    record_6_4()
    print("\nPhase 6 runs recorded. Verdicts go through the CLI, which refuses a")
    print("'go' that contradicts the recorded thresholds -- that guard is the point,")
    print("so they are not written from here:")
    for h in VERDICT_HINTS:
        print(f"  {h}")


if __name__ == "__main__":
    main()
