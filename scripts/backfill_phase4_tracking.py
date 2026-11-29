"""Backfill the Phase 4 results into the tracking ledger.

Phase 4 ran end to end on a rented A40 and never touched `bdtrack`, so the
ledger says steps 4.1 and 4.2 are `not-started` while `results/h2_dynamics.md`
carries a committed H2 verdict. A machine-checked record that disagrees with the
write-up is worse than no record, so this closes the gap.

**What this is honest about.** These runs did not happen inside the tracker. The
provenance fields will carry today's commit, not the commit the GPU work ran at,
and every run is noted as a backfill naming the JSON it was read from. Nothing
here is re-measured; the numbers are exactly those in the committed result files.

The DDPM figures come from `results/pod_ddpm_fixed/`, the re-run with the fixed
DDIM update. The first run's numbers are void and are NOT recorded.

Run:  .venv/bin/python scripts/backfill_phase4_tracking.py
"""

from __future__ import annotations

import json
from pathlib import Path

from biodreamer.tracking import api

SUMMARY = Path("results/pod_ddpm_fixed/h2_summary.json")
NOTE = (
    "BACKFILLED on 2026-11-29 from {src}. The compute ran on a rented A40 outside "
    "the tracker, so the provenance commit below is the backfill commit, not the "
    "commit the run was made at. Numbers are copied, not re-measured."
)


def main() -> None:
    s = json.loads(SUMMARY.read_text())
    b = s["per_arm"]["b"]
    ddpm = s["per_arm"]["ddpm"]
    v = s["verdicts"]["ddpm"]

    # ---- 4.1: the few-step sampling gate ----
    with api.run(
        "4.1",
        "few_step_equivalence",
        variant={"arch": "ddpm", "assay": "PHOT_CHLRE_Chen_2023", "sampler": "fixed-ddim"},
        notes=NOTE.format(src=SUMMARY),
    ) as r:
        r.log_metric("few_step_fidelity", ddpm["few_step_fidelity"])
        r.log_artifact("results/h2_dynamics.md", "report", "Phase 4 write-up")
        r.log_artifact(str(SUMMARY), "metrics", "re-run aggregate")

    # The flow arm never trained. Recorded as a failed run rather than omitted:
    # an arm that diverged is evidence about this implementation and leaving it
    # out would make the ledger look like only one arm was ever attempted.
    try:
        with api.run(
            "4.1",
            "flow_training",
            variant={"arch": "flow", "assay": "PHOT_CHLRE_Chen_2023", "seeds": 3},
            notes=NOTE.format(src="results/pod_phase4/ + results/pod_repair/")
            + " The flow arm DIVERGED on all three seeds, and the registered "
            "repair (--shortcut-warmup 5) diverged too, at the first epoch the "
            "bootstrap was active. Reported as NOT SUCCESSFULLY TRAINED, which is "
            "a limitation of this implementation and not a measurement of flow "
            "matching.",
        ) as r:
            r.log_metric("n_seeds", 3)
            r.log_metric("n_diverged_seeds", 3)
            r.log_artifact("results/pod_repair/train_repair_s0.log", "log", "repair divergence")
            raise RuntimeError("flow arm diverged on 3/3 seeds; repair diverged at epoch 8")
    except RuntimeError:
        pass

    # ---- 4.2: H2 ----
    with api.run(
        "4.2",
        "error_compounding_3arm",
        variant={"assay": "PHOT_CHLRE_Chen_2023", "arms": "b|ddpm|flow", "seeds": 3},
        notes=NOTE.format(src=SUMMARY),
    ) as r:
        r.log_metrics(
            {
                "n_seeds": v["n_seeds"],
                "error_growth_gap_over_seed_sd": v["gap_over_seed_sd"],
                "error_growth_slope_b": b["slope_mean"],
                "error_growth_slope_ddpm": ddpm["slope_mean"],
                "mean_latent_vs_identity_b": b["mean_err"],
                "mean_latent_vs_identity_ddpm": ddpm["mean_err"],
                "reward_corr_vs_measured_b": b["reward_corr_depth"],
                "reward_corr_vs_measured_ddpm": ddpm["reward_corr_depth"],
            }
        )
        # error_growth_slope_ratio is deliberately NOT logged: B's slope is
        # negative, so the ratio the threshold names is undefined rather than
        # failing. The registered reading is "NOT APPLICABLE", recorded here as
        # an absence so nobody reads a number that does not exist.
        r.note(
            NOTE.format(src=SUMMARY)
            + " error_growth_slope_ratio is NOT logged: B's slope is -0.00096, so "
            "the ratio is undefined, not failing. Registered as NOT APPLICABLE."
        )
        r.log_artifact("results/h2_dynamics.md", "report", "Phase 4 write-up")

    with api.run(
        "4.2",
        "candidate_diversity",
        variant={"assay": "PHOT_CHLRE_Chen_2023", "arms": "b|ddpm", "seeds": 3},
        notes=NOTE.format(src=SUMMARY)
        + " The threshold is UNDERPOWERED: B's seed sd is 19.6% of its mean "
        "against a 10% required gap. Not relaxed; flagged.",
    ) as r:
        r.log_metrics(
            {
                "candidate_diversity_ratio": v["diversity_ratio"],
                "candidate_diversity_b": b["diversity"],
                "candidate_diversity_ddpm": ddpm["diversity"],
                "diversity_seed_noise_ratio": v["diversity_seed_noise_ratio"],
            }
        )

    with api.run(
        "4.2",
        "sampling_cost",
        variant={"assay": "PHOT_CHLRE_Chen_2023", "arms": "b|ddpm"},
        notes=NOTE.format(src=SUMMARY) + " The cost override is what decides H2.",
    ) as r:
        r.log_metrics(
            {
                "sec_per_transition_b": b["cost"],
                "sec_per_transition_ddpm": ddpm["cost"],
                "cost_ratio": v["cost_ratio"],
                "accuracy_gain_pct": v["accuracy_gain"],
            }
        )

    print("backfilled. recording the verdicts:")
    print("  bdtrack verdict 4.1 no-go / 4.2 no-go  -- run below")


if __name__ == "__main__":
    main()
