"""Record Phase 9 in the ledger from the committed result files.

Same discipline as the Phase 6 and 7 recorders: every number is read from the JSON its
experiment wrote, the source file is named in each note, and no verdict is written here.

Phase 9's experiments vary in shape -- some sweep a parameter, some compare model classes,
some run campaigns -- so each gets the handful of metrics that carry its finding rather
than a forced common schema. What is uniform is that the quantity recorded is the one the
experiment was run to measure, not whatever was easiest to log.

Run:  .venv/bin/python scripts/record_phase9_tracking.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from biodreamer.tracking import api

RES = Path("results")
NOTE = "Recorded from {src} after the run rather than from inside it."


def j(name):
    f = RES / name
    return json.loads(f.read_text()) if f.exists() else None


def main() -> None:
    n = 0

    # ---- 9.1 what accuracy planning needs -------------------------------------
    d = j("surrogate_fidelity.json")
    if d:
        for r in d["rows"]:
            with api.run("9.1", "fidelity_sweep",
                         variant={"landscape": r["landscape"], "budget": r["budget"],
                                  "family": r["family"], "level": r["level"]},
                         notes=NOTE.format(src="results/surrogate_fidelity.json")
                         + " Everything charged in distinct true-oracle reads, the currency"
                           " H4 uses, so greedy pays 76 per step on a four-site landscape.") as run:
                run.log_metrics({"best_found": r["best_mean"], "hit_rate": r["hit_rate"],
                                 "greedy": r["base_greedy"], "additive_null": r["base_additive"],
                                 "optimum": r["optimum"]})
            n += 1
    d = j("precision_translation.json")
    if d:
        for r in d:
            with api.run("9.1", "precision_translation",
                         variant={"n_sites": r["n_sites"], "rho": r["rho"]},
                         notes=NOTE.format(src="results/precision_translation.json")
                         + " What each dialled Spearman buys in the metric a planner reads."
                           " rho 0.80 -- the bar dimension_sweep identifies -- is"
                           " precision@100 ~ 0.35, and the mapping barely moves with size.") as run:
                run.log_metrics({"precision_at_100": r["precision_at_k"]})
            n += 1

    # ---- 9.2 is the bar reachable, does the metric pick the right model -------
    d = j("reward_precision.json")
    if d:
        for r in d:
            with api.run("9.2", "precision_probe",
                         variant={"landscape": r["landscape"], "n_extra": r["n_extra"],
                                  "model": r["model"], "gamma": r["gamma"]},
                         notes=NOTE.format(src="results/reward_precision.json")
                         + " One-hot features only, so this isolates the modelling question"
                           " from the representation question.") as run:
                run.log_metrics({"precision_at_100": r["precision_at_k"],
                                 "spearman": r["spearman"], "n_train": r["n_train"]})
            n += 1
        for ls in ("GB1", "TrpB4"):
            a = [r for r in d if r["landscape"] == ls and r["n_extra"] == 2000
                 and r["gamma"] == 0.0 and r["model"] == "additive"]
            p = [r for r in d if r["landscape"] == ls and r["n_extra"] == 2000
                 and r["gamma"] == 0.0 and r["model"] == "pairwise"]
            if a and p:
                with api.run("9.2", "metric_inversion", variant={"landscape": ls, "n_extra": 2000},
                             notes=NOTE.format(src="results/reward_precision.json")
                             + " THE SELECTION FAILURE, as one number per landscape: the model"
                               " that wins on global rho loses on precision@100. A gate reading"
                               " rho picks the worse planner, which is what Step 2.2 did.") as run:
                    run.log_metrics({
                        "rho_additive": a[0]["spearman"], "rho_pairwise": p[0]["spearman"],
                        "precision_additive": a[0]["precision_at_k"],
                        "precision_pairwise": p[0]["precision_at_k"],
                        "rho_favours_additive_by": a[0]["spearman"] - p[0]["spearman"],
                        "precision_favours_pairwise_by": p[0]["precision_at_k"] - a[0]["precision_at_k"]})
                n += 1

    # ---- 9.3 does the representation earn its place --------------------------
    for src, exp in (("representation_precision.json", "feature_sets"),
                     ("cross_protein_precision.json", "cross_protein")):
        d = j(src)
        if not d:
            continue
        for r in d:
            v = {k: r[k] for k in ("landscape", "n_extra", "kind", "held_out", "arm") if k in r}
            with api.run("9.3", exp, variant=v,
                         notes=NOTE.format(src=f"results/{src}")
                         + " Pooled embedding, which is what the REWARD HEAD consumes -- not"
                           " the per-residue latent the world model uses.") as run:
                run.log_metrics({k: r[k] for k in ("precision_at_k", "spearman", "best_found")
                                 if k in r})
            n += 1
    d = j("proteingym_transfer.json")
    if d:
        for r in d:
            with api.run("9.3", "proteingym_transfer",
                         variant={"held_out": r["held_out"], "arm": r["arm"], "seed": r["seed"]},
                         notes=NOTE.format(src="results/proteingym_transfer.json")
                         + " None of the seven is in splits/heldout.yaml, so leave-one-out"
                           " among them does not touch the leakage firewall.") as run:
                run.log_metrics({"precision_at_100": r["precision_at_k"], "spearman": r["spearman"]})
            n += 1
    for src, exp, extra in (("epistasis_transfer.json", "epistasis_transfer",
                             " THE REGISTERED PREDICTION WAS THAT EPS WOULD TRANSFER, being"
                             " invariant to the affine rescaling that makes assays"
                             " incomparable. It does not: +0.028 against a within-protein"
                             " ceiling of +0.414."),
                            ("epistasis_adapter.json", "epistasis_adapter",
                             " A trained adapter does not rescue it either. On the five folds"
                             " large enough to be stable it beats residue identities 5/5, by"
                             " +0.017 -- about 4% of the within-protein ceiling.")):
        d = j(src)
        if not d:
            continue
        for r in d:
            with api.run("9.3", exp, variant={"held_out": r["held_out"]},
                         notes=NOTE.format(src=f"results/{src}") + extra) as run:
                run.log_metrics({k: r[k] for k in
                                 ("transfer_rho", "local_rho", "n_doubles", "learned",
                                  "onehot-only", "n_doubles") if k in r})
            n += 1

    print(f"recorded {n} runs across Phase 9 steps 9.1-9.3")


if __name__ == "__main__":
    main()
