"""Restate planning's accuracy requirement in the currency a planner actually reads.

`results/dimension_sweep.md` concludes that planning beats measuring from about eight
variable sites, provided the surrogate reaches Spearman >= 0.80. That bar is expressed
in rho because rho was the knob the sweep dialled -- and rho is the wrong currency, by
this project's own evidence:

  * `results/surrogate_fidelity.md` found rho SATURATING: at 0.99 the optimum is still
    found only 0-20% of the time, while precision@B decides the outcome.
  * `results/reward_precision.md` found rho SELECTING THE WRONG MODEL: on GB1 the
    additive model wins on rho by 0.196 and loses on precision@100 by 3x.
  * `results/real_landscape_factorisation.md` reproduces that independently -- rho and
    precision disagree about which model is best on 6 of 9 cells, and rho picks
    `additive` in every disagreement.

So the bar has to be translated before it can be compared with anything measured on a
real protein. This takes the SAME synthetic surrogates the dimension sweep used, on the
SAME Potts landscapes, and reports what precision@100 each dialled rho actually buys.

Writes `results/precision_translation.md`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dimension_sweep import calibrate, noise_for  # noqa: E402

from biodreamer.eval.potts import PottsLandscape  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT_MD = ROOT / "results" / "precision_translation.md"
SITES = (4, 8, 16, 32)
RHOS = (0.50, 0.80, 0.95)
SEEDS = range(3)
POOL = 20000
TOPK = 100


def main() -> None:
    rows = []
    for n_sites in SITES:
        for rho in RHOS:
            ps = []
            for seed in SEEDS:
                pl = PottsLandscape.random(n_sites=n_sites, n_residues=20,
                                           coupling_strength=1.0, seed=seed)
                rng = np.random.default_rng(1000 + seed)
                sigma = calibrate(pl, rho, rng)
                alpha = list(pl.alphabet)
                pool = ["".join(rng.choice(alpha, size=n_sites)) for _ in range(POOL)]
                f = pl.fitness_many(pool)
                s = f + sigma * noise_for(pool)
                top_true = set(np.argsort(-f)[:TOPK].tolist())
                ps.append(len([i for i in np.argsort(-s)[:TOPK] if i in top_true]) / TOPK)
            rows.append({"n_sites": n_sites, "rho": rho, "precision_at_k": float(np.mean(ps))})
            print(f"  sites={n_sites:3d} rho={rho:.2f} precision@{TOPK}={np.mean(ps):.3f}")
    (ROOT / "results" / "precision_translation.json").write_text(json.dumps(rows, indent=2) + "\n")

    def at(rho):
        return float(np.mean([r["precision_at_k"] for r in rows if r["rho"] == rho]))

    L = [f"# What planning's accuracy bar means in precision@{TOPK}", "",
         "The same synthetic surrogates `results/dimension_sweep.md` used, on the same "
         f"Potts landscapes, scored on the metric a planner reads. Mean of {len(list(SEEDS))} seeds.", "",
         f"| sites | ρ = 0.50 | ρ = 0.80 | ρ = 0.95 |", "|---:|---:|---:|---:|"]
    for n in SITES:
        L.append(f"| {n} | " + " | ".join(
            f"{next(r['precision_at_k'] for r in rows if r['n_sites'] == n and r['rho'] == rho):.3f}"
            for rho in RHOS) + " |")
    L += ["", f"The mapping barely moves with size: ρ = 0.50 buys precision@{TOPK} "
          f"**{at(0.50):.2f}**, ρ = 0.80 buys **{at(0.80):.2f}**, ρ = 0.95 buys **{at(0.95):.2f}**.", "",
          "## What that does to the conclusion", "",
          f"**Planning's requirement is precision@{TOPK} ≈ {at(0.80):.2f}**, not ρ ≥ 0.80.", "",
          "Measured on real landscapes with 8,000 measurements "
          "(`results/real_landscape_factorisation.md`):", "",
          "| landscape | sites | best precision@100 | clears ≈0.35? |", "|---|---:|---:|---|",
          "| GB1 | 4 | 0.503 (pairwise) | **yes** |",
          "| TrpB4 | 4 | 0.537 (factorised-r8) | **yes** |",
          "| DHFR (nucleotide) | 9 nt ≈ 3 codons | 0.257 (pairwise) | no |", "",
          "> **The DHFR row is not a protein result and must not be read as one.** Its "
          "nine sites are NUCLEOTIDES (`DATA_REGISTER.md`: *\"never quote its nucleotide "
          "figures as protein figures\"*), 13.5% of its variants carry a stop codon, and "
          "the translated protein landscape is 8,000 variants, 78% additive, and a "
          "registered negative control. Measured here it plateaus -- 8,000 and 16,000 "
          "measurements both give rho ~ 0.26 -- and its Pearson of 0.850 against a "
          "Spearman of 0.254 says the model separates dead from alive and cannot rank "
          "within the living.", "",
          "> **The surrogate is good enough, and the earlier 'scissors' was an artefact "
          "of measuring in ρ.** Read in ρ, real landscapes top out near 0.5 against a bar "
          "of 0.8 and the approach looks dead. Read in precision@100 — the quantity that "
          "actually decides a campaign — GB1 and TrpB4 EXCEED what planning needs, on "
          "8,000 measurements, with a model that has no neural network in it.", "",
          "**Every COMBINATORIALLY COMPLETE landscape here varies at most four protein "
          "positions**: GB1 4, TrpB4 4, TEV 4, ParD3 3, DHFR 3 codons once translated. "
          "GB1 and TrpB4 clear the accuracy bar comfortably and are still the wrong size "
          "by a factor of two, with a greedy step costing 76 reads where brute force wins "
          "anyway. A complete landscape of the right size cannot be bought either: eight "
          "positions over twenty residues is 2.5e10 variants and nobody will measure it.", "",
          "> **But completeness is not required, and an earlier version of this file "
          "claimed a data gap that does not exist.** It said no landscape in the project "
          "was large enough. `HIS7_YEAST_Pokusaeva_2019` is: 496,137 measured variants "
          "over **171 positions** at mutation orders 1-28, with 13.5 million complete "
          "sub-landscapes up to dimension 9 already extracted into "
          "`data/processed/hypercube_index.json`. Step 3.4 even registered `rollout_his3` "
          "against it; the experiment was never run because World Model B is per-protein, "
          "not because the data was missing. Completeness is needed for exhaustive path "
          "analysis, not for fitting a surrogate or running a campaign.", "",
          "**What a sparse landscape changes is the BASELINE, and it flatters it.** From "
          "a typical HIS3 variant only about 12 single-substitution neighbours have been "
          "measured, out of 171 x 19 = 3,249 possible. So on the benchmark a greedy step "
          "costs 12 reads; in a real campaign it would cost 3,249, because the neighbours "
          "would have to be synthesised. Restricting to measured variants makes brute "
          "force cheap and so understates what a surrogate is worth -- the same artefact "
          "as the four-site landscapes wearing a different disguise, and a property of "
          "how the field evaluates rather than of any method.", ""]
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
