"""Record Steps 3.3 and 3.4 in the tracking ledger, from the committed eval JSONs.

Same discipline as the Phase 6 and Phase 7 recorders: every number comes from the JSON
the run wrote, the source file is named in each note, and no verdict is written from
here -- `bdtrack verdict` is a separate, deliberate act.

The variant for every run is (assay, sigreg), because that is what distinguishes the 18
cells. lambda = 1 is recorded as an arm of THIS run, not harvested from
`results/pod_phase3/`: two of its numbers drifted across rentals on identical settings,
so the in-pass control is the only one that belongs on this curve.

Step 3.4's `rollout_2step_gb1` and `rollout_his3` get no runs. They were not run as
written, the deviation is registered in plan.yaml with its date and its reasons, and a
recorder that invented runs for them would be recording the deviation as if it had not
happened.

Run:  .venv/bin/python scripts/record_phase3_lambda_tracking.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from biodreamer.tracking import api

SRC = Path("results/phase3_lambda_eval")
NAME = re.compile(r"^eval__(?P<assay>.+)__sig(?P<lam>\d+)$")
NOTE = "Recorded from {src} after the run rather than from inside it."


def cells() -> list[tuple[str, int, dict, Path]]:
    out = []
    for f in sorted(SRC.glob("eval__*__sig*.json")):
        m = NAME.match(f.stem)
        if m:
            out.append((m["assay"], int(m["lam"]), json.loads(f.read_text()), f))
    return out


def main() -> None:
    rows = cells()
    if not rows:
        raise SystemExit(f"no eval JSONs under {SRC}")
    n = 0
    for assay, lam, doc, f in rows:
        v = {"assay": assay, "sigreg": lam}
        s = doc["step_3_3"]
        chain = sorted(doc["step_3_4"], key=lambda e: e["k"])
        k1, kmax = chain[0], chain[-1]

        with api.run(
            "3.3", "latent_one_step_error", variant=v, seed=0, notes=NOTE.format(src=f)
            + " One-step latent error against encoder ground truth, relative to a"
              " do-nothing baseline. The ratio is the registered quantity; the raw"
              " numerator and denominator are recorded beside it because the ratio alone"
              " cannot separate a better model from a worse baseline.",
        ) as r:
            r.log_metrics({
                "latent_vs_identity": s["latent_vs_identity"],
                "latent_mse": s["latent_mse"],
                "identity_latent_mse": s["identity_latent_mse"],
                "n": s["n"],
            })
            n += 1

        with api.run(
            "3.3", "reward_through_predicted", variant=v, seed=0, notes=NOTE.format(src=f)
            + " Reward error through the PREDICTED latent versus the true latent --"
              " Step 3.3's own rationale calls this the half that matters for planning."
              " `*_vs_measured_*` compare against measured fitness rather than the reward"
              " head's own output, and are the harder read.",
        ) as r:
            r.log_metrics({
                "reward_vs_identity": s["reward_vs_identity"],
                "reward_corr_predicted_vs_true": s["reward_corr_predicted_vs_true"],
                "reward_mae_through_predicted": s["reward_mae_through_predicted"],
                "reward_corr_vs_measured_through_predicted":
                    s["reward_corr_vs_measured_through_predicted"],
                "reward_corr_vs_measured_through_true":
                    s["reward_corr_vs_measured_through_true"],
            })
            n += 1

        with api.run(
            "3.4", "rollout_planning_chains", variant=v, seed=0, notes=NOTE.format(src=f)
            + f" k = 1..{kmax['k']} chains through this assay's own transition graph"
              " (registered deviation, plan.yaml, 2026-11-28)."
              " `latent_growth_raw` is latent_mse(k_max)/latent_mse(1) and is the"
              " compounding measure; `latent_vs_identity_k*` is NOT, because its baseline"
              " grows with k. `frac_edges_seen` says how much of the chain the model had"
              " already seen.",
        ) as r:
            r.log_metrics({
                "max_k": kmax["k"],
                "latent_vs_identity_k1": k1["latent_vs_identity"],
                "latent_vs_identity_kmax": kmax["latent_vs_identity"],
                "latent_growth_raw": kmax["latent_mse"] / k1["latent_mse"],
                "frac_edges_seen": kmax["frac_edges_seen_in_training"],
                "n_chains": kmax["n_chains"],
            })
            n += 1

        with api.run(
            "3.4", "reward_error_growth", variant=v, seed=0, notes=NOTE.format(src=f)
            + " Reward-error growth alongside latent-error growth."
              " `reward_corr_lost` is corr(k=1) - corr(k=max) and is the number the"
              " depth question turns on: it varies by an order of magnitude across"
              " assays and barely at all with the SIGReg weight.",
        ) as r:
            r.log_metrics({
                "max_k": kmax["k"],
                "reward_corr_k1": k1["reward_corr"],
                "reward_corr_kmax": kmax["reward_corr"],
                "reward_corr_lost": k1["reward_corr"] - kmax["reward_corr"],
                "reward_vs_identity_kmax": kmax["reward_vs_identity"],
            })
            n += 1

    print(f"recorded {n} runs across {len(rows)} cells")


if __name__ == "__main__":
    main()
