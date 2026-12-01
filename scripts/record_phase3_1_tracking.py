"""Backfill Step 3.1 in the ledger from the committed World Model B training runs.

`bdtrack status` shows Step 3.1 "Implement World Model B" at 0 runs, which is the one
number in the tracker that misrepresents reality: the model exists, it is in
`biodreamer/world_model/model.py`, and it was trained eighteen times on 2026-12-01 for
the lambda re-read. The runs were recorded against Steps 3.3 and 3.4, which consume
them, and never against 3.1, which produces them.

Same discipline as the Phase 4-7 recorders: every number comes from the JSON the run
wrote, the source file is named in the note, and no verdict is written from here.

Records `wm_b_training`, the experiment 3.1 declares, with the quantities that say
whether the model trained at all -- the inverse-dynamics anchor's recovery rates, the
SIGReg statistic, and the latent rank it reached -- rather than the downstream accuracy
that Steps 3.3 and 3.4 already hold.

Run:  .venv/bin/python scripts/record_phase3_1_tracking.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from biodreamer.tracking import api

SRC = Path("results/phase3_lambda_eval")
NAME = re.compile(r"^train__(?P<assay>.+)__sig(?P<lam>\d+)$")
NOTE = "Recorded from {src} after the run rather than from inside it."


def main() -> None:
    n = 0
    for f in sorted(SRC.glob("train__*__sig*.json")):
        m = NAME.match(f.stem)
        if not m:
            continue
        doc = json.loads(f.read_text())
        s, cfg = doc.get("summary", {}), doc.get("config", {})
        with api.run(
            "3.1", "wm_b_training",
            variant={"assay": m["assay"], "sigreg": int(m["lam"]), "state": "residue"},
            config=cfg, seed=cfg.get("seed", 0),
            notes=NOTE.format(src=f)
            + " Per-residue latent, SIGReg, inverse-dynamics anchor, no EMA, warm-up ramp"
              " -- the configuration Step 3.1 registers. `inverse_*_top1` are the"
              " anchor's own diagnostic: the proposal calls it load-bearing and states"
              " that if the head cannot recover the mutation from the latent transition"
              " then the model has not learned action-dependent dynamics, whatever the"
              " prediction loss reports.",
        ) as r:
            r.log_metrics({
                "inverse_position_top1": s.get("inverse_position_top1"),
                "inverse_aa_top1": s.get("inverse_aa_top1"),
                "sigreg_stat": s.get("sigreg_stat"),
                "rank_preserved_vs_input": s.get("rank_preserved_vs_input"),
                "latent_effective_rank_ratio": s.get("latent_effective_rank_ratio"),
                "one_step_vs_identity": s.get("one_step_vs_identity"),
                "epochs": cfg.get("epochs"),
            })
            n += 1
    print(f"recorded {n} World Model B training runs under Step 3.1")


if __name__ == "__main__":
    main()
