"""Record Step 2.3's calibration curves and risk-coverage from the committed JSON.

The step exists because the policy consumes uncertainty directly, and the plan's own
rationale says an uncalibrated epistemic estimate is worse than none -- it sends the
planner to explore where the model is noisy rather than where it is ignorant. The only
property that matters is therefore whether predicted sd RANKS realised error.

Run:  .venv/bin/python scripts/record_calibration.py
"""
from __future__ import annotations

import json
from pathlib import Path

from biodreamer.tracking import api

SRC = Path("data/processed/calibration.json")


def main() -> None:
    d = json.loads(SRC.read_text())
    s = d.get("summary", d)

    with api.run("2.3", "calibration_curves", variant={"instance": "benchmark"}, seed=0,
                 notes="Recorded from data/processed/calibration.json. The headline is the "
                       "rank correlation between predicted sd and realised error, not a "
                       "curve's prettiness: a model whose uncertainty is well-scaled but "
                       "uninformative about WHICH predictions are wrong is useless for "
                       "exploration.") as r:
        r.log_metrics({k: s[k] for k in (
            "ensemble_sd_ranks_error_independent", "ensemble_sd_ranks_error_shared",
            "gp_sd_ranks_error", "gp_interval_coverage_90",
            "ensemble_rho_independent", "ensemble_rho_shared") if k in s})

    with api.run("2.3", "risk_coverage", variant={"instance": "benchmark"}, seed=0,
                 notes="Recorded from data/processed/calibration.json. Risk-coverage is "
                       "the operationally honest framing because a planner does get to "
                       "decline to act; useful uncertainty makes accuracy rise as "
                       "coverage falls. Also carries the shared-trunk dispersion ratio, "
                       "which the plan singled out for quantification.") as r:
        r.log_metrics({k: s[k] for k in (
            "shared_over_independent_dispersion_mean",
            "shared_over_independent_dispersion_median",
            "gp_interval_coverage_90") if k in s})
    print("recorded calibration_curves and risk_coverage under 2.3")


if __name__ == "__main__":
    main()
