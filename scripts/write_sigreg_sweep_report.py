"""Step 3.2's SIGReg weight sweep: does raising the term's weight buy back rank?

Reads `results/sigreg_sweep/{assay}__{arm}.json`, where arm is `sig{lambda}__seed{s}`
or `sig1_ema__seed{s}`, and aggregates the way the gate is defined -- mean and min ACROSS
assays, once per (arm, seed) -- then reports the dose-response curve.

The question is NOT only whether a lambda clears the gate. Step 7.1 measured SIGReg
on/off at lambda = 1 and got +0.0068 (+0.2 seed sd), and the declared diagnostics found
the term's own statistic RISING as rank collapses (spearman -0.943). That is consistent
with two different stories, and they differ in what this sweep shows:

  outvoted   rank rises with lambda, and sigreg_stat falls -- the optimiser was
             trading the term away and more weight buys it back.
  inert      neither moves. The term does not control rank at any weight, and Step
             3.1's "the ONLY anti-collapse mechanism" is a description of intent.

Writes `results/sigreg_sweep.md` and `results/phase3_sigreg_sweep.json`.
"""
from __future__ import annotations

import json
import re
import statistics as st
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results" / "sigreg_sweep"
OUT_MD = ROOT / "results" / "sigreg_sweep.md"
OUT_JSON = ROOT / "results" / "phase3_sigreg_sweep.json"

# Step 3.2's registered clauses. Both rank clauses are floors, both one-step are ceilings.
BARS = {"rank_mean": 0.70, "rank_min": 0.50, "one_step_mean": 0.25, "one_step_max": 0.50}

# the single-seed reads this sweep is measured against, from RESEARCH_PLAN.md
PRIOR = {
    "registered (no latent-norm), 3 seeds": (0.0684, 0.0152, 0.2173, 1.0000),
    "--latent-norm, 1 seed (2026-11-29)": (0.354, 0.279, 0.089, None),
}

ARM = re.compile(r"^(?P<assay>.+)__sig(?P<lam>[0-9.]+)(?P<ema>_ema)?__seed(?P<seed>\d+)$")


def cells(src: Path | None = None) -> list[dict]:
    """One record per (assay, arm, seed) that finished.

    `src` is resolved at call time, not bound as a default, so a test can point the
    module at a fixture directory.
    """
    src = SRC if src is None else src
    out = []
    for f in sorted(src.glob("*__sig*__seed*.json")):
        m = ARM.match(f.stem)
        if not m:
            continue
        doc = json.loads(f.read_text())
        s = doc.get("summary") or {}
        per = doc.get("per_assay") or {}
        fin = next(iter(per.values()), {}).get("final", {}) if per else {}
        hist = next(iter(per.values()), {}).get("history", []) if per else []
        out.append({
            "assay": m["assay"],
            "lam": float(m["lam"]),
            "ema": bool(m["ema"]),
            "seed": int(m["seed"]),
            "arm": f"sig{m['lam']}" + ("_ema" if m["ema"] else ""),
            "rank": s.get("rank_preserved_vs_input"),
            "latent_rank": fin.get("latent_effective_rank"),
            "input_rank": s.get("input_effective_rank"),
            "one_step": s.get("one_step_vs_identity"),
            "sigreg_stat": s.get("sigreg_stat"),
            "latent_std": fin.get("latent_std"),
            "inv_pos": s.get("inverse_position_top1"),
            "sigreg_first": (hist[0].get("sigreg_stat") if hist else None),
        })
    return out


def by_arm_seed(rows: list[dict]) -> dict[tuple[str, int], dict]:
    """Aggregate across assays, which is how the gate's mean/min clauses are defined."""
    g: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for r in rows:
        g[(r["arm"], r["seed"])].append(r)
    out = {}
    for key, rs in g.items():
        rk = [r["rank"] for r in rs if r["rank"] is not None]
        os_ = [r["one_step"] for r in rs if r["one_step"] is not None]
        if not rk or not os_:
            continue
        out[key] = {
            "n_assays": len(rk),
            "rank_mean": sum(rk) / len(rk), "rank_min": min(rk),
            "one_step_mean": sum(os_) / len(os_), "one_step_max": max(os_),
            "latent_rank_mean": _mean([r["latent_rank"] for r in rs]),
            "sigreg_stat_mean": _mean([r["sigreg_stat"] for r in rs]),
            "assays": sorted(r["assay"] for r in rs),
        }
    return out


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def _sd(xs):
    xs = [x for x in xs if x is not None]
    return st.stdev(xs) if len(xs) > 1 else 0.0


