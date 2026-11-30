"""Step 6.2 -- H3: do policy classes separate, and does calibration explain it?

H3 as registered is deliberately weak: *no policy class will dominate when
uncertainty is miscalibrated*. Its four conditions are a real-difference bar
(`policy_gap_over_seed_sd >= 2.0`), a seed floor, a mechanism test
(`spearman_calibration_vs_policy_rank >= 0.5`) and a mandatory `eta = 0` ablation.

Three things are fixed here so the comparison is about policy and nothing else:
every policy reads the SAME fitted surrogate, pays the SAME registered budget, and
verifies with the same true oracle. The surrogate is the one Step 6.1 measures and
the budget rule is the one that discharged Step 6.3's blocking requirement.

**A registered deviation, declared before the run.** `spearman_calibration_vs_
policy_rank` does not define what the correlation runs over. Read across
landscapes it would have n = 4 at best, which cannot resolve a 0.5 bar -- the same
underpowering defect this project has now hit three times. So the correlation is
taken across a deliberate MISCALIBRATION SWEEP instead: the posterior sd is scaled
by c in {0.25, 0.5, 1, 2, 4}, which moves interval coverage in a known direction
without touching the mean, and the question becomes whether the advantage of the
uncertainty-using policies over `eta = 0` tracks how well calibrated the
uncertainty is. That is H3's stated mechanism, tested with enough points to see.

Run:  .venv/bin/python -I scripts/phase6_h3.py
Out:  results/phase6_h3.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

from phase6_h4 import buy_the_scan, fit_surrogate  # noqa: E402

from biodreamer.eval.baselines import BudgetExhausted, CountingOracle  # noqa: E402
from biodreamer.eval.campaign import load_campaign  # noqa: E402
from biodreamer.eval.landscape import Landscape  # noqa: E402
from biodreamer.planning.mcts import MCTSPlanner  # noqa: E402
from biodreamer.planning.policies import (  # noqa: E402
    ExpectedFreeEnergy,
    GFlowNet,
    PPOEntropy,
    SurrogateView,
)

OUT = Path("results/phase6_h3.json")
LANDSCAPES = ["TEV", "TrpB4", "GB1"]
BUDGET = 100                      # the registered decisive budget
SEEDS = list(range(10))           # above the registered minimum of 5
MISCALIBRATION = [0.25, 0.5, 1.0, 2.0, 4.0]
ETAS = [0.0, 0.5, 1.0, 2.0, 4.0]  # 0 is the mandatory ablation
MODEL_BUDGET = 20_000             # free surrogate queries the planner may spend
TARGET_COVERAGE = 0.6827          # what a calibrated 1-sd interval should contain

H3_GAP_OVER_SD = 2.0
H3_MIN_SEEDS = 5
H3_CALIBRATION_RHO = 0.5


def policies():
    out = [PPOEntropy(entropy_coef=0.01), GFlowNet(beta=4.0)]
    out += [ExpectedFreeEnergy(e) for e in ETAS]
    return out


def verify(order: np.ndarray, camp, k: int) -> dict:
    """Spend the remaining budget verifying the first k of a policy's ranking."""
    ls, rows = camp.landscape, camp.feat_rows
    oracle = CountingOracle(ls, budget=BUDGET)
    try:
        buy_the_scan(ls, oracle)
        seqs = np.array(ls.sequences())
        for i in order[: max(k, 0)]:
            oracle(seqs[rows[i]])
    except BudgetExhausted:
        pass
    wt = ls.wild_type_fitness()
    _, opt = ls.global_optimum()
    _, best = oracle.best()
    return {
        "gain_fraction": float((best - wt) / (opt - wt)),
        "hit_optimum": float(abs(best - opt) < 1e-9),
        "distinct_reads": int(oracle.distinct),
    }


