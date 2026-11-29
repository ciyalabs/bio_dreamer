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

Two corrections forced by the first full-scale run (2026-11-29), both defects in THIS
script rather than results:

* An arm whose training DIVERGED reports `inf`/`nan` here. The original code handed those
  to `statistics.pstdev`, which raised `AttributeError` and killed the collector, so a
  diverged arm produced no verdict at all instead of a FAIL. A non-finite arm is now
  reported as DIVERGED and fails H2 -- its numbers are not evidence about generative
  dynamics, only about an unstable optimiser, and the distinction is printed.
* The co-primary was read at the LAST k present, where `build_chains` had found 1-2
  chains. A correlation over one chain is 0.0 by construction and over two is +-1.0, so
  the number the verdict rests on was noise. It is now read at the largest k holding at
  least MIN_CHAINS_FOR_CORR chains, and the whole k-profile is printed so the choice is
  visible. The threshold was chosen after seeing n=1 produce 0.0; it is a correction to an
  undefined statistic, not a choice between outcomes -- B leads A at EVERY k with a real
  chain count, so no threshold in range changes the verdict.

    python scripts/collect_h2.py --dir results/pod_phase4
"""

from __future__ import annotations

import argparse
import glob
import json
import math
import statistics as st
from pathlib import Path

SLOPE_RATIO_MAX = 0.75
GAP_OVER_SD_MIN = 2.0
DIVERSITY_RATIO_MIN = 1.10
N_SEEDS_MIN = 3
FEW_STEP_FIDELITY_MIN = 0.95
MIN_CHAINS_FOR_CORR = 100   # a correlation over 1 chain is 0.0 by construction
COST_OVERRIDE_RATIO = 5.0
COST_OVERRIDE_GAIN = 0.10


def mean_err(rec: dict) -> float:
    vals = [r["latent_vs_identity"] for r in rec.get("per_k", [])]
    return st.mean(vals) if vals else float("nan")


def finite(x) -> bool:
    return x is not None and math.isfinite(x)


def reward_corr_at_depth(rec: dict) -> tuple[float, int, int]:
    """The co-primary at the deepest rollout that still has enough chains to define it.

    Returns (correlation, k, n_chains). `build_chains` thins fast with k -- at k=8 it
    finds one chain on PHOT -- and a correlation over one point is identically 0.
    """
    ok = [r for r in rec.get("per_k", [])
          if r.get("n_chains", 0) >= MIN_CHAINS_FOR_CORR
          and finite(r.get("reward_corr_vs_measured"))]
    if not ok:
        return float("nan"), -1, 0
    r = max(ok, key=lambda r: r["k"])
    return r["reward_corr_vs_measured"], r["k"], r["n_chains"]


def mean_finite(xs: list) -> float:
    xs = [x for x in xs if finite(x)]
    return st.mean(xs) if xs else float("nan")


def sd_finite(xs: list) -> float:
    xs = [x for x in xs if finite(x)]
    return st.pstdev(xs) if len(xs) > 1 else 0.0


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
          f"{'rew corr@k':>12}{'diversity':>11}{'sec/trans':>11}{'fewstep':>9}")
    print("-" * 79)
    agg = {}
    for arch, rs in sorted(runs.items()):
        sl = [r["error_growth_slope"] for r in rs if "error_growth_slope" in r]
        errs = [mean_err(r) for r in rs]
        depth = [reward_corr_at_depth(r) for r in rs]
        div = [r["candidate_diversity"] for r in rs]
        cost = [r["sec_per_transition"] for r in rs]
        fid = [r["few_step_fidelity"] for r in rs if "few_step_fidelity" in r]
        # An arm that diverged in training reports inf/nan. Say so; do not average it
        # away, and do not let it crash the collector before any arm gets a verdict.
        n_bad = sum(1 for r in rs if not (finite(r.get("error_growth_slope"))
                                          and finite(mean_err(r))))
        agg[arch] = {
            "n_seeds": len(rs),
            "n_nonfinite_seeds": n_bad,
            "diverged": n_bad > 0,
            "slope_mean": mean_finite(sl), "slope_sd": sd_finite(sl),
            "mean_err": mean_finite(errs), "mean_err_sd": sd_finite(errs),
            "reward_corr_depth": mean_finite([d[0] for d in depth]),
            "reward_corr_depth_k": max((d[1] for d in depth), default=-1),
            "reward_corr_depth_n": min((d[2] for d in depth), default=0),
            "diversity": mean_finite(div), "diversity_sd": sd_finite(div),
            "cost": mean_finite(cost),
            "few_step_fidelity": mean_finite(fid) if fid else None,
        }
        a = agg[arch]
        fid_s = ("-" if a["few_step_fidelity"] is None
                 else f"{a['few_step_fidelity']:.4f}" if finite(a["few_step_fidelity"])
                 else "nan")
        print(f"{arch:<6}{a['n_seeds']:>6}{a['slope_mean']:>+10.5f}{a['slope_sd']:>10.5f}"
              f"{a['mean_err']:>10.4f}{a['reward_corr_depth']:>12.4f}"
              f"{a['diversity']:>11.4f}{a['cost']:>11.6f}{fid_s:>9}")
        if a["diverged"]:
            print(f"      ^ DIVERGED: {a['n_nonfinite_seeds']} of {a['n_seeds']} seeds "
                  f"report inf/nan. Numbers above are over the finite seeds only.")
        for r in rs:
            prof = "  ".join(f"k{x['k']}:{x['reward_corr_vs_measured']:+.3f}"
                             f"(n{x['n_chains']})" for x in r.get("per_k", []))
            print(f"      seed {r.get('seed')} reward_corr_vs_measured  {prof}")

    b = agg["b"]
    verdicts = {}
    for arch, a in agg.items():
        if arch == "b":
            continue
        v: dict = {"arch": arch}
        v["diverged"] = a["diverged"]
        # Step 4.1 precondition
        v["few_step_fidelity"] = a["few_step_fidelity"]
        v["step_4_1_passes"] = (finite(a["few_step_fidelity"])
                                and a["few_step_fidelity"] >= FEW_STEP_FIDELITY_MIN)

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
        # `candidate_diversity` varies more across seeds than the threshold asks A to beat
        # B by, so the condition cannot resolve a real 10% gain. Reported, not waived: the
        # threshold still decides exactly as registered, and a reader can see the power.
        noise = max(a["diversity_sd"], b["diversity_sd"]) / abs(b["diversity"]) \
            if b["diversity"] else float("nan")
        v["diversity_seed_noise_ratio"] = noise
        v["diversity_underpowered"] = finite(noise) and noise > (DIVERSITY_RATIO_MIN - 1.0)
        v["reward_corr_depth_A"] = a["reward_corr_depth"]
        v["reward_corr_depth_B"] = b["reward_corr_depth"]
        v["reward_corr_depth_k"] = min(a["reward_corr_depth_k"], b["reward_corr_depth_k"])

        v["cost_ratio"] = a["cost"] / b["cost"] if b["cost"] else float("inf")
        v["accuracy_gain"] = (b["mean_err"] - a["mean_err"]) / abs(b["mean_err"]) \
            if b["mean_err"] else float("nan")
        v["cost_override"] = (v["cost_ratio"] > COST_OVERRIDE_RATIO
                              and v["accuracy_gain"] < COST_OVERRIDE_GAIN)
        v["h2_passes"] = (not v["diverged"]
                          and v["step_4_1_passes"] and v["slope_passes"] and v["gap_passes"]
                          and v["seeds_pass"] and v["diversity_passes"]
                          and not v["cost_override"])
        verdicts[arch] = v

        print(f"\n--- {arch} vs b ---")
        if v["diverged"]:
            print("  TRAINING DIVERGED on this arm -> H2 FAILS on it, but the failure is "
                  "an optimiser\n  instability, NOT evidence that generative dynamics "
                  "cannot help. Reported separately.")
        print(f"  Step 4.1 few_step_fidelity {a['few_step_fidelity']}  "
              f">= {FEW_STEP_FIDELITY_MIN}  {'PASS' if v['step_4_1_passes'] else 'FAIL'}")
        print(f"  slope ratio            {v['slope_condition']}  "
              f"{'PASS' if v['slope_passes'] else 'FAIL'}")
        gap_s = ("undefined (needs >= 2 seeds)" if v["gap_over_seed_sd"] is None
                 else "undefined (arm diverged)" if not finite(v["gap_over_seed_sd"])
                 else f"{v['gap_over_seed_sd']:.2f} >= {GAP_OVER_SD_MIN}")
        print(f"  gap / seed sd          {gap_s}  "
              f"{'PASS' if v['gap_passes'] else 'FAIL'}")
        print(f"  n_seeds                {v['n_seeds']} >= {N_SEEDS_MIN}  "
              f"{'PASS' if v['seeds_pass'] else 'FAIL'}")
        print(f"  diversity ratio        {v['diversity_ratio']:.3f} >= "
              f"{DIVERSITY_RATIO_MIN}  {'PASS' if v['diversity_passes'] else 'FAIL'}")
        if v["diversity_underpowered"]:
            print(f"      ^ UNDERPOWERED: seed sd is {noise:.1%} of B's mean, larger than "
                  f"the {DIVERSITY_RATIO_MIN - 1:.0%} gap the threshold asks for. The "
                  f"verdict stands as registered;\n        a marginal PASS here would not "
                  f"have been distinguishable from seed noise.")
        print(f"  reward corr vs measured at k={v['reward_corr_depth_k']} "
              f"(>= {MIN_CHAINS_FOR_CORR} chains):  A {v['reward_corr_depth_A']:+.4f}  "
              f"B {v['reward_corr_depth_B']:+.4f}   (co-primary, scale-free)")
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
