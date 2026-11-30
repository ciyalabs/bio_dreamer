"""Record Phase 7 in the tracking ledger, from the committed result files.

Same discipline as Phase 6's recorder: the numbers come from the JSON each step wrote,
the source file is named in every note, and no verdict is written from here --
`bdtrack verdict` refuses a "go" that contradicts the recorded thresholds, and that
guard is worth more than the convenience.

One correction is also recorded, under Step 4.1 rather than Phase 7. Step 7.2's census
found `few_step_fidelity` registered as a headline with no seed count, which made Step
4.1's gate look like it was decided on a single run. It was not: `results/pod_ddpm_fixed/`
holds three seeds (0.0461 / 0.0450 / 0.0245, mean 0.0385 -- exactly the recorded value).
The ledger was wrong, not the experiment, and the fix is a new run carrying `n_seeds`
rather than an edit to the old one, so the history stays.

Run:  .venv/bin/python scripts/record_phase7_tracking.py
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

from biodreamer.tracking import api

INV = Path("results/phase7_inventory.json")
ABL = Path("results/phase7_ablations.json")
SEEDS = Path("results/phase7_seeds.json")
STEP25 = Path("results/phase7_step25.json")
RESIDUE_GATE = Path("results/residue_gate")
REPRO = Path("results/phase7_repro.json")
DDPM = Path("results/pod_ddpm_fixed")

NOTE = "Recorded from {src} after the run rather than from inside it."


def record_7_1_inventory() -> int:
    """One run per registered ablation. A harvested ablation is recorded as harvested."""
    if not INV.exists():
        print(f"  {INV} missing, skipping 7.1 inventory")
        return 0
    doc = json.loads(INV.read_text())
    n = 0
    for a in doc["ablations"]:
        if a["status"] != "MEASURED":
            continue
        metrics, labels = {}, []
        for i, (name, v) in enumerate(a["arms"].items()):
            if v["value"] is None:
                continue
            metrics[f"arm_{i}"] = v["value"]
            labels.append(f"arm_{i} = {name} ({v['source']})")
        if len(metrics) < 2:
            continue
        vals = list(metrics.values())
        metrics["arm_spread"] = max(vals) - min(vals)
        with api.run(
            "7.1", a["id"],
            variant={"status": "harvested", "metric": a["metric"]},
            notes=NOTE.format(src=INV)
            + f" {a['question']}. Measured by an earlier phase; this records WHERE, so "
              "the ablation is auditable rather than asserted. "
            + " | ".join(labels)
            + (f" || {a['note']}" if a.get("note") else ""),
        ) as r:
            r.log_metrics(metrics)
        n += 1
    return n


def record_7_1_ablations() -> int:
    """The four that had to be run, with their seed spread."""
    if not ABL.exists():
        print(f"  {ABL} missing, skipping the measured ablations")
        return 0
    doc = json.loads(ABL.read_text())
    n = 0
    for c in doc["comparisons"]:
        if not c.get("ablation") or "rank_preserved_vs_input" not in c["deltas"]:
            continue
        d = c["deltas"]
        with api.run(
            "7.1", c["ablation"],
            variant={"assay": c["assay"], "arm": c["arm"], "against": c["against"]},
            notes=NOTE.format(src=ABL)
            + f" {c['arm']} against {c['against']} on {c['assay']}, Step 3.2's gate "
              "metrics, mean over seeds with the pooled seed sd as the scale.",
        ) as r:
            rp = d["rank_preserved_vs_input"]
            m = {
                "rank_preserved_vs_input": rp["arm_mean"],
                "rank_preserved_sd": rp["arm_sd"],
                "rank_preserved_delta": rp["delta"],
                "delta_over_seed_sd": rp["delta_over_seed_sd"],
                "n_seeds": doc["arms"][f"{c['assay']}/{c['arm']}"]["n_seeds"],
            }
            if "one_step_vs_identity" in d:
                m["one_step_vs_identity"] = d["one_step_vs_identity"]["arm_mean"]
                m["one_step_delta"] = d["one_step_vs_identity"]["delta"]
            r.log_metrics(m)
        n += 1
    return n


def record_7_2() -> int:
    n = 0
    if SEEDS.exists():
        doc = json.loads(SEEDS.read_text())
        sweep = doc.get("h1_split_seed_sweep")
        with api.run(
            "7.2", "seed_replication",
            variant={"scope": "every metric with a threshold in plan.yaml"},
            notes=NOTE.format(src=SEEDS)
            + f" {doc['n_headline_numbers']} registered thresholds; "
              f"{doc['n_not_measured']} never measured and {doc['n_deterministic']} "
              "deterministic and verified, both excluded. Weakest: "
              f"{doc['weakest']['step']}/{doc['weakest']['metric']}.",
        ) as r:
            m = {"min_seeds_on_headline": doc["min_seeds_on_headline"],
                 "n_headline_numbers": doc["n_headline_numbers"],
                 "n_not_measured": doc["n_not_measured"],
                 "n_deterministic_verified": doc["n_deterministic"]}
            if sweep and "spearman_mean_gp" in sweep:
                rec = sweep["spearman_mean_gp"]
                m["h1_spearman_mean_over_seeds"] = rec["mean"]
                m["h1_spearman_sd_over_seeds"] = rec["sd"]
                m["h1_n_split_seeds"] = rec["n_seeds"]
            r.log_metrics(m)
        n += 1

    if REPRO.exists():
        doc = json.loads(REPRO.read_text())
        for t in doc["targets"]:
            with api.run(
                "7.2", "reproducibility_check",
                variant={"target": t["target"], "git_sha": doc["git_sha"][:8],
                         "tree_dirty": doc["tree_dirty"]},
                notes=NOTE.format(src=REPRO) + f" {t['what']}. Outcome: {t['outcome']}.",
            ) as r:
                m = {"reproduced": float(
                    str(t["outcome"]).startswith(("identical", "reproduced")))}
                if t.get("diff"):
                    m["max_abs_diff"] = t["diff"]["max_abs_diff"]
                    m["max_rel_diff"] = t["diff"]["max_rel_diff"]
                    m["n_values_compared"] = t["diff"]["n_values_compared"]
                r.log_metrics(m)
            n += 1
    return n


def record_2_5() -> int:
    """Step 2.5's three thresholds, which had never been measured at all.

    Two of them needed no new compute: both arms of `structure_kernel_margin` and the
    complete model's spearman are inside every `gp_reward.py` run, and Step 7.2's
    split-seed sweep produced five of them. The third needed the ESM-2 prior at the same
    five seeds. All three are recorded with their seed spread, because Step 7.2 found one
    H1 margin whose seed noise was the size of its own threshold distance.
    """
    if not STEP25.exists():
        print(f"  {STEP25} missing, skipping 2.5")
        return 0
    doc = json.loads(STEP25.read_text())
    n = 0
    for name, r in doc["measured"].items():
        if "threshold" not in r:
            continue
        with api.run(
            # experiment ids as plan.yaml registers them for Step 2.5
            "2.5", {"msa_prior_margin_over_esm2": "msa_zeroshot",
                    "structure_kernel_margin": "mpnn_structure_kernel",
                    "spearman_mean_gp_complete": "h1_verdict_rescored_2"}[name],
            variant={"instance": "benchmark", "n_split_seeds": r["n_seeds"]},
            notes=NOTE.format(src=STEP25)
            + f" {r['note']}. {r['n_seeds_clearing']} of {r['n_seeds']} split seeds "
              f"clear {r['op']} {r['threshold']}; the mean "
              f"{'does' if r['passes_on_mean'] else 'does NOT'} .",
        ) as run:
            run.log_metrics({name: r["mean"], f"{name}_sd": r["sd"],
                             "n_seeds": r["n_seeds"],
                             "n_seeds_clearing": r["n_seeds_clearing"]})
        n += 1
    return n


def record_step32_replication() -> int:
    """Step 3.2's gate re-read on the REGISTERED state at 3 seeds, per assay.

    Step 3.2 was read once. Its five threshold metrics were the last headline numbers in
    the project still resting on a single seed, and the only reason Step 7.2's
    `min_seeds_on_headline` sat at 1. This records the replication: the registered
    per-residue state, the same six planning assays, the same 20 epochs and 60,000 cap,
    at seeds 0/1/2.

    One run per (assay, seed), because the gate aggregates `rank_preserved_vs_input`
    mean/min ACROSS assays and the tracker's own `[mean]`/`[min]` rules then do that
    aggregation over these rows.

    **A caveat that belongs with the number, not after it.** Step 3.2 already held 13
    runs spanning several architectures and epoch counts -- b/flow/ddpm at 3, 6 and 14
    epochs -- so its ledger reading was already a mean over a heterogeneous set. These
    rows improve that pool without fixing it. The clean 3-seed reading, over the six
    assays and nothing else, is in `results/phase7_gate.json`.
    """
    if not RESIDUE_GATE.exists():
        print(f"  {RESIDUE_GATE} missing, skipping the Step 3.2 replication")
        return 0
    n = 0
    for f in sorted(RESIDUE_GATE.glob("*__seed*.json")):
        doc = json.loads(f.read_text())
        cfg = doc.get("config", {}) or {}
        for assay, rec in (doc.get("per_assay") or {}).items():
            fin = rec.get("final") or {}
            if not fin:
                continue
            with api.run(
                "3.2", "latent_rank",
                variant={"instance": "planning", "model": "world_model_B",
                         "state": "residue", "assay": assay,
                         "seed": int(cfg.get("seed", 0)),
                         "replication": "step_7.2"},
                config={k: v for k, v in cfg.items() if k != "out"},
                seed=int(cfg.get("seed", 0)),
                notes="Step 7.2's seed replication of Step 3.2's gate on the REGISTERED "
                      "per-residue state. Recorded from " + str(f) + ". The step's "
                      "pre-existing 13 runs span several architectures and epoch counts, "
                      "so the ledger's aggregate remains a mixture; the clean reading is "
                      "results/phase7_gate.json.",
            ) as run:
                run.log_metrics({k: v for k, v in fin.items()
                                 if isinstance(v, (int, float))})
            n += 1
    return n


def record_4_1_seed_correction() -> int:
    """Step 7.2's census found Step 4.1's gate recorded without its seed count."""
    files = sorted(DDPM.glob("h2_ddpm_s*.json"))
    if not files:
        print(f"  {DDPM} missing, skipping the 4.1 correction")
        return 0

    def find(o, k):
        if isinstance(o, dict):
            if k in o:
                return o[k]
            for v in o.values():
                if (r := find(v, k)) is not None:
                    return r
        elif isinstance(o, list):
            for v in o:
                if (r := find(v, k)) is not None:
                    return r
        return None

    vals = []
    for f in files:
        v = find(json.loads(f.read_text()), "few_step_fidelity")
        if v is not None:
            vals.append(float(v))
    if len(vals) < 2:
        return 0
    with api.run(
        "4.1", "few_step_equivalence",
        variant={"arch": "ddpm", "assay": "PHOT_CHLRE_Chen_2023",
                 "sampler": "fixed-ddim", "seeds": len(vals)},
        notes=f"Seed count corrected by Step 7.2's census, from {DDPM}/h2_ddpm_s*.json. "
              "The earlier run recorded the 3-seed MEAN with no seed count, which made "
              "the Step 4.1 gate read as a single-seed decision. The value is unchanged; "
              f"per seed it is {', '.join(f'{v:.4f}' for v in vals)}. The gate still "
              "FAILS -- 0.95 is required -- and now fails at three seeds.",
    ) as r:
        r.log_metrics({
            "few_step_fidelity": statistics.fmean(vals),
            "few_step_fidelity_sd": statistics.stdev(vals),
            "n_seeds": len(vals),
        })
    return 1


def main() -> int:
    n = 0
    print("7.1 — harvested ablations")
    n += record_7_1_inventory()
    print("7.1 — ablations run for this step")
    n += record_7_1_ablations()
    print("7.2 — seeds and reproducibility")
    n += record_7_2()
    print("2.5 — three thresholds that had never been measured")
    n += record_2_5()
    print("3.2 — the gate's seed replication, the last single-seed headline numbers")
    n += record_step32_replication()
    print("4.1 — seed-count correction found by 7.2's census")
    n += record_4_1_seed_correction()
    print(f"\nrecorded {n} run(s)")
    print("\nverdict is NOT written from here. When the deliverables are in, run:")
    print('  .venv/bin/python -m biodreamer.tracking.cli verdict 7.2 <go|no-go> "..."')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