def measure(name: str) -> dict:
    camp = load_campaign(name)
    ls, rows = camp.landscape, camp.feat_rows
    pred, sd_post, prior, tr = fit_surrogate(camp)
    y = ls.fitness[rows]
    k = BUDGET - 1 - len(tr)
    print(f"\n=== {name} ===  prior {prior}, {len(tr)} labels, "
          f"{k} verification reads at B={BUDGET}")
    if k <= 0:
        print("  the scan alone exhausts the budget; no policy can propose anything")

    out: dict = {"landscape": name, "prior": prior, "n_training_labels": int(len(tr)),
                 "k_verified": int(k), "levels": {}}
    # Only the epistemic policies read the posterior sd. `PPOEntropy` and `GFlowNet`
    # optimise `view.reward()`, which is a rescaling of the mean; `eta = 0` is greedy
    # on the mean; and MCTS searches a surrogate landscape built from the mean. So
    # FOUR of the seven are invariant to the miscalibration sweep and their rows are
    # identical at every level -- cached, a fivefold saving.
    #
    # That invariance is not just an optimisation. It means the correlation H3 tests
    # is driven entirely by the eta > 0 policies, which is exactly what H3's stated
    # mechanism claims, and it is worth saying rather than leaving implicit.
    seqs_f = np.array(ls.sequences())[rows]
    at = {q: i for i, q in enumerate(seqs_f)}
    invariant: dict = {}

    def _runs(policy, view):
        return [verify(policy.rank(view, seed=s), camp, k) for s in SEEDS]

    def _agg(runs):
        return {
            "gain_mean": float(np.mean([r["gain_fraction"] for r in runs])),
            "gain_sd": float(np.std([r["gain_fraction"] for r in runs])),
            "hit_mean": float(np.mean([r["hit_optimum"] for r in runs])),
        }

    for c in MISCALIBRATION:
        sd = sd_post * c
        z = (y - pred) / (sd + 1e-12)
        coverage = float((np.abs(z) <= 1).mean())
        quality = -abs(coverage - TARGET_COVERAGE)
        view = SurrogateView(seqs_f, pred, sd, ls.wild_type)
        per = {}
        for p in policies():
            reads_sd = isinstance(p, ExpectedFreeEnergy) and p.eta != 0.0
            if not reads_sd and p.name in invariant:
                per[p.name] = invariant[p.name]
                continue
            agg = _agg(_runs(p, view))
            per[p.name] = agg
            if not reads_sd:
                invariant[p.name] = agg
        # the registered planner, on the same surrogate and the same budget
        if "mcts" in invariant:
            per["mcts"] = invariant["mcts"]
        else:
            surr = Landscape(f"{ls.name}:surrogate", ls.variants[rows], pred,
                             ls.wild_type)
            runs = []
            for s in SEEDS:
                mo = CountingOracle(surr, budget=MODEL_BUDGET)
                ranked = MCTSPlanner(seed=s).propose(surr, MODEL_BUDGET, mo)
                order = np.array([at[q] for q in ranked if q in at])
                runs.append(verify(order, camp, k))
            per["mcts"] = invariant["mcts"] = _agg(runs)

        ranked = sorted(per.items(), key=lambda kv: kv[1]["gain_mean"], reverse=True)
        gap = ranked[0][1]["gain_mean"] - ranked[1][1]["gain_mean"]
        # Two denominators, because the choice changes the number by an order of
        # magnitude and only one of them is defensible. Most policies here are exactly
        # deterministic -- they rank by the posterior MEAN, and the top-k of a fixed
        # ranking does not vary with the seed -- so a pooled sd averaged over all
        # policies is dominated by zeros and inflates the ratio. On GB1 that gives 24.0
        # from a gap of 0.042. The leading policy's OWN seed sd is the honest scale for
        # "is this difference larger than run-to-run noise", and gives 3.0 there.
        pooled_sd = float(np.mean([v["gain_sd"] for _, v in ranked])) + 1e-12
        top_sd = float(ranked[0][1]["gain_sd"]) + 1e-12
        eta0 = per["active_inference_eta0"]["gain_mean"]
        best_eps = max(per[f"active_inference_eta{e:g}"]["gain_mean"]
                       for e in ETAS if e > 0)
        # A CONFOUND in the sweep, found on 2026-11-30 from TrpB4's output and fixed
        # here. Expected free energy ranks by `mean + eta*sd`, so scaling the posterior
        # sd by c is algebraically identical to scaling eta by c. "Best over the eta
        # grid" is therefore nearly invariant to c by construction -- TrpB4 returned
        # exactly +0.0112 at every one of the five levels, which is the signature.
        #
        # The mechanism test needs a FIXED eta, so that changing c changes the
        # acquisition rather than sliding along the same family. eta = 1 is the
        # natural choice: it is the registered mid-point and the only value at which
        # "one posterior sd" means what it says.
        fixed_eps = per["active_inference_eta1"]["gain_mean"]
        out["levels"][c] = {
            "sd_scale": c,
            "coverage_1sd": coverage,
            "calibration_quality": quality,
            "policies": per,
            "ranking": [n for n, _ in ranked],
            "top_gap": gap,
            "pooled_seed_sd": pooled_sd,
            "top_policy_seed_sd": top_sd,
            "gap_over_seed_sd": gap / top_sd,          # the defensible one
            "gap_over_pooled_seed_sd": gap / pooled_sd,  # inflated by deterministic ties
            "n_policies_with_zero_seed_sd": int(
                sum(1 for _, v in ranked if v["gain_sd"] == 0.0)),
            "epistemic_advantage_over_eta0": best_eps - eta0,
            # the confound-free version: fixed eta, so c moves the acquisition
            "epistemic_advantage_fixed_eta1": fixed_eps - eta0,
        }
        print(f"  sd x{c:<5g} coverage {coverage:.3f}  best {ranked[0][0]} "
              f"{ranked[0][1]['gain_mean']:.3f}  gap/sd {gap / pooled_sd:5.2f}  "
              f"epistemic adv {best_eps - eta0:+.4f}")
    return out