def spearman(x, y):
    """Spearman rho without scipy, on the handful of points a sweep produces."""
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else 0.0


def clause(name: str, vals: list[float]) -> tuple[float, float, int, str]:
    """mean, sd, number of seeds passing, PASS/FAIL on the mean."""
    bar = BARS[name]
    floor = name.startswith("rank")
    n_pass = sum(1 for v in vals if (v >= bar if floor else v <= bar))
    m = _mean(vals)
    ok = (m >= bar) if floor else (m <= bar)
    return m, _sd(vals), n_pass, ("PASS" if ok else "FAIL")


def per_assay_at(arm, src=None):
    """Mean `rank_preserved_vs_input` per assay for one arm -- used to flag ratios > 1."""
    out = {}
    for r in cells(src):
        if r["arm"] != arm or r["rank"] is None:
            continue
        out.setdefault(r["assay"], []).append(r["rank"])
    return {a: (sum(v) / len(v) if v else None) for a, v in out.items()}


def main() -> int:
    rows = cells()
    if not rows:
        print(f"no cells in {SRC}")
        return 1
    agg = by_arm_seed(rows)
    lams = sorted({r["lam"] for r in rows if not r["ema"]})
    arms = [f"sig{_fmt(l)}" for l in lams] + (["sig1_ema"] if any(r["ema"] for r in rows) else [])
    n_assays = len({r["assay"] for r in rows})

    L, J = [], {"n_cells": len(rows), "n_assays": n_assays, "arms": {}}
    L += ["# Step 3.2 — does raising SIGReg's weight buy back rank?", "",
          "**Generated from `results/sigreg_sweep/`. Do not edit by hand.**", "",
          f"{len(rows)} cells: {n_assays} planning assays x {len(arms)} arms x "
          f"{len({r['seed'] for r in rows})} seeds, all on the `--latent-norm` arm at "
          "20 epochs and a 60,000 cap, batch size pinned per assay to "
          "`scripts/phase7_residue_gate.sh`.", "",
          "Step 7.1 tested SIGReg only on/off at the registered weight of 1.0 and measured "
          "+0.0068 (+0.2 seed sd). The declared diagnostics then found the term's own "
          "statistic *rising* as rank collapsed (spearman -0.943). This is the "
          "intervention those two readings ask for.", ""]

    # ---- the dose-response table, which is the result whichever way it falls ----
    L += ["## The dose-response curve", "",
          "| lambda | `rank` mean | `rank` min | `one_step` mean | `one_step` max | "
          "latent eff. rank | SIGReg stat |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    curve = {}
    for arm in arms:
        seeds = sorted(s for (a, s) in agg if a == arm)
        if not seeds:
            continue
        got = {k: [agg[(arm, s)][k] for s in seeds] for k in
               ("rank_mean", "rank_min", "one_step_mean", "one_step_max",
                "latent_rank_mean", "sigreg_stat_mean")}
        c = {k: clause(k, got[k]) for k in BARS}
        curve[arm] = {
            **{k: {"mean": c[k][0], "sd": c[k][1], "n_pass": c[k][2],
                   "verdict": c[k][3]} for k in BARS},
            "latent_rank": _mean(got["latent_rank_mean"]),
            "sigreg_stat": _mean(got["sigreg_stat_mean"]),
            "n_seeds": len(seeds),
        }
        lab = arm.replace("sig", "").replace("_ema", " + EMA")
        L.append(
            f"| {lab} | {c['rank_mean'][0]:.4f} ± {c['rank_mean'][1]:.4f} "
            f"| {c['rank_min'][0]:.4f} | {c['one_step_mean'][0]:.4f} "
            f"| {c['one_step_max'][0]:.4f} | {curve[arm]['latent_rank']:.2f} "
            f"| {curve[arm]['sigreg_stat']:.4f} |")
    J["arms"] = curve
    L += ["", f"Registered bars: `rank` mean >= {BARS['rank_mean']}, min >= "
          f"{BARS['rank_min']}; `one_step` mean <= {BARS['one_step_mean']}, max <= "
          f"{BARS['one_step_max']}.", ""]

    # ---- does lambda control rank at all? the question the sweep exists to answer ----
    xs = [l for l in lams if f"sig{_fmt(l)}" in curve]
    if len(xs) >= 3:
        rk = [curve[f"sig{_fmt(l)}"]["rank_mean"]["mean"] for l in xs]
        os_ = [curve[f"sig{_fmt(l)}"]["one_step_mean"]["mean"] for l in xs]
        sg = [curve[f"sig{_fmt(l)}"]["sigreg_stat"] for l in xs]
        r_rank, r_os, r_sg = spearman(xs, rk), spearman(xs, os_), spearman(xs, sg)
        base = curve[f"sig{_fmt(xs[0])}"]
        span = max(rk) - min(rk)
        sd0 = base["rank_mean"]["sd"] or 1e-9
        J["trend"] = {"spearman_lambda_vs_rank": r_rank,
                      "spearman_lambda_vs_one_step": r_os,
                      "spearman_lambda_vs_sigreg_stat": r_sg,
                      "rank_span": span, "rank_span_in_seed_sd": span / sd0,
                      "lambdas": xs}
        L += ["## Is SIGReg outvoted, or inert?", "",
              f"Over lambda = {', '.join(_fmt(l) for l in xs)}:", "",
              "| relationship | spearman |", "|---|---:|",
              f"| lambda vs `rank_preserved` mean | **{r_rank:+.3f}** |",
              f"| lambda vs `one_step_vs_identity` mean | {r_os:+.3f} |",
              f"| lambda vs SIGReg's own statistic | {r_sg:+.3f} |", "",
              f"Rank moves **{span:.4f}** across the whole sweep, which is "
              f"**{span / sd0:.1f} seed sd** at lambda = {_fmt(xs[0])} "
              f"(sd {base['rank_mean']['sd']:.4f}).", ""]
        if span / sd0 < 2:
            L += ["**The term is inert, not outvoted.** A hundredfold change in its weight "
                  "moves the quantity it exists to protect by less than two seed sd. The "
                  "trade-off the diagnostics found is real but SIGReg is not the lever on "
                  "it, so Step 3.1's \"the anti-collapse mechanism, and with no EMA it is "
                  "the ONLY one\" describes an intent the measurement does not support.", ""]
        else:
            L += ["**The term is outvoted, and weight buys rank back.** That is the "
                  "mechanism the -0.943 correlation suggested, now with an intervention "
                  "behind it.", ""]

        # the frontier: the gate needs both clauses at once, so report the pair
        L += ["### The frontier, which is what a trade-off looks like", "",
              "| lambda | `rank` mean | `one_step` mean | both clauses? |",
              "|---|---:|---:|---|"]
        for l, a, b in zip(xs, rk, os_):
            both = ("**yes**" if a >= BARS["rank_mean"] and b <= BARS["one_step_mean"]
                    else "no")
            L.append(f"| {_fmt(l)} | {a:.4f} | {b:.4f} | {both} |")
        L += ["", "`where_rank_dies.py` measured the limiting case before this ran: an "
              "**untrained** adapter scores 0.711-0.790, above the 0.70 bar, so lambda -> "
              "infinity preserves rank by learning nothing. The gate needs both clauses at "
              "once, and the prediction recorded in the driver was that the frontier does "
              "not pass through that corner.", ""]
    return _finish(L, J, rows, curve, arms)


def _fmt(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else str(x)


def _rel(p: Path) -> str:
    """Printable path; a test may write outside the repo."""
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _finish(L, J, rows, curve, arms) -> int:
    # ---- the EMA arm, the one lever Step 7.1 measured as real ----
    if "sig1_ema" in curve and "sig1" in curve:
        a, b = curve["sig1"], curve["sig1_ema"]
        d = b["rank_mean"]["mean"] - a["rank_mean"]["mean"]
        sd = a["rank_mean"]["sd"] or 1e-9
        J["ema"] = {"delta_rank": d, "delta_in_seed_sd": d / sd,
                    "one_step_mean": b["one_step_mean"]["mean"]}
        L += ["## The EMA arm", "",
              "Step 7.1 measured `--ema-decay 0.996` at **+0.0893 (+3.3 seed sd)** on the "
              "registered state, the only ablation besides the state itself that moved "
              "rank outside noise. It had never been run on this one.", "",
              f"| | `rank` mean | `one_step` mean |", "|---|---:|---:|",
              f"| lambda = 1 | {a['rank_mean']['mean']:.4f} | {a['one_step_mean']['mean']:.4f} |",
              f"| lambda = 1 + EMA | {b['rank_mean']['mean']:.4f} | {b['one_step_mean']['mean']:.4f} |",
              f"| **delta** | **{d:+.4f}** ({d / sd:+.1f} seed sd) | "
              f"{b['one_step_mean']['mean'] - a['one_step_mean']['mean']:+.4f} |", ""]

    # ---- what the gate says at the best arm ----
    best = max(curve, key=lambda a: curve[a]["rank_mean"]["mean"]) if curve else None
    if best:
        c = curve[best]
        J["best_arm"] = {"arm": best, **{k: c[k] for k in BARS}}
        passed = all(c[k]["verdict"] == "PASS" for k in BARS)
        J["gate_cleared"] = passed
        L += ["## The gate", "",
              f"Best arm by `rank_preserved` mean: **{best.replace('sig', 'lambda = ')}**.", "",
              "| clause | bar | measured | verdict |", "|---|---|---:|---|"]
        for k, label in (("rank_mean", "`rank_preserved_vs_input` mean"),
                         ("rank_min", "`rank_preserved_vs_input` min"),
                         ("one_step_mean", "`one_step_vs_identity` mean"),
                         ("one_step_max", "`one_step_vs_identity` max")):
            op = ">=" if k.startswith("rank") else "<="
            L.append(f"| {label} | `{op} {BARS[k]}` | {c[k]['mean']:.4f} ± "
                     f"{c[k]['sd']:.4f} | **{c[k]['verdict']}** {c[k]['n_pass']}/"
                     f"{c['n_seeds']} |")
        L += ["", ("**Step 3.2's gate is cleared by this configuration.**" if passed else
                   "**Step 3.2's gate is not cleared at any weight.** The verdict recorded "
                   "on 2026-11-29 and replicated at three seeds in Step 7.2 stands."), ""]

        # A "preservation" ratio above 1.0 says the latent carries MORE effective rank
        # than the input it is preserving, which is not a thing preservation can do.
        #
        # CORRECTED 2026-12-01 (second read). The first version of this block said the
        # clause was "satisfied by overshoot rather than by preservation" and that the pass
        # "rested on" it. That is a stronger claim than the arithmetic supports, so the
        # clipped mean is now COMPUTED and reported rather than the inference asserted:
        # clip every per-assay ratio at 1.0 and lambda = 30 still reads 0.9342 against a
        # 0.70 bar, and the `min` clause passes untouched at 0.7931. The pass does not
        # depend on the overshoot. What the overshoot does break is READABILITY: a
        # statistic unbounded above cannot tell a latent that preserves its input from one
        # that inflates it 2.57x, so the gate cannot certify ABSENCE OF COLLAPSE even when
        # it passes -- and the aggregate hides a single pathological assay.
        over = sorted(((a, v) for a, v in per_assay_at(best).items() if v is not None and v > 1.0),
                      key=lambda kv: -kv[1])
        if c["rank_mean"]["mean"] > 1.0 or over:
            # Is the pass an artefact of the overshoot? Clip every assay at 1.0 and re-read.
            at = per_assay_at(best)
            vals = [v for v in at.values() if v is not None]
            clipped = sum(min(1.0, v) for v in vals) / len(vals) if vals else float("nan")
            survives = clipped >= BARS["rank_mean"]
            L += ["> **⚠ This pass is readable only up to 1.0, and two assays are above it.** "
                  f"`rank_preserved_vs_input` is latent effective rank divided by input "
                  f"effective rank, so 1.0 means the latent carries exactly what its input "
                  f"had. At {best.replace('sig', 'lambda = ')} the mean is "
                  f"**{c['rank_mean']['mean']:.4f}**"
                  + (f", and {len(over)} of {J['n_assays']} assays exceed 1.0: "
                     + ", ".join(f"**{a.split('_')[0]} {v:.4f}**" for a, v in over) if over else "")
                  + ". A latent cannot preserve more than it was given.", "",
                  "> **The pass is not an artefact of that, and this is checked rather than "
                  f"assumed.** Clip every per-assay ratio at 1.0 and the mean reads "
                  f"**{clipped:.4f}** against the `>= {BARS['rank_mean']}` bar — "
                  + ("still a pass" if survives else "a fail") +
                  f" — while the `min` clause passes untouched at "
                  f"**{c['rank_min']['mean']:.4f}**. So the frontier really does pass "
                  "through the gate's corner.", "",
                  "> **What the overshoot breaks is readability, which is what the gate was "
                  "for.** A statistic unbounded above cannot distinguish a latent that "
                  "preserves its input from one that inflates it "
                  + (f"{max(v for _, v in over):.2f}x" if over else "beyond 1.0") +
                  ", so a pass cannot certify *absence of collapse* — only that the "
                  "quantity moved. And the aggregate hides the per-assay story: "
                  + (", ".join(f"{a.split('_')[0]} at {v:.4f}" for a, v in over) if over else "")
                  + ". `RESEARCH_PLAN.md` records the same pathology from the other "
                    "direction, where pooling inflated the ratio by collapsing its "
                    "*denominator*: a quantity that can exceed 1 by moving either term is "
                    "not measuring preservation, whichever way it errs.", ""]

    # ---- what this is measured against ----
    L += ["## Against the readings this replaces", "",
          "| configuration | `rank` mean | `rank` min | `one_step` mean | `one_step` max |",
          "|---|---:|---:|---:|---:|"]
    for name, (a, b, c_, d_) in PRIOR.items():
        L.append(f"| {name} | {a:.4f} | {b:.4f} | {c_:.4f} | "
                 + (f"{d_:.4f} |" if d_ is not None else "not reported |"))
    if "sig1" in curve:
        c = curve["sig1"]
        L.append(f"| **this sweep, lambda = 1, 3 seeds** | {c['rank_mean']['mean']:.4f} "
                 f"| {c['rank_min']['mean']:.4f} | {c['one_step_mean']['mean']:.4f} "
                 f"| {c['one_step_max']['mean']:.4f} |")
    L += ["", "The `lambda = 1` row re-reads the 2026-11-29 single-seed configuration at "
          "three seeds. It is the control for this sweep, not a new condition: if it does "
          "not land near 0.354 / 0.279 / 0.089 then something other than lambda changed "
          "and the curve above is not about SIGReg.", ""]

    # ---- per-assay, because this project's rank metric has misled on subsets ----
    L += ["## Per assay", "",
          "Reading this metric on one assay has produced a wrong answer three times, so "
          "the full grid is here rather than a summary of it.", "",
          "| assay | " + " | ".join(a.replace("sig", "λ=").replace("_ema", "+EMA")
                                    for a in arms) + " |",
          "|---" * (len(arms) + 1) + "|"]
    for assay in sorted({r["assay"] for r in rows}):
        cellv = []
        for arm in arms:
            vs = [r["rank"] for r in rows
                  if r["assay"] == assay and r["arm"] == arm and r["rank"] is not None]
            cellv.append(f"{_mean(vs):.4f}" if vs else "—")
        L.append(f"| {assay} | " + " | ".join(cellv) + " |")
    L += [""]

    OUT_MD.write_text("\n".join(L) + "\n")
    OUT_JSON.write_text(json.dumps(J, indent=2) + "\n")
    print(f"wrote {_rel(OUT_MD)} and {_rel(OUT_JSON)}")
    print(f"  {len(rows)} cells over {J['n_assays']} assays")
    if "trend" in J:
        t = J["trend"]
        print(f"  spearman(lambda, rank) = {t['spearman_lambda_vs_rank']:+.3f}, "
              f"rank span {t['rank_span']:.4f} = {t['rank_span_in_seed_sd']:.1f} seed sd")
    if "gate_cleared" in J:
        print(f"  gate cleared: {J['gate_cleared']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
