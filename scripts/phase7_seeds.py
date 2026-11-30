"""Step 7.2 -- how many seeds every headline number actually rests on.

"Headline number" needs a definition that cannot be chosen after seeing the answer, so
this takes the one the project already registered: **a headline number is a metric with
a threshold in plan.yaml**. There are 32 of them besides Step 7.2's own, spread over
H1-H4 and the hard gates, and they are exactly the numbers that decided something.

For each, the seed count is read in this order:

  1. an `n_seeds` metric recorded on the run that carries the threshold metric -- the
     honest source, because a run that aggregates 20 seeds internally records one row;
  2. a `seeds` or `n_seeds` field in the run's VARIANT -- Phase 4 records its seed count
     there rather than as a metric;
  3. failing both, the number of distinct non-null `seed` values across the runs that
     carry it;
  4. a metric with no run at all is reported as NOT MEASURED and excluded from the
     minimum -- a number that was never produced cannot be produced at three seeds, and
     folding it in as a zero would make the gate fail for the wrong reason.

A quantity with no stochastic input cannot be re-seeded and should not be counted as
under-seeded. That exemption is DEMONSTRATED rather than asserted: a metric is excluded
only when `scripts/phase7_repro.py` has re-run the computation that produces it and
found the result identical. An unverified claim of determinism counts as one seed.

The script decides nothing beyond that. It prints the census, writes it, and leaves the
`min_seeds_on_headline >= 3` comparison to the tracker.
"""

from __future__ import annotations

import json
import sqlite3
import statistics
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "results" / "tracking.db"
OUT = ROOT / "results" / "phase7_seeds.json"
H1_SEEDS = ROOT / "data" / "processed" / "h1_seeds"

# Step 7.2's own threshold is about the census, not in it.
SELF = "min_seeds_on_headline"

# metric -> the `phase7_repro.py` target whose identical re-run demonstrates that the
# metric has no stochastic input. Nothing is exempted on the strength of an argument.
DETERMINISTIC = {
    "firewall_tests_passing": "firewall",
    "nonadditive_variance_fraction": "epistasis",
}


def verified_deterministic() -> set[str]:
    f = ROOT / "results" / "phase7_repro.json"
    if not f.exists():
        return set()
    rec = json.loads(f.read_text())
    ok = {t["target"] for t in rec["targets"]
          if str(t.get("outcome", "")).startswith(("identical", "reproduced"))}
    return {m for m, target in DETERMINISTIC.items() if target in ok}


def thresholds() -> list[dict]:
    plan = yaml.safe_load((ROOT / "plan.yaml").read_text())
    out = []
    for ph in plan["phases"]:
        for s in ph.get("steps", []):
            for t in s.get("thresholds", []):
                if t["metric"] == SELF:
                    continue
                out.append({"step": s["id"], "name": s["name"], **t})
    return out


def seeds_behind(cur, step: str, metric: str) -> dict:
    rows = cur.execute(
        "select r.id, r.seed, m.value from runs r join metrics m on m.run_id = r.id "
        "where r.step_id=? and m.name=? and r.status='completed'",
        (step, metric),
    ).fetchall()
    if not rows:
        return {"n_seeds": None, "source": "not measured", "n_runs": 0, "values": []}

    declared = []
    for rid, _, _ in rows:
        v = cur.execute(
            "select value from metrics where run_id=? and name='n_seeds'", (rid,)
        ).fetchone()
        if v is not None:
            declared.append(int(v[0]))
            continue
        var = cur.execute("select variant from runs where id=?", (rid,)).fetchone()
        d = json.loads(var[0]) if var and var[0] else {}
        for key in ("n_seeds", "seeds"):
            if isinstance(d.get(key), int):
                declared.append(int(d[key]))
                break
    values = [float(v) for _, _, v in rows]
    if declared:
        # the weakest run is what the threshold rests on, not the strongest
        return {"n_seeds": min(declared), "source": "n_seeds recorded on the run",
                "n_runs": len(rows), "values": values}
    distinct = {s for _, s, _ in rows if s is not None}
    return {"n_seeds": len(distinct) if distinct else 0,
            "source": "distinct seed values across runs" if distinct
                      else "runs carry no seed",
            "n_runs": len(rows), "values": values}


