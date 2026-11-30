"""Step 3.2's gate, read across assays and seeds, for either state.

The gate is `rank_preserved_vs_input` **mean >= 0.70 and min >= 0.50** across assays,
plus `one_step_vs_identity` **mean <= 0.25 and max <= 0.50**, all registered in
plan.yaml. Phase 3 read it once over six assays at one seed and FAILED, on both the
registered per-residue baseline (0.077 mean / 0.015 min / 0.219 one-step) and the
`--latent-norm` deviation (0.354 / 0.279 / 0.089). The registered baseline is the row
this script's `residue` arm replicates; an earlier version of this docstring quoted the
deviation's 0.354 as if it were the registered number.

This reads the same four clauses from per-assay JSONs, once per seed, so the gate gets a
spread rather than a point -- and reads it the same way for both states so the pooling
ablation is a paired comparison at gate scale rather than on one assay.

Thresholds come from plan.yaml, never from here.
"""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "phase7_gate.json"


def registered() -> dict:
    plan = yaml.safe_load((ROOT / "plan.yaml").read_text())
    for ph in plan["phases"]:
        for s in ph.get("steps", []):
            if s["id"] == "3.2":
                out = {}
                for t in s["thresholds"]:
                    if t.get("superseded"):
                        continue
                    out[(t["metric"], t.get("aggregate", "latest"))] = (t["value"],
                                                                        t["op"])
                return out
    raise SystemExit("plan.yaml has no Step 3.2")


def per_seed(d: Path) -> dict[int, dict[str, float]]:
    """{seed: {assay: {metric: value}}} from either layout this project writes."""
    out: dict[int, dict[str, dict]] = {}
    for f in sorted(d.glob("*.json")):
        doc = json.loads(f.read_text())
        cfg = doc.get("config", {}) or {}
        seed = int(cfg.get("seed", 0))
        for assay, rec in (doc.get("per_assay") or {}).items():
            fin = rec.get("final") or {}
            if fin:
                out.setdefault(seed, {})[assay] = fin
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pooled", default="results/pooled_gate")
    ap.add_argument("--residue", default="results/residue_gate")
    args = ap.parse_args()

    bars = registered()
    report: dict[str, dict] = {}
    for label, d in (("pooled", Path(args.pooled)), ("residue", Path(args.residue))):
        if not d.exists():
            print(f"  {d} missing, skipping {label}")
            continue
        seeds = per_seed(d)
        if not seeds:
            print(f"  {d} has no per-assay results yet, skipping {label}")
            continue
        rows = {}
        for seed, assays in sorted(seeds.items()):
            rp = [v["rank_preserved_vs_input"] for v in assays.values()
                  if "rank_preserved_vs_input" in v]
            os_ = [v["one_step_vs_identity"] for v in assays.values()
                   if "one_step_vs_identity" in v]
            if not rp:
                continue
            rows[seed] = {
                "n_assays": len(rp),
                "assays": sorted(assays),
                "rank_preserved_mean": statistics.fmean(rp),
                "rank_preserved_min": min(rp),
                "one_step_mean": statistics.fmean(os_) if os_ else None,
                "one_step_max": max(os_) if os_ else None,
            }
        if not rows:
            continue
        agg = {}
        for key in ("rank_preserved_mean", "rank_preserved_min",
                    "one_step_mean", "one_step_max"):
            v = [r[key] for r in rows.values() if r[key] is not None]
            if v:
                agg[key] = {"mean": statistics.fmean(v),
                            "sd": statistics.stdev(v) if len(v) > 1 else 0.0,
                            "n_seeds": len(v), "per_seed": {s: rows[s][key]
                                                            for s in rows}}
        report[label] = {"per_seed": rows, "across_seeds": agg}

        print(f"\n=== {label} state ===")
        print(f"{'seed':>4} {'assays':>7} {'rank mean':>11} {'rank min':>10} "
              f"{'1step mean':>11} {'1step max':>10}")
        for s, r in sorted(rows.items()):
            om = "--" if r["one_step_mean"] is None else f"{r['one_step_mean']:.4f}"
            ox = "--" if r["one_step_max"] is None else f"{r['one_step_max']:.4f}"
            print(f"{s:>4} {r['n_assays']:>7} {r['rank_preserved_mean']:>11.4f} "
                  f"{r['rank_preserved_min']:>10.4f} {om:>11} {ox:>10}")
        for key, (thr, op) in (
            ("rank_preserved_mean", bars[("rank_preserved_vs_input", "mean")]),
            ("rank_preserved_min", bars[("rank_preserved_vs_input", "min")]),
            ("one_step_mean", bars[("one_step_vs_identity", "mean")]),
            ("one_step_max", bars[("one_step_vs_identity", "max")]),
        ):
            a = agg.get(key)
            if not a:
                continue
            ok = a["mean"] >= thr if op == ">=" else a["mean"] <= thr
            n_ok = sum(1 for v in a["per_seed"].values()
                       if (v >= thr if op == ">=" else v <= thr))
            print(f"  {key:<22} {a['mean']:+.4f} +/- {a['sd']:.4f}  {op} {thr}  "
                  f"-> {'PASS' if ok else 'FAIL'}; {n_ok}/{a['n_seeds']} seeds clear")

    if "pooled" in report and "residue" in report:
        p = report["pooled"]["across_seeds"]["rank_preserved_mean"]
        r = report["residue"]["across_seeds"]["rank_preserved_mean"]
        sd = (p["sd"] ** 2 + r["sd"] ** 2) ** 0.5
        d = p["mean"] - r["mean"]
        report["pooling_margin_at_gate_scale"] = {
            "delta": d, "pooled": p["mean"], "residue": r["mean"],
            "pooled_sd": p["sd"], "residue_sd": r["sd"],
            "delta_over_seed_sd": d / sd if sd > 0 else None}
        print(f"\npooling at gate scale: {d:+.4f} "
              f"({d / sd:+.1f} seed sd)" if sd > 0 else f"\npooling: {d:+.4f}")

    OUT.write_text(json.dumps(report, indent=1))
    print(f"\nwrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
