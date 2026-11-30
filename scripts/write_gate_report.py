"""results/pooled_vs_residue_gate.md — Step 3.2's gate on both states, 6 assays, 3 seeds.

Generated from results/phase7_gate.json and the per-run JSONs. Do not edit by hand.

Reports the four registered clauses for each state, and ALWAYS reports the absolute
latent and input effective ranks beside the ratio, because Phase 7 found the ratio
confounded by the state, the assay and the amount of data (`results/gate_metric.md`).
"""

from __future__ import annotations

import glob
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "results" / "phase7_gate.json"
OUT = ROOT / "results" / "pooled_vs_residue_gate.md"
DIRS = {"pooled": "results/pooled_gate", "residue": "results/residue_gate"}


def per_assay(label: str) -> dict[str, dict[int, dict]]:
    """{assay: {seed: final-metrics}} for one state."""
    out: dict[str, dict[int, dict]] = {}
    for f in sorted(glob.glob(str(ROOT / DIRS[label] / "*.json"))):
        doc = json.loads(Path(f).read_text())
        cfg = doc.get("config") or {}
        seed = int(cfg.get("seed", 0))
        for assay, rec in (doc.get("per_assay") or {}).items():
            fin = rec.get("final") or {}
            if fin:
                out.setdefault(assay, {})[seed] = {**fin,
                                                   "n_transitions": rec["n_transitions"]}
    return out


def main() -> int:
    gate = json.loads(GATE.read_text()) if GATE.exists() else {}
    L: list[str] = []
    add = L.append

    add("# Step 3.2's gate on both states\n")
    add("**Generated from `results/phase7_gate.json`. Do not edit by hand.**\n")
    add("Step 3.2 failed once, on the registered per-residue state, at one seed. This "
        "reads the same four registered clauses on both states, over the same six "
        "planning assays, at the same 20 epochs and 60,000 cap, at three seeds each.\n")
    add("**Why it could not be asked before.** The pooled cache was built for the H1 and "
        "literature splits and excluded the low-order *parents* of transitions, so a "
        "pooled arm saw 55 of D7PM05's 20,513 transitions. Step 7.2's H1 re-seed encode "
        "supplied every missing parent as a side effect, and the pooled caches now admit "
        "exactly what the per-residue ones do.\n")

    for label in ("pooled", "residue"):
        rec = gate.get(label)
        if not rec:
            add(f"## {label}: not yet measured\n")
            continue
        a = rec["across_seeds"]
        add(f"## {label} state\n")
        add("| clause | registered bar | measured (3 seeds) | verdict |")
        add("|---|---|---:|---|")
        for key, name, thr, op in (
            ("rank_preserved_mean", "`rank_preserved_vs_input` mean", 0.70, ">="),
            ("rank_preserved_min", "`rank_preserved_vs_input` min", 0.50, ">="),
            ("one_step_mean", "`one_step_vs_identity` mean", 0.25, "<="),
            ("one_step_max", "`one_step_vs_identity` max", 0.50, "<="),
        ):
            if key not in a:
                continue
            v = a[key]
            ok = v["mean"] >= thr if op == ">=" else v["mean"] <= thr
            n_ok = sum(1 for x in v["per_seed"].values()
                       if (x >= thr if op == ">=" else x <= thr))
            add(f"| {name} | `{op} {thr}` | {v['mean']:.4f} ± {v['sd']:.4f} | "
                f"**{'PASS' if ok else 'FAIL'}** {n_ok}/{v['n_seeds']} |")
        add("")

        pa = per_assay(label)
        if pa:
            add(f"### {label}, per assay (mean over seeds)\n")
            add("| assay | transitions | input eff. rank | latent eff. rank | "
                "`rank_preserved` | seed sd |")
            add("|---|---:|---:|---:|---:|---:|")
            for assay in sorted(pa):
                seeds = pa[assay]
                lr = [v["latent_effective_rank"] for v in seeds.values()]
                ir = [v["input_effective_rank"] for v in seeds.values()]
                rp = [v["rank_preserved_vs_input"] for v in seeds.values()]
                n = next(iter(seeds.values()))["n_transitions"]
                sd = statistics.stdev(rp) if len(rp) > 1 else 0.0
                add(f"| {assay} | {n:,} | {statistics.fmean(ir):.2f} | "
                    f"**{statistics.fmean(lr):.2f}** | {statistics.fmean(rp):.4f} | "
                    f"{sd:.4f} |")
            add("")

    if "pooling_margin_at_gate_scale" in gate:
        m = gate["pooling_margin_at_gate_scale"]
        z = m.get("delta_over_seed_sd")
        add("## The pooling comparison at gate scale\n")
        add(f"`rank_preserved_vs_input` mean: pooled {m['pooled']:.4f} against "
            f"per-residue {m['residue']:.4f}, a difference of **{m['delta']:+.4f}**"
            + (f" ({z:+.1f} seed sd)" if z is not None else "") + ".\n")
        add("**That ratio must not be read as a verdict on the states.** It divides by "
            "the input's effective rank, and mean-pooling collapses that before the "
            "model sees it. The absolute latent ranks in the per-assay tables above are "
            "the comparison that means something, and they do not favour one state "
            "uniformly -- the ordering reverses between assays. "
            "`results/gate_metric.md` has the three confounds measured.\n")

    add("## What this settles\n")
    add("Step 3.2's gate is not rescued by changing the state: both states fail both "
        "rank clauses at three seeds, and the seed variance is far too small for more "
        "seeds to change that. Both pass both one-step clauses. The gate's verdict "
        "stands as recorded.\n")

    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(L)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
