"""Second half of the Phase 9 recorder: steps 9.4 and 9.5."""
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

n = 0

d = j("path_constrained.json")
if d:
    for r in d:
        with api.run("9.4", "path_constrained",
                     variant={"landscape": r["landscape"], "arm": r["arm"],
                              "n_fit": r.get("n_fit"), "seed": r["seed"]},
                     notes=NOTE.format(src="results/path_constrained.json")
                     + " TEV and ParD3 tie at the optimum for every method because their"
                       " optima are SINGLE MUTANTS, found by the scan every arm already"
                       " buys. That reproduces Step 6.3's 'not decidable' independently.") as run:
            run.log_metrics({"best": r["best"], "steps": r["steps"], "oracle_used": r["oracle_used"]})
        n += 1

d = j("dimension_sweep.json")
if d:
    for r in d:
        with api.run("9.4", "dimension_sweep",
                     variant={"n_sites": r["n_sites"], "rho": r["rho"], "arm": r["arm"],
                              "seed": r["seed"]},
                     notes=NOTE.format(src="results/dimension_sweep.json")
                     + " A greedy step costs n_sites x 19 reads, so a 2,000-read budget"
                       " buys 26 steps at four sites and one at sixty-four. Planning wins"
                       " from ~8 sites given rho >= 0.80.") as run:
            run.log_metrics({"best": r["best"], "steps": r["steps"],
                             "per_step_cost": r["per_step"], "spent": r["spent"]})
        n += 1

for src, exp, note in (
    ("surrogate_scaling.json", "surrogate_scaling",
     " A CEILING, NOT AN ESTIMATE: a Potts landscape IS pairwise, so the pairwise learner"
     " is perfectly specified and reaches rho 1.000 given enough data. Real landscapes are"
     " not -- GB1's cross-validated r2 is 0.610 pairwise against 0.885 at order three."),
    ("surrogate_scaling_r32.json", "surrogate_scaling",
     " Rank-32 arm. The factorised model clears the bar only at four sites and loses at"
     " every larger one, including where it has FEWER parameters than the model beating"
     " it -- inductive bias, not capacity."),
    ("real_landscape_factorisation.json", "real_landscape_factorisation",
     " The factorised model's defeat on Potts was Potts-SPECIFIC: Potts draws every pair's"
     " coupling independently, which rewards the tying assumption not at all. On real"
     " landscapes the gap vanishes."),
    ("his3_scale.json", "his3_scale",
     " HIS3 varies 171 positions, where one-hot pairwise needs 5,817,420 parameters and is"
     " not an option. Spearman reaches 0.83 while precision@100 sits at chance."),
    ("his3_mlp.json", "his3_scale",
     " The MLP arm, which can represent interactions of ANY order, fails identically. The"
     " limit is combinatorial coverage: 7.5e11 order-7 combinations against 32,000 draws."),
):
    d = j(src)
    if not d:
        continue
    for r in d:
        v = {k: r[k] for k in ("n_sites", "budget", "model", "seed", "landscape") if k in r}
        with api.run("9.4", exp, variant=v, notes=NOTE.format(src=f"results/{src}") + note) as run:
            run.log_metrics({k: r[k] for k in ("rho", "precision_at_k", "n_params") if k in r})
        n += 1

d = j("his3_active_full.json")
if d:
    for r in d:
        with api.run("9.5", "active_learning",
                     variant={"strategy": r["strategy"], "budget": r["budget"], "seed": r["seed"]},
                     notes=NOTE.format(src="results/his3_active_full.json")
                     + " n_better is how many of 496,137 variants beat the best one found --"
                       " what a campaign gets. Adaptive needs a MINIMUM budget: at 2,000 it"
                       " wins on 5-7 of 10 seeds, from 4,000 on it wins 7-8 of 10.") as run:
            run.log_metrics({"n_better": r["n_better"], "best_found": r["best_found"],
                             "frac_of_max": r.get("frac_of_max", float("nan"))})
        n += 1

for src, exp, note in (
    ("his3_proposal.json", "candidate_source_real",
     " A NULL, and an artefact of the benchmark. Candidates are restricted to the 496,137"
     " already-measured variants, so a uniform draw across 14 rounds already surfaces ~84"
     " of the true top 100 and leaves nothing for generation to add. local's Hamming<=2"
     " neighbourhood runs dry in more than half the rounds."),
    ("potts_proposal.json", "candidate_source_full",
     " The same question where fitness is computable for ANY sequence. Local generation is"
     " worth 1.7x at 16 sites and 2.2x at 32 -- a 2x effect that the measured-variant"
     " benchmark reports as exactly zero."),
):
    d = j(src)
    if not d:
        continue
    for r in d:
        v = {k: r[k] for k in ("source", "seed", "n_sites") if k in r}
        with api.run("9.5", exp, variant=v, notes=NOTE.format(src=f"results/{src}") + note) as run:
            run.log_metrics({k: r[k] for k in
                             ("best_found", "n_better", "local_fallbacks") if k in r})
        n += 1

print(f"recorded {n} further runs across 9.4 and 9.5")