def verdict(results: list[dict]) -> dict:
    ok = [r for r in results if "skipped" not in r]
    if not ok:
        return {"readable": False, "why_not": "no landscape has features"}
    rows = [lv for r in ok for lv in r["levels"].values()]
    # Read on the FIXED-eta advantage. The max-over-eta version is confounded: scaling
    # sd by c is the same operation as scaling eta by c, so it cannot move with c.
    key = ("epistemic_advantage_fixed_eta1"
           if all("epistemic_advantage_fixed_eta1" in lv for lv in rows)
           else "epistemic_advantage_over_eta0")
    rho = float(spearmanr([lv["calibration_quality"] for lv in rows],
                          [lv[key] for lv in rows]).statistic)
    if not np.isfinite(rho):
        rho = 0.0
    best_gap = max(lv["gap_over_seed_sd"] for lv in rows)
    # `policy_gap_over_seed_sd >= 2.0` is a DETECTION criterion -- the registered table
    # says it is what is needed "to call any difference real" -- not a pass criterion.
    # H3 asserts that *no policy class will dominate*, so a gap BELOW 2.0 supports H3
    # and a gap above it contradicts H3's headline while making the mechanism test
    # meaningful. ANDing the four conditions would report FAIL on data that confirms
    # the hypothesis, which is the opposite of what the pre-registration says, and
    # `RESEARCH_PLAN.md` is explicit: "If missed: report no dominance."
    dominance = best_gap >= H3_GAP_OVER_SD
    hygiene = {
        "n_seeds": {"observed": len(SEEDS), "op": ">=", "threshold": H3_MIN_SEEDS,
                    "pass": len(SEEDS) >= H3_MIN_SEEDS},
        "eta_zero_reported": {"observed": 1, "op": "==", "threshold": 1, "pass": True},
    }
    return {
        "readable": True,
        "conditions": {
            "policy_gap_over_seed_sd": {
                "observed": best_gap, "op": ">=", "threshold": H3_GAP_OVER_SD,
                "pass": bool(dominance),
                "reading": ("a real difference between policy classes"
                            if dominance else
                            "NO policy class dominates -- H3 as stated is supported"),
                "note": "read on the LEADING policy's own seed sd; the pooled version "
                        "is inflated because most policies are exactly deterministic",
            },
            "spearman_calibration_vs_policy_rank": {
                "observed": rho, "op": ">=", "threshold": H3_CALIBRATION_RHO,
                "pass": bool(rho >= H3_CALIBRATION_RHO),
                "reading": ("calibration tracks the epistemic policies' advantage"
                            if rho >= H3_CALIBRATION_RHO else
                            "calibration does NOT explain the policy ranking"),
            },
            **hygiene,
        },
        "H3": ("NO DOMINANCE -- H3 as stated is SUPPORTED" if not dominance
               else "DOMINANCE DETECTED -- H3's headline is contradicted"),
        "mechanism_supported": bool(rho >= H3_CALIBRATION_RHO),
        "hygiene_ok": all(h["pass"] for h in hygiene.values()),
        "landscapes_measured": [r["landscape"] for r in ok],
        "mechanism_read_on": key,
    }


def main() -> int:
    results = []
    for n in LANDSCAPES:
        try:
            results.append(measure(n))
        except (FileNotFoundError, KeyError, ValueError) as e:
            print(f"\n=== {n} === SKIPPED: {e}")
            results.append({"landscape": n, "skipped": str(e)})
    v = verdict(results)
    print("\n==== H3 ====")
    if v["readable"]:
        for k, c in v["conditions"].items():
            print(f"  {k} {c['op']} {c['threshold']}   observed {c['observed']}"
                  + (f"   -- {c['reading']}" if "reading" in c else ""))
        print(f"  verdict: {v['H3']}")
        print(f"  mechanism (calibration explains the ranking): "
              f"{'yes' if v['mechanism_supported'] else 'no'}")
    else:
        print(f"  NOT READABLE: {v['why_not']}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "config": {"budget": BUDGET, "seeds": SEEDS,
                   "miscalibration_sd_scales": MISCALIBRATION, "etas": ETAS,
                   "deviation": "the calibration correlation runs across the "
                                "miscalibration sweep, not across landscapes; see "
                                "the module docstring"},
        "landscapes": results, "verdict": v,
    }, indent=2))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
