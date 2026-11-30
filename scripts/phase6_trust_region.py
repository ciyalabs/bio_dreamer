"""Step 6.1, second half -- the trust region, with thresholds set a priori.

The first version of this analysis built its admissibility predicate with a
mutational threshold equal to **the optimum's own distance from the training set**.
That is leakage twice over: it uses knowledge of where the optimum is, and on a
landscape whose optimum is a single mutant it collapses to "admit only sequences
already measured", which made the safeguard look as though it rescued TEV from 0.435
to 1.000. It did not; it was re-reporting the scan.

So every threshold here is fixed before the data is read, from the training set
only, and the whole sweep is reported rather than one point:

    mutational      distance from the nearest training sequence <= t, t in 0..3.
                    With the scan as the training set a variant of order k sits at
                    distance k-1, so t = 3 admits everything at four sites and t = 0
                    admits only the scan. Neither is a trust region; the interesting
                    values are in between, and the REGISTERED setting is t = 2.
    posterior sd    <= the q-th percentile of the TRAINING points' predictive sd.
    f0 plausibility >= the q-th percentile of the training points' prior score.

For each setting: what fraction is rejected, whether the global optimum survives,
and -- the question the step exists to answer -- what the safeguard costs and what
over-optimism it prevents.

Run:  .venv/bin/python -I scripts/phase6_trust_region.py
Out:  results/phase6_trust_region.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from phase6_h4 import fit_surrogate  # noqa: E402

from biodreamer.eval.campaign import load_campaign  # noqa: E402

OUT = Path("results/phase6_trust_region.json")
LANDSCAPES = ["GB1", "ParD3", "TEV", "TrpB4"]
BUDGETS = [100, 300, 1000]
MUTATIONAL = [0, 1, 2, 3]
REGISTERED_T = 2          # the mutational budget, fixed before reading anything
SD_Q = [50, 75, 90, 100]
F0_Q = [0, 10, 25, 50]
REGISTERED_SD_Q = 100     # at most as uncertain as the most uncertain training point
REGISTERED_F0_Q = 0       # at least as plausible as the least plausible training point


def _hamming_to_set(variants: np.ndarray, train: np.ndarray) -> np.ndarray:
    out = np.full(len(variants), variants.shape[1], dtype=np.int16)
    for row in train:
        np.minimum(out, (variants != row).sum(axis=1).astype(np.int16), out=out)
    return out


def measure(name: str) -> dict:
    camp = load_campaign(name)
    ls, rows = camp.landscape, camp.feat_rows
    pred, sd, prior, tr = fit_surrogate(camp)
    y = ls.fitness[rows]
    wt = ls.wild_type_fitness()
    opt_seq, opt_fit = ls.global_optimum()
    span = opt_fit - wt
    opt_row = int(np.flatnonzero(np.array(ls.sequences())[rows] == opt_seq)[0])

    dmin = _hamming_to_set(ls.variants[rows], ls.variants[rows][tr])
    f0 = camp.priors[prior]

    out: dict = {
        "landscape": name, "prior": prior, "n_train": int(len(tr)),
        "optimum": opt_seq, "optimum_distance_to_training_set": int(dmin[opt_row]),
        "components": {}, "ablation": {},
    }
    print(f"\n=== {name} ===  {len(tr)} training points; the optimum {opt_seq} sits at "
          f"distance {dmin[opt_row]} from them")

    comp: dict = {"mutational": {}, "posterior_sd": {}, "f0_plausibility": {}}
    for t in MUTATIONAL:
        adm = dmin <= t
        comp["mutational"][t] = {"reject_fraction": float((~adm).mean()),
                                 "optimum_admissible": bool(adm[opt_row])}
    for q in SD_Q:
        thr = float(np.percentile(sd[tr], q))
        adm = sd <= thr
        comp["posterior_sd"][q] = {"threshold": thr,
                                   "reject_fraction": float((~adm).mean()),
                                   "optimum_admissible": bool(adm[opt_row])}
    for q in F0_Q:
        thr = float(np.percentile(f0[tr], q))
        adm = f0 >= thr
        comp["f0_plausibility"][q] = {"threshold": thr,
                                      "reject_fraction": float((~adm).mean()),
                                      "optimum_admissible": bool(adm[opt_row])}
    out["components"] = comp
    for k, v in comp.items():
        worst = ", ".join(
            f"{kk}:{vv['reject_fraction']:.0%}{'' if vv['optimum_admissible'] else '*'}"
            for kk, vv in v.items())
        print(f"  {k:16s} {worst}   (* = the optimum is rejected)")

    # the registered predicate, and each component alone
    preds = {
        "mutational_only": dmin <= REGISTERED_T,
        "posterior_sd_only": sd <= float(np.percentile(sd[tr], REGISTERED_SD_Q)),
        "f0_only": f0 >= float(np.percentile(f0[tr], REGISTERED_F0_Q)),
    }
    preds["all_three"] = preds["mutational_only"] & preds["posterior_sd_only"] \
        & preds["f0_only"]
    order_all = np.argsort(pred)[::-1]
    for tag, adm in {"off": np.ones(len(pred), bool), **preds}.items():
        order = order_all[adm[order_all]]
        rows_b = {}
        for B in BUDGETS:
            k = B - 1 - len(tr)
            if k <= 0:
                continue
            top = order[:k]
            if len(top) == 0:
                rows_b[B] = {"k_verified": 0, "note": "nothing admissible"}
                continue
            best = float(y[top].max())
            rows_b[B] = {
                "k_verified": int(len(top)),
                "best_true_fitness": best,
                "gain_fraction": (best - wt) / span,
                "hit_optimum": bool(abs(best - opt_fit) < 1e-9),
                "inflation": float(pred[top].mean() - y[top].mean()),
            }
        out["ablation"][tag] = {
            "reject_fraction": float((~adm).mean()),
            "optimum_admissible": bool(adm[opt_row]),
            "budgets": rows_b,
        }
        b100 = rows_b.get(100, {})
        print(f"  {tag:18s} rejects {(~adm).mean():5.1%}  optimum "
              f"{'kept' if adm[opt_row] else 'REJECTED':8s}  "
              f"B=100 gain {b100.get('gain_fraction', float('nan')):+.3f}  "
              f"inflation {b100.get('inflation', float('nan')):+.3f}")
    return out


def main() -> int:
    results = []
    for n in LANDSCAPES:
        try:
            results.append(measure(n))
        except (FileNotFoundError, KeyError, ValueError, IndexError) as e:
            print(f"\n=== {n} === SKIPPED: {type(e).__name__}: {e}")
            results.append({"landscape": n, "skipped": f"{type(e).__name__}: {e}"})
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps({
            "config": {
                "mutational_thresholds": MUTATIONAL, "registered_t": REGISTERED_T,
                "sd_quantiles": SD_Q, "registered_sd_q": REGISTERED_SD_Q,
                "f0_quantiles": F0_Q, "registered_f0_q": REGISTERED_F0_Q,
                "budgets": BUDGETS,
                "note": "every threshold is set from the TRAINING points only; the "
                        "first version used the optimum's own distance, which is "
                        "leakage and collapsed to 'admit only the scan'",
            },
            "landscapes": results,
        }, indent=2))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