def h1_split_seeds() -> dict | None:
    """The H1 headline re-run across split seeds, if the sweep has been done.

    H1's registered split seed is 0 and stays the headline; these are additional seeds
    run for variance only, which is what Step 7.2 asks for and is recorded as such.
    """
    if not H1_SEEDS.exists():
        return None
    # `spearman_mean_gp` and `gp_margin_over_ridge` are metrics plan.yaml registers at
    # Step 2.4; the structure kernel is the extension beyond the published configuration
    # and is reported beside them rather than in their place.
    want = {"spearman_mean_gp": "spearman_mean_gp",
            "gp_margin_over_ridge": "gp_margin_over_ridge",
            "gp_structure_kernel": "gp_structure_kernel/mean"}
    got: dict[str, dict[int, float]] = {k: {} for k in want}
    for f in sorted(H1_SEEDS.glob("seed*.json")):
        d = json.loads(f.read_text())
        m = d.get("metrics", {})
        for label, key in want.items():
            if key in m:
                got[label][int(d["seed"])] = float(m[key])
    # the zero-shot feature margin lives in its own sweep, under the same protocol
    zs_dir = ROOT / "data" / "processed" / "zs_seeds"
    if zs_dir.exists():
        per = {}
        for f in sorted(zs_dir.glob("seed*.json")):
            doc = json.loads(f.read_text())
            v = _find(doc, "zeroshot_feature_margin")
            if v is not None:
                per[int(doc["seed"])] = float(v)
        if per:
            got["zeroshot_feature_margin"] = per

    # the registered bar for each, so the report can say how many seeds clear it
    BARS = {"spearman_mean_gp": (0.55, ">="), "gp_margin_over_ridge": (0.05, ">"),
            "zeroshot_feature_margin": (0.05, ">")}
    out = {}
    for label, per in got.items():
        if len(per) < 2:
            continue
        vals = [per[k] for k in sorted(per)]
        rec = {"per_seed": per, "mean": statistics.fmean(vals),
               "sd": statistics.stdev(vals), "n_seeds": len(vals),
               "registered_headline_seed": 0, "headline_value": per.get(0)}
        if label in BARS:
            thr, op = BARS[label]
            rec["threshold"], rec["op"] = thr, op
            rec["n_seeds_clearing"] = sum(
                1 for v in vals if (v > thr if op == ">" else v >= thr))
            rec["passes_on_mean"] = (rec["mean"] > thr if op == ">"
                                     else rec["mean"] >= thr)
        out[label] = rec
    return out or None


def _find(node, key):
    if isinstance(node, dict):
        if key in node:
            return node[key]
        for v in node.values():
            if (r := _find(v, key)) is not None:
                return r
    return None


def main() -> int:
    con = sqlite3.connect(DB)
    cur = con.cursor()
    exempt = verified_deterministic()
    rows, measured = [], []
    for t in thresholds():
        info = seeds_behind(cur, t["step"], t["metric"])
        agg = f" [{t['aggregate']}]" if t.get("aggregate") else ""
        det = t["metric"] in exempt
        if det:
            info["source"] = ("deterministic: re-run identical in "
                              "results/phase7_repro.json")
        rows.append({"step": t["step"], "metric": t["metric"],
                     "condition": f"{t['metric']} {t['op']} {t['value']}{agg}",
                     "hypothesis": t.get("hypothesis", ""),
                     "deterministic": det, **info})
        if info["n_seeds"] is not None and not det:
            measured.append((info["n_seeds"], t["step"], t["metric"]))

    measured.sort()
    worst = measured[0] if measured else None
    out = {
        "definition": "a headline number is a metric with a threshold in plan.yaml",
        "n_headline_numbers": len(rows),
        "n_counted": len(measured),
        "n_deterministic": sum(1 for r in rows if r["deterministic"]),
        "n_not_measured": sum(1 for r in rows if r["n_seeds"] is None),
        "min_seeds_on_headline": worst[0] if worst else None,
        "weakest": {"step": worst[1], "metric": worst[2]} if worst else None,
        "h1_split_seed_sweep": h1_split_seeds(),
        "census": rows,
    }

    print(f"{'step':5} {'seeds':>6}  {'condition':<52} source")
    for r in sorted(rows, key=lambda r: (r["n_seeds"] is not None,
                                         r["n_seeds"] if r["n_seeds"] is not None else -1,
                                         r["step"])):
        n = "det" if r["deterministic"] else (
            "--" if r["n_seeds"] is None else str(r["n_seeds"]))
        print(f"{r['step']:5} {n:>6}  {r['condition']:<52} {r['source']}")

    sweep = out["h1_split_seed_sweep"]
    if sweep:
        for label, rec in sweep.items():
            per = ", ".join(f"{k}:{v:+.4f}" for k, v in sorted(rec["per_seed"].items()))
            print(f"\nH1 {label} across split seeds: {per}")
            print(f"  mean {rec['mean']:+.4f}  sd {rec['sd']:.4f}  "
                  f"(registered headline is seed 0 = {rec['headline_value']:+.4f})")

    print(f"\nmin_seeds_on_headline = {out['min_seeds_on_headline']} "
          f"(weakest: {out['weakest']})")
    print(f"{out['n_not_measured']} registered threshold(s) have no measurement at all; "
          f"{out['n_deterministic']} are deterministic and verified; both are excluded "
          "from the minimum")
    OUT.write_text(json.dumps(out, indent=1))
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
