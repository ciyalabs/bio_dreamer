"""The surrogate's accuracy among the ALIVE variants, which GB1 makes mandatory.

PREREGISTRATION.md carries a standing rule: *read the dead fraction before the R².
GB1 is 92% dead, so much of its apparent non-additivity is a floored distribution.
Any non-additive figure quoted without its dead fraction is inadmissible.* A Spearman
taken over a landscape where most values sit on a detection floor is mostly measuring
the dead/alive split, which is an easier problem than ranking the live variants and
not the problem a planner faces.

So every Step 6.1 Spearman gets a companion here: the same fitted surrogate, scored
only on variants above the floor. The floor is taken as the wild type's own fitness
for GB1 -- where the dead mass sits at the normalisation reference -- and as the
modal value elsewhere, read rather than assumed.

Run:  .venv/bin/python -I scripts/phase6_dead_fraction.py
Out:  results/phase6_dead_fraction.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

from phase6_h4 import fit_surrogate  # noqa: E402

from biodreamer.eval.campaign import load_campaign  # noqa: E402

OUT = Path("results/phase6_dead_fraction.json")
# DATA_REGISTER.md's definition, the one behind "GB1 is 92% dead"
DEAD_THRESHOLD = 0.10
LANDSCAPES = ["GB1", "ParD3", "TEV", "TrpB4"]


def main() -> int:
    rows = []
    for name in LANDSCAPES:
        try:
            camp = load_campaign(name)
        except Exception as e:                        # noqa: BLE001
            print(f"{name}: SKIPPED ({type(e).__name__}: {e})")
            rows.append({"landscape": name, "skipped": str(e)})
            continue
        ls, idx = camp.landscape, camp.feat_rows
        y = ls.fitness[idx]
        wt = ls.wild_type_fitness()
        # "Dead" uses the project's OWN definition, not a convenient one. DATA_REGISTER
        # records GB1 as 92% dead, and that figure is `fitness < 10% of the wild type`
        # (measured here at 92.3%); the fraction sitting exactly on the modal value is
        # 19.7%, a different and much narrower quantity. Quoting the narrow one beside
        # the committed 92% would read as a contradiction when it is a definition
        # mismatch, so both are reported and the registered one governs.
        alive = y >= DEAD_THRESHOLD * wt
        vals, counts = np.unique(np.round(y, 6), return_counts=True)
        floor = float(vals[int(np.argmax(counts))])
        modal_frac = float(counts.max() / len(y))

        pred, sd, prior, tr = fit_surrogate(camp)
        rho_all = float(spearmanr(pred, y).statistic)
        rho_alive = (float(spearmanr(pred[alive], y[alive]).statistic)
                     if alive.sum() > 20 else float("nan"))
        # can the surrogate at least separate dead from alive?
        rho_split = float(spearmanr(pred, alive.astype(float)).statistic)
        row = {
            "landscape": name, "prior": prior, "n": int(len(y)),
            "dead_definition": f"fitness < {DEAD_THRESHOLD:.0%} of the wild type",
            "wild_type_fitness": wt,
            "modal_value": floor, "modal_fraction": modal_frac,
            "dead_fraction": float((~alive).mean()),
            "alive_count": int(alive.sum()),
            "spearman_all": rho_all,
            "spearman_alive_only": rho_alive,
            "spearman_vs_alive_indicator": rho_split,
        }
        rows.append(row)
        print(f"{name:7s} dead {row['dead_fraction']:5.1%} (<{DEAD_THRESHOLD:.0%} of wt "
              f"{wt:+.3f}); modal value {floor:+.4f} holds {modal_frac:4.1%}  |  "
              f"rho all {rho_all:+.3f}  alive-only {rho_alive:+.3f}  "
              f"vs alive/dead {rho_split:+.3f}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "note": "PREREGISTRATION.md standing rule: a figure quoted without its dead "
                "fraction is inadmissible. The alive-only column is the admissible one.",
        "rows": rows,
    }, indent=2))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
