"""Record Step 2.1's trainability screen, and refuse to re-score H1 with it.

The screen asks, from the TRAINING split only, whether the frozen encoder carries any
signal about each assay's measurements. Two of eleven fail: GCN4_YEAST (out-of-fold
rho -0.120 on 88 training rows) and Q8WTC7 (-0.012 on 300).

Its own docstring says "Run it before reading any H1 number." IT WAS NOT. H1 was scored,
re-scored and given a verdict across Steps 2.2, 2.4 and 2.5 during November; this screen
ran on 2026-12-02. That ordering matters more than the criterion's design, because the
protection a train-only criterion provides is exactly that it COULD have been applied
blind -- and applying it after the fact restores the degree of freedom it was built to
remove.

And the difference is not cosmetic. Excluding the two untrainable assays moves the
REGISTERED PRIMARY across its bar: gp_zeroshot_mean reads 0.5247 over eleven assays and
0.5757 over nine, against a threshold of 0.55. A screen run after the fact that flips a
registered primary from fail to pass is the textbook shape of a rationalisation, whatever
its criterion reads.

So both numbers are recorded, H1's verdict is left exactly as registered, and the
eleven-assay figure remains the one the paper reports. The nine-assay figure is recorded
as a SENSITIVITY, which is what it is.

Run:  .venv/bin/python scripts/record_trainability.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from biodreamer.tracking import api

SCREEN = Path("data/processed/trainability_screen.json")
GP = Path("data/processed/gp_reward_zs-msa-transformer_structkern.json")


def main() -> None:
    scr = json.loads(SCREEN.read_text())
    rows = scr["assays"] if isinstance(scr, dict) and "assays" in scr else scr
    if isinstance(rows, dict):
        rows = [{"assay": k, **v} for k, v in rows.items()]
    bad = [r["assay"] for r in rows if not r.get("trainable", True)]

    for r in rows:
        with api.run("2.1", "trainability_screen", variant={"assay": r["assay"]}, seed=0,
                     notes="Recorded from data/processed/trainability_screen.json. The "
                           "criterion reads the TRAINING split only -- out-of-fold ridge "
                           "inside the <=300 order<=2 rows H1 allows -- so it is a "
                           "statement about the data and the encoder, not about any "
                           "model's score. No order>=3 variant was touched.") as run:
            run.log_metrics({"oof_spearman": r.get("oof_rho", r.get("oof_spearman")),
                             "n_train": r.get("n_train"),
                             "train_sd": r.get("train_sd"),
                             "trainable": float(bool(r.get("trainable", True)))})

    gp = json.loads(GP.read_text())
    for model in ("gp_zeroshot_mean", "gp_structure_kernel"):
        pa = gp["per_assay"].get(model)
        if not pa:
            continue
        allv = np.array(list(pa.values()))
        keep = np.array([v for k, v in pa.items() if k not in bad])
        with api.run("2.1", "trainability_screen",
                     variant={"model": model, "role": "H1 sensitivity"}, seed=0,
                     notes="SENSITIVITY ONLY -- H1 IS NOT RE-SCORED ON THIS. The screen "
                           "was meant to run before any H1 number was read and did not; "
                           "it ran on 2026-12-02, after Steps 2.2/2.4/2.5. Excluding the "
                           "two untrainable assays moves the REGISTERED PRIMARY across "
                           "its bar, 0.5247 over eleven assays against 0.5757 over nine "
                           "with a threshold of 0.55, which is the shape of a "
                           "rationalisation whatever the criterion reads. The eleven-assay "
                           "figure stays the reported one.") as run:
            run.log_metrics({"spearman_mean_registered_11": float(allv.mean()),
                             "spearman_mean_trainable_9": float(keep.mean()),
                             "delta_from_exclusion": float(keep.mean() - allv.mean()),
                             "n_assays_registered": len(allv), "n_assays_trainable": len(keep)})
    print(f"recorded {len(rows)} assay screens + 2 sensitivities; not trainable: {bad}")


if __name__ == "__main__":
    main()
