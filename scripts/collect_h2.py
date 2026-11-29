"""Apply H2's registered thresholds to the Phase 4 arm runs. Decides nothing else.

Thresholds come from `plan.yaml` Step 4.2 and `PREREGISTRATION.md`:

    error_growth_slope_ratio   (A / B)  <= 0.75
    error_growth_gap_over_seed_sd       >= 2.0
    candidate_diversity_ratio  (A / B)  >= 1.10
    n_seeds                             >= 3
    few_step_fidelity (Step 4.1 gate)   >= 0.95

plus the **cost override**: if A's sampling cost exceeds 5x B's AND `accuracy_gain` is
< 10%, B is declared the better architecture regardless of the thresholds.

Two readings are fixed in PREREGISTRATION.md before any run, because both can decide H2:

* `error_growth_slope_ratio` is **not applicable** where B's own slope is <= 0. Step 3.4
  already measured that B's rollout error does not compound, so the quantity H2 asks A to
  improve may simply be absent. In that case the condition is NOT MET rather than waived,
  and the verdict rests on the co-primary `reward_corr_vs_measured` and on diversity.
* `accuracy_gain` is the relative improvement in mean `latent_vs_identity` over k, which
  stays well defined whatever the slope sign does.

    python scripts/collect_h2.py --dir results/pod_phase4
"""

from __future__ import annotations

import argparse
import glob
import json
import statistics as st
from pathlib import Path

SLOPE_RATIO_MAX = 0.75
GAP_OVER_SD_MIN = 2.0
DIVERSITY_RATIO_MIN = 1.10
N_SEEDS_MIN = 3
FEW_STEP_FIDELITY_MIN = 0.95
COST_OVERRIDE_RATIO = 5.0
COST_OVERRIDE_GAIN = 0.10


