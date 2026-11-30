"""results/ablations.md -- Step 7.1, from the committed JSON.

Two kinds of entry, kept visibly apart. Six ablations were measured by the phase whose
subject they were and are HARVESTED here with a pointer to the run that measured them.
Four had never been run and were run for this step, at three seeds.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INV = ROOT / "results" / "phase7_inventory.json"
ABL = ROOT / "results" / "phase7_ablations.json"
OUT = ROOT / "results" / "ablations.md"


def main() -> int:
    inv = json.loads(INV.read_text())
    abl = json.loads(ABL.read_text()) if ABL.exists() else None
    L: list[str] = []
    add = L.append

    add("# Step 7.1 — the ten required ablations\n")
    add("**Generated from `results/phase7_inventory.json` and "
        "`results/phase7_ablations.json`. Do not edit by hand.**\n")
    add("> *\"An unablated decision is an assertion.\"* -- the step's own premise.\n")

    add("## Summary\n")
    add("| ablation | question | status | metric |")
    add("|---|---|---|---|")
    for a in inv["ablations"]:
        tag = ("harvested" if a["status"] == "MEASURED" else "**run for this step**")
        add(f"| `{a['id']}` | {a['question']} | {tag} | {a['metric']} |")
    add("")
    add(f"{inv['summary']['n_measured']} of {inv['summary']['n_registered']} were already "
        "measured by the phase whose subject they were: the three dynamics arms **are** "
        "Phase 4, the eta sweep **is** Step 6.2, the trust region **is** Step 6.1. "
        "Re-running them would produce a second, differently-seeded copy of a published "
        "number rather than new evidence, so they are harvested with a pointer to the "
        "run that measured them. `scripts/phase7_inventory.py` fails if a harvested "
        "claim loses its evidence.\n")

    add("## Harvested\n")
    for a in inv["ablations"]:
        if a["status"] != "MEASURED":
            continue
        add(f"### `{a['id']}` — {a['question']}\n")
        add(f"Metric: {a['metric']}\n")
        add("| arm | value | source |")
        add("|---|---:|---|")
        vals = []
        for name, v in a["arms"].items():
            val = "n/a" if v["value"] is None else f"{v['value']:+.4g}"
            if v["value"] is not None:
                vals.append(v["value"])
            add(f"| {name} | {val} | `{v['source']}` |")
        add("")
        for name, v in a.get("also", {}).items():
            val = "n/a" if v["value"] is None else f"{v['value']:+.4g}"
            add(f"- *also* {name}: {val} — `{v['source']}`")
        if a.get("also"):
            add("")
        if a.get("note"):
            add(f"{a['note']}\n")

    add("## Run for this step\n")
    missing = [a for a in inv["ablations"] if a["status"] == "MISSING"]
    for a in missing:
        add(f"- **`{a['id']}`** — {a['why_missing']}")
    add("")

    if abl is None:
        add("*The runs have not been collected yet; `scripts/phase7_pod.sh` produces "
            "them and `scripts/phase7_ablations.py` collects them.*\n")
    else:
        for assay in abl["assays"]:
            add(f"### {assay}\n")
            arms = {k: v for k, v in abl["arms"].items() if v["assay"] == assay}
            add("| arm | seeds | `rank_preserved_vs_input` | `one_step_vs_identity` | "
                "inverse pos@1 | what it changes |")
            add("|---|---:|---|---|---:|---|")
            for key, v in arms.items():
                m = v["metrics"]

                def fmt(name):
                    d = m.get(name, {})
                    return ("--" if not d.get("n")
                            else f"{d['mean']:.4f} ± {d['sd']:.4f}")

                ip = m.get("inverse_position_top1", {})
                ip_s = f"{ip['mean']:.3f}" if ip.get("n") else "--"
                add(f"| `{v['arm']}` | {v['n_seeds']} | "
                    f"{fmt('rank_preserved_vs_input')} | "
                    f"{fmt('one_step_vs_identity')} | {ip_s} | {v['what']} |")
            add("")
            comps = [c for c in abl["comparisons"] if c["assay"] == assay]
            if comps:
                add("| ablation | arm | against | Δ rank_preserved | Δ / seed sd |")
                add("|---|---|---|---:|---:|")
                for c in comps:
                    d = c["deltas"].get("rank_preserved_vs_input")
                    if not d:
                        continue
                    scale = ("n/a" if d.get("delta_over_seed_sd") is None
                             else f"{d['delta_over_seed_sd']:+.1f}")
                    add(f"| `{c['ablation']}` | {c['arm']} | {c['against']} | "
                        f"{d['delta']:+.4f} | {scale} |")
                add("")
        add("## What the four say\n")
        add("A difference counts as real only if it exceeds **2 x the pooled seed sd**, "
            "which is the project's registered standard for seed noise "
            "(`PREREGISTRATION.md`). Applied here:\n")
        add("| ablation | arm | Δ | Δ / seed sd | real? |")
        add("|---|---|---:|---:|---|")
        for c in abl["comparisons"]:
            d = c["deltas"].get("rank_preserved_vs_input")
            if not d or d.get("delta_over_seed_sd") is None:
                continue
            z = d["delta_over_seed_sd"]
            verdict = "**yes**" if abs(z) >= 2 else "no -- inside seed noise"
            add(f"| `{c['ablation']}` | {c['arm']} | {d['delta']:+.4f} | {z:+.1f} | "
                f"{verdict} |")
        add("")
        add("Three readings follow, and one of them is a correction.\n")
        add("**SIGReg does nothing measurable.** Step 3.1 calls it \"the anti-collapse "
            "mechanism, and with no EMA it is the ONLY one\". Removing it moves rank "
            "preservation by +0.0068, which is +0.2 seed sd. The registered arm's own "
            "spread is +/- 0.0249 on a mean of 0.0523 -- 48% relative -- so a "
            "single-seed reading of this ablation can land anywhere; the first seed run "
            "here suggested SIGReg OFF nearly doubled rank preservation, and three "
            "seeds show that was noise. This is the Phase 3 instability "
            "(\"one baseline run blew up, a second with identical settings did not\") "
            "with a number attached.\n")
        add("**The inverse-dynamics head is what holds the latent down, and the rank "
            "metric alone cannot see it.** Removing the head sends "
            "`rank_preserved_vs_input` to 1.447 -- the latent carries MORE effective "
            "rank than its input, and more than twice Step 3.2's 0.70 threshold -- "
            "while the inverse head recovers the action at 0.044 and the one-step error "
            "rises to 0.474 of the identity baseline. With nothing pulling the latent "
            "towards action-relevant structure, SIGReg is free to inflate it into "
            "isotropic noise, which is exactly what maximises the gate's own metric. "
            "Step 3.2's one-step clauses, added on 2026-11-29, are the only reason this "
            "configuration does not pass the gate, and this is the first direct "
            "measurement that they were needed.\n")
        add("**The EMA target is the one registered rung that works, and it works on "
            "variance more than on the mean.** +0.0893 (+3.3 seed sd) on rank "
            "preservation, consistent with Phase 3's single-seed +0.015, but the larger "
            "effect is stability: seed sd +/- 0.0110 against the registered arm's "
            "+/- 0.0249. Phase 3 reported that EMA made the dynamics loss monotone and "
            "could not say whether that was the seed; three seeds say it is not.\n")
        add("And the fourth, where the obvious reading is **wrong**:\n")
        add("**`abl_pooling`'s +0.4317 was read twice on this one assay and got two "
            "wrong answers.** `rank_preserved_vs_input` is a ratio, and mean-pooling "
            "destroys rank before the world model is given the input: on PHOT the pooled "
            "input's effective rank is **7.5** against the per-residue input's **90.4**, "
            "so the pooled arm preserves a larger fraction of a far smaller quantity. "
            "On PHOT in absolute terms:\n")
        add("| state | input eff. rank | latent eff. rank | `rank_preserved` |")
        add("|---|---:|---:|---:|")
        add("| pooled | 7.5 | **5.0** | 0.6671 |")
        add("| per-residue (registered) | 90.4 | **21.3** | 0.2354 |")
        add("")
        add("*This corrects two claims made earlier in this phase, mine both times.* On "
            "the strength of the ratio alone I first wrote that the per-residue state "
            "was \"the single biggest cause of Step 3.2's failure\" and the largest "
            "effect in Phase 7. I then corrected that to a pure denominator artifact and "
            "concluded from the table above that the registered state was the stronger "
            "representation. **Both readings were this one assay, and the second was the "
            "first error in the other direction.**\n")
        add("The paired six-assay reading settles it. Over six planning assays at three "
            "seeds each, the numerator favours pooling **1.63x** (latent eff. rank 7.82 "
            "against 4.80) and the denominator favours it **2.97x** (input eff. rank "
            "21.64 against 64.31). **On absolute latent rank pooling wins 5 of 6 "
            "assays** -- PHOT, the assay this table is drawn from, is the sole "
            "exception. So the effect is real, the metric overstates it about "
            "threefold, and the registered state is not the stronger representation "
            "outside PHOT. What survives from the correction is the confound, not the "
            "conclusion. Full decomposition: `results/pooled_vs_residue_gate.md`.\n")
        add("Phase 3 warned that this metric confounds starvation with collapse "
            "(\"starvation and collapse look alike in this metric\"); it confounds a "
            "low-rank input too, and the warning should have been carried forward "
            "before the number was generalised -- in either direction.\n")
        add("Two further confounds in the same metric, both measured here rather than "
            "argued: it grows with the amount of data a run sees -- the same assay in "
            "the same state gives 0.667 at 20,000 transitions and 1.213 at 60,000 -- and "
            "the six planning assays differ threefold in transition count, so Step 3.2's "
            "mean-across-assays clause measures data volume alongside architecture. "
            "`results/pooled_vs_residue_gate.md` reads the gate on both states at the "
            "same six assays and three seeds.\n")
        add("`one_step_vs_identity` is reported but never used to rank an arm. A "
            "collapsed latent is trivially easy to step forward, so a low value can mean "
            "the model is good or that there is nothing left to predict -- Phase 3 "
            "measured exactly that on four assays, where the registered baseline won the "
            "one-step metric with a reward head that had gone constant.\n")

    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(L)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