def mean_err(rec: dict) -> float:
    vals = [r["latent_vs_identity"] for r in rec.get("per_k", [])]
    return st.mean(vals) if vals else float("nan")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="results/pod_phase4")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    runs: dict[str, list[dict]] = {}
    for f in sorted(glob.glob(str(Path(args.dir) / "h2_*.json"))):
        if f.endswith("h2_summary.json"):
            continue
        r = json.loads(Path(f).read_text())
        runs.setdefault(r["arch"], []).append(r)
    if "b" not in runs:
        print("no 'b' arm found; H2 needs the deterministic baseline")
        return 1

    print(f"{'arm':<6}{'seeds':>6}{'slope':>10}{'slope sd':>10}{'mean err':>10}"
          f"{'rew corr k9':>12}{'diversity':>11}{'sec/trans':>11}{'fewstep':>9}")
    print("-" * 79)
    agg = {}
    for arch, rs in sorted(runs.items()):
        sl = [r["error_growth_slope"] for r in rs if "error_growth_slope" in r]
        errs = [mean_err(r) for r in rs]
        last = [r["per_k"][-1]["reward_corr_vs_measured"] for r in rs if r.get("per_k")]
        div = [r["candidate_diversity"] for r in rs]
        cost = [r["sec_per_transition"] for r in rs]
        fid = [r["few_step_fidelity"] for r in rs if "few_step_fidelity" in r]
        agg[arch] = {
            "n_seeds": len(rs),
            "slope_mean": st.mean(sl) if sl else float("nan"),
            "slope_sd": st.pstdev(sl) if len(sl) > 1 else 0.0,
            "mean_err": st.mean(errs), "mean_err_sd": st.pstdev(errs) if len(errs) > 1 else 0.0,
            "reward_corr_last": st.mean(last) if last else float("nan"),
            "diversity": st.mean(div), "cost": st.mean(cost),
            "few_step_fidelity": st.mean(fid) if fid else None,
        }
        a = agg[arch]
        fid_s = "-" if a["few_step_fidelity"] is None else f"{a['few_step_fidelity']:.4f}"
        print(f"{arch:<6}{a['n_seeds']:>6}{a['slope_mean']:>+10.5f}{a['slope_sd']:>10.5f}"
              f"{a['mean_err']:>10.4f}{a['reward_corr_last']:>12.4f}"
              f"{a['diversity']:>11.4f}{a['cost']:>11.6f}{fid_s:>9}")

    b = agg["b"]
    verdicts = {}
    for arch, a in agg.items():
        if arch == "b":
            continue
        v: dict = {"arch": arch}
        # Step 4.1 precondition
        v["few_step_fidelity"] = a["few_step_fidelity"]
        v["step_4_1_passes"] = (a["few_step_fidelity"] or 0) >= FEW_STEP_FIDELITY_MIN

        # primary: slope ratio, with the registered not-applicable rule
        if b["slope_mean"] <= 0:
            v["slope_ratio"] = None
            v["slope_condition"] = "NOT APPLICABLE - B does not compound (slope <= 0)"
            v["slope_passes"] = False
        else:
            v["slope_ratio"] = a["slope_mean"] / b["slope_mean"]
            v["slope_condition"] = f"{v['slope_ratio']:.3f} <= {SLOPE_RATIO_MAX}"
            v["slope_passes"] = v["slope_ratio"] <= SLOPE_RATIO_MAX

        # A seed standard deviation needs at least two seeds. With one, `slope_sd` is
        # exactly 0 and any epsilon floor turns the ratio into ~1e12 and reports a
        # spurious PASS on the clause that exists to rule out seed noise. Undefined is
        # reported as undefined, and the clause fails.
        n_min = min(a["n_seeds"], b["n_seeds"])
        if n_min < 2:
            v["gap_over_seed_sd"] = None
            v["gap_passes"] = False
        else:
            sd = max(a["slope_sd"], b["slope_sd"], 1e-12)
            v["gap_over_seed_sd"] = abs(a["slope_mean"] - b["slope_mean"]) / sd
            v["gap_passes"] = v["gap_over_seed_sd"] >= GAP_OVER_SD_MIN
        v["n_seeds"] = min(a["n_seeds"], b["n_seeds"])
        v["seeds_pass"] = v["n_seeds"] >= N_SEEDS_MIN
        v["diversity_ratio"] = a["diversity"] / b["diversity"] if b["diversity"] else float("nan")
        v["diversity_passes"] = v["diversity_ratio"] >= DIVERSITY_RATIO_MIN
        v["reward_corr_last_A"] = a["reward_corr_last"]
        v["reward_corr_last_B"] = b["reward_corr_last"]

        v["cost_ratio"] = a["cost"] / b["cost"] if b["cost"] else float("inf")
        v["accuracy_gain"] = (b["mean_err"] - a["mean_err"]) / abs(b["mean_err"]) \
            if b["mean_err"] else float("nan")
        v["cost_override"] = (v["cost_ratio"] > COST_OVERRIDE_RATIO
                              and v["accuracy_gain"] < COST_OVERRIDE_GAIN)
        v["h2_passes"] = (v["step_4_1_passes"] and v["slope_passes"] and v["gap_passes"]
                          and v["seeds_pass"] and v["diversity_passes"]
                          and not v["cost_override"])
        verdicts[arch] = v

        print(f"\n--- {arch} vs b ---")
        print(f"  Step 4.1 few_step_fidelity {a['few_step_fidelity']}  "
              f">= {FEW_STEP_FIDELITY_MIN}  {'PASS' if v['step_4_1_passes'] else 'FAIL'}")
        print(f"  slope ratio            {v['slope_condition']}  "
              f"{'PASS' if v['slope_passes'] else 'FAIL'}")
        gap_s = ("undefined (needs >= 2 seeds)" if v["gap_over_seed_sd"] is None
                 else f"{v['gap_over_seed_sd']:.2f} >= {GAP_OVER_SD_MIN}")
        print(f"  gap / seed sd          {gap_s}  "
              f"{'PASS' if v['gap_passes'] else 'FAIL'}")
        print(f"  n_seeds                {v['n_seeds']} >= {N_SEEDS_MIN}  "
              f"{'PASS' if v['seeds_pass'] else 'FAIL'}")
        print(f"  diversity ratio        {v['diversity_ratio']:.3f} >= "
              f"{DIVERSITY_RATIO_MIN}  {'PASS' if v['diversity_passes'] else 'FAIL'}")
        print(f"  reward corr vs measured at max k:  A {v['reward_corr_last_A']:+.4f}  "
              f"B {v['reward_corr_last_B']:+.4f}   (co-primary, scale-free)")
        print(f"  cost ratio             {v['cost_ratio']:.1f}x   accuracy gain "
              f"{v['accuracy_gain']:+.1%}")
        if v["cost_override"]:
            print(f"  COST OVERRIDE TRIPPED: >{COST_OVERRIDE_RATIO}x cost for "
                  f"<{COST_OVERRIDE_GAIN:.0%} gain -> B is the better architecture")
        print(f"  -> H2 for {arch}: {'PASS' if v['h2_passes'] else 'FAIL'}")

    any_pass = any(v["h2_passes"] for v in verdicts.values())
    print(f"\nH2 VERDICT: {'PASS' if any_pass else 'FAIL'}"
          f"{'' if any_pass else ' - report B as sufficient and simplify the architecture'}")

    if args.out:
        Path(args.out).write_text(json.dumps(
            {"per_arm": agg, "verdicts": verdicts, "h2_passes": any_pass}, indent=2))
        print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
