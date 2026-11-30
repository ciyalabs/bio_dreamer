"""Step 7.1 -- what each registered ablation is already measured by, and what is not.

Phase 7's premise is that "an unablated decision is an assertion". Six of the ten
registered ablations were run as part of an earlier phase, because the decision they
test was the thing that phase was about: the three dynamics arms ARE Phase 4, the eta
sweep IS Step 6.2, the trust region IS Step 6.1. Re-running them here would produce a
second, differently-seeded copy of a published number rather than new evidence.

So this script resolves the evidence that exists, from the ledger and the committed
result JSONs rather than from prose, and names the ones that have none. It decides
nothing: `status` is MEASURED when a source resolves and MISSING when it does not, and
the missing set is what `phase7_ablations.py` then runs.

Three things it deliberately does NOT do:

  * collapse an ablation to a single number. An arm is (name, metric, value) and the
    metric differs between ablations, because the decisions are not comparable: the
    pooling choice is measured on rank preservation and the eta choice on realised
    fitness gain.
  * count a confounded comparison as measured. Step 3.2's pooled and per-residue runs
    differ in assay set AND epoch count as well as in state, so `abl_pooling` is
    recorded MISSING with the confounded pair attached as context.
  * read a number out of a markdown table. Where the only record is prose -- the Step
    3.2 remedy ladder -- the document is cited and the arm is marked `prose_only`, which
    is why the EMA and action-contrastive arms are re-run under the ledger.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "results" / "tracking.db"
OUT = ROOT / "results" / "phase7_inventory.json"


# ---------------------------------------------------------------- sources

def ledger(step: str, experiment: str, metric: str, where: dict | None = None,
           status: str = "completed") -> dict:
    """a metric from one ledger run, selected by step/experiment and config fields.

    `status` is normally 'completed'. The flow arm is recorded as FAILED on purpose --
    it diverged on 3 of 3 seeds -- and that record is the evidence for its ablation, so
    it is read explicitly rather than by relaxing the filter for everything.
    """
    return {"kind": "ledger", "step": step, "experiment": experiment,
            "metric": metric, "where": where or {}, "status": status}


def jsonpath(file: str, path: list) -> dict:
    """a value at a key path inside a committed results JSON."""
    return {"kind": "json", "file": file, "path": path}


def prose(document: str, section: str, value: float | str | None = None) -> dict:
    """a number whose only record is a committed markdown table."""
    return {"kind": "prose", "document": document, "section": section, "value": value}


def _resolve_ledger(cur, src: dict) -> tuple[float | None, str]:
    rows = cur.execute(
        "select id, variant, config from runs where step_id=? and experiment_id=? "
        "and status=? and (seed is null or seed = 0) order by started_at",
        (src["step"], src["experiment"], src.get("status", "completed")),
    ).fetchall()
    hits = []
    for rid, var, cfg in rows:
        # the field that distinguishes two arms sits in `variant` for some steps and in
        # `config` for others, so both are searched. A key present in neither does not
        # match, which is what makes a stale filter fail loudly instead of silently
        # selecting the first run.
        d = {**(json.loads(var) if var else {}), **(json.loads(cfg) if cfg else {})}
        if all(d.get(k) == v for k, v in src["where"].items()):
            v = cur.execute(
                "select value from metrics where run_id=? and name=?", (rid, src["metric"])
            ).fetchone()
            if v is not None:
                hits.append((rid, float(v[0])))
    if not hits:
        return None, "no ledger run matches"
    # Seed 0 only, and then the latest. Step 7.2 re-runs several of these at other split
    # seeds for its variance census, and without the seed filter a harvested ablation
    # would quietly start reporting whichever seed ran last -- a different number from
    # the published one, under the published one's name.
    rid, val = hits[-1]
    return val, f"{src['step']}/{src['experiment']}@{rid[:8]}"


def _resolve_json(src: dict) -> tuple[float | None, str]:
    f = ROOT / src["file"]
    if not f.exists():
        return None, f"{src['file']} missing"
    node = json.load(open(f))
    for key in src["path"]:
        if isinstance(node, list):
            node = node[key]
        elif key in node:
            node = node[key]
        else:
            return None, f"{src['file']}:{'/'.join(map(str, src['path']))} missing"
    return (float(node) if isinstance(node, (int, float)) else None,
            f"{src['file']}:{'/'.join(map(str, src['path']))}")


def resolve(cur, src: dict) -> tuple[float | None, str]:
    if src["kind"] == "ledger":
        return _resolve_ledger(cur, src)
    if src["kind"] == "json":
        return _resolve_json(src)
    return (src["value"] if isinstance(src["value"], (int, float)) else None,
            f"{src['document']} -- {src['section']} (prose only)")


# ---------------------------------------------------------------- the ten ablations
#
# Each entry names the decision, the metric the decision is judged on, and one source
# per arm. `status` is asserted here and CHECKED below against whether the sources
# resolve, so a MEASURED entry whose evidence has gone missing fails the script rather
# than printing a stale claim.

ABLATIONS = [
    {
        "id": "abl_pooling",
        "question": "Per-residue versus pooled latent",
        "status": "MISSING",
        "metric": "rank_preserved_vs_input (Step 3.2's gate metric)",
        "arms": {},
        # the confounded pair is context, not a comparison: `arms` is reserved for arms
        # that differ in the one decision named, which is what makes a MEASURED status
        # mean something.
        "also": {
            "pooled, planning assays, 20 epochs (CONFOUNDED)":
                ledger("3.2", "latent_rank", "rank_preserved_vs_input", {"state": None}),
            "per-residue, GCN4, 3 epochs (CONFOUNDED)":
                ledger("3.2", "latent_rank", "rank_preserved_vs_input",
                       {"state": "residue", "epochs": 3, "arch": "b"}),
            "pooling penalty on inverse-dynamics recovery (Step 1.4)":
                ledger("1.4", "recovery_pooled_vs_residue", "pooled_penalty_top1"),
        },
        "why_missing":
            "the two arms differ in assay set (every planning assay against GCN4 alone) "
            "and in epoch count (20 against 3) as well as in state, so the 0.553/0.146 "
            "gap cannot be attributed to pooling. The pooled arm also reaches that score "
            "on a cache that admits 55 of D7PM05's 20,513 transitions, so it is scored on "
            "a different and much easier transition set. A paired run is needed.",
    },
    {
        "id": "abl_inverse_head",
        "question": "With / without inverse-dynamics head",
        "status": "MISSING",
        "metric": "rank_preserved_vs_input, one_step_vs_identity",
        "arms": {},
        "also": {
            "the anchor task is already free in the frozen encoder (Step 1.4)":
                ledger("1.4", "mutation_recovery", "aa_top1_per_residue"),
        },
        "why_missing":
            "never run. Step 3.1's docstring predicts the head contributes almost no "
            "gradient because Step 1.4 recovers position and residue at 0.999 from the "
            "frozen rows, and `world_model_B.md` measures inverse position top-1 at 1.000 "
            "from epoch 1 -- but predicting that a term does nothing is not the same as "
            "removing it and measuring that nothing changes.",
    },
    {
        "id": "abl_sigreg",
        "question": "With / without SIGReg, and the action-contrastive alternative",
        "status": "MISSING",
        "metric": "rank_preserved_vs_input, one_step_vs_identity",
        "arms": {},
        "also": {
            "action-contrastive alone, D7PM05, 20 epochs, seed 0":
                prose("results/world_model_B.md", "The remedy ladder, run in its "
                      "registered order", 0.022),
            "action-contrastive + latent LayerNorm":
                prose("results/world_model_B.md", "The remedy ladder, run in its "
                      "registered order", 0.250),
        },
        "why_missing":
            "SIGReg OFF was never run at all -- the registered ladder adds rungs and "
            "never removes the one term the architecture already has, and SIGReg is "
            "described in Step 3.1 as the ONLY anti-collapse mechanism. The "
            "action-contrastive alternative was run but only in prose, on one assay at "
            "one seed, and not under the ledger.",
    },
    {
        "id": "abl_dynamics",
        "question": "Flow matching vs DDPM vs deterministic",
        "status": "MEASURED",
        "metric": "error_growth_slope over a rollout; reward correlation at the end of it",
        "arms": {
            "deterministic (B), slope":
                ledger("4.2", "error_compounding_3arm", "error_growth_slope_b"),
            "DDPM, slope":
                ledger("4.2", "error_compounding_3arm", "error_growth_slope_ddpm"),
            "deterministic (B), reward corr":
                ledger("4.2", "error_compounding_3arm", "reward_corr_vs_measured_b"),
            "DDPM, reward corr":
                ledger("4.2", "error_compounding_3arm", "reward_corr_vs_measured_ddpm"),
            "flow matching, diverged seeds":
                ledger("4.1", "flow_training", "n_diverged_seeds", status="failed"),
        },
        "note":
            "this ablation IS Phase 4, at 3 seeds. The flow arm is recorded as NOT "
            "SUCCESSFULLY TRAINED rather than as a loss: it diverged on 3 of 3 seeds, and "
            "PREREGISTRATION.md forbids reading it as evidence about flow matching.",
    },
    {
        "id": "abl_sampling_steps",
        "question": "Few-step versus many-step sampling",
        "status": "MEASURED",
        "metric": "few_step_fidelity (K=4 against the many-step reference)",
        "arms": {
            "few-step fidelity, DDPM, fixed-DDIM":
                ledger("4.1", "few_step_equivalence", "few_step_fidelity"),
            "cost ratio, DDPM over deterministic":
                ledger("4.2", "sampling_cost", "cost_ratio"),
            "accuracy bought per unit cost":
                ledger("4.2", "sampling_cost", "accuracy_gain_pct"),
        },
        "note":
            "Step 4.1's gate asks for >= 0.95 and the measurement is 0.039, so few-step "
            "sampling is not equivalent to many-step here. The cost arm says the many-step "
            "alternative costs 51x and buys negative accuracy, so neither side of the "
            "ablation supports the generative head.",
    },
    {
        "id": "abl_eta",
        "question": "Eta in the expected free energy, including 0",
        "status": "MEASURED",
        "metric": "epistemic_advantage_over_eta0 (best eta minus eta=0, fixed eta=1)",
        "arms": {
            "GB1, sd x1":
                ledger("6.2", "active_inference", "epistemic_advantage_over_eta0",
                       {"landscape": "GB1", "sd_scale": 1.0}),
            "TEV, sd x1":
                ledger("6.2", "active_inference", "epistemic_advantage_over_eta0",
                       {"landscape": "TEV", "sd_scale": 1.0}),
            "TrpB4, sd x1":
                ledger("6.2", "active_inference", "epistemic_advantage_over_eta0",
                       {"landscape": "TrpB4", "sd_scale": 1.0}),
            "eta = 0 reported (registered as mandatory)":
                ledger("6.2", "active_inference", "eta_zero_reported",
                       {"landscape": "GB1", "sd_scale": 1.0}),
        },
        "note":
            "this ablation IS Step 6.2, at 10 seeds and across a five-level "
            "miscalibration sweep. eta=0 is exactly greedy, and the epistemic term buys "
            "0.0000 on two of three landscapes.",
    },
    {
        "id": "abl_static_context",
        "question": "Static structural context present versus absent",
        "status": "MEASURED",
        "metric": "spearman_mean over H1's 11 assays",
        "arms": {
            "structure kernel present (pi*k_struct + (1-pi)*k_seq)":
                ledger("2.4", "gp_composite_kernel", "gp_structure_kernel/mean",
                       {"zeroshot_backbone": "msa-transformer"}),
            "structure kernel absent (sequence kernel only)":
                ledger("2.4", "gp_composite_kernel", "gp_composite_kernel/mean",
                       {"zeroshot_backbone": "msa-transformer"}),
        },
        "note":
            "both arms come from the SAME ledger run, so they share the split, the "
            "assays and the mean function and differ only in the kernel. Step 2.5 "
            "registers `structure_kernel_margin > 0.05` for this comparison and the "
            "measured margin is **+0.0155**, so the structure kernel does not clear the "
            "bar registered for it. Kermut's own ablation ranks this component first, "
            "which is why it was worth testing and why the small margin is worth "
            "reporting rather than folding into a total.",
    },
    {
        "id": "abl_backbone",
        "question": "Encoder backbone swap",
        "status": "MEASURED",
        "metric": "spearman_mean over H1's 11 assays; positional rank in Step 1.3",
        "arms": {
            "embeddings from SaProt, prior from ESM-2":
                ledger("2.4", "gp_composite_kernel", "gp_zeroshot_mean/mean",
                       {"embedding_backbone": None, "zeroshot_backbone": "esm2"}),
            "embeddings from ESM-2, prior from ESM-2":
                ledger("2.4", "gp_composite_kernel", "gp_zeroshot_mean/mean",
                       {"embedding_backbone": "esm2", "zeroshot_backbone": "esm2"}),
            "prior from SaProt":
                ledger("2.4", "gp_composite_kernel", "gp_zeroshot_mean/mean",
                       {"embedding_backbone": None, "zeroshot_backbone": "saprot"}),
            "prior from MSA Transformer":
                ledger("2.4", "gp_composite_kernel", "gp_zeroshot_mean/mean",
                       {"embedding_backbone": "saprot",
                        "zeroshot_backbone": "msa-transformer"}),
            "latent rank at the mutated position, SaProt (Step 1.3)":
                ledger("1.3", "backbone_sweep", "rho_at_pos_saprot"),
            "latent rank at the mutated position, ESM-2 (Step 1.3)":
                ledger("1.3", "backbone_sweep", "rho_at_pos_esm2"),
        },
        "note":
            "two backbone axes exist and they move the headline by different amounts: "
            "swapping the EMBEDDING backbone is worth +0.0242 (SaProt 0.4437 against "
            "ESM-2 0.4195, prior held at ESM-2), while swapping the ZERO-SHOT PRIOR is "
            "worth +0.0918 (MSA Transformer 0.5247 against SaProt 0.4329, embeddings "
            "held at SaProt) -- nearly four times as much. The prior, not the encoder, "
            "is what carries H1. Step 1.3 also measured the backbones the other way "
            "round: ESM-2's latent ranks the mutated position better than SaProt's "
            "(0.2651 against 0.1969), so the encoder this project chose is not the "
            "stronger one on that axis either.",
    },
    {
        "id": "abl_ema",
        "question": "EMA target reinstated (does it help after all?)",
        "status": "MISSING",
        "metric": "rank_preserved_vs_input, final dynamics loss",
        "arms": {},
        "also": {
            "EMA decay 0.996, D7PM05, 20 epochs, seed 0 (remedy 2)":
                prose("results/world_model_B.md", "The remedy ladder, run in its "
                      "registered order", 0.132),
            "registered baseline, same run":
                prose("results/world_model_B.md", "The remedy ladder, run in its "
                      "registered order", 0.117),
        },
        "why_missing":
            "run once, at one seed, on one assay, and recorded in prose rather than in "
            "the ledger. It is also the rung with the most interesting reported effect -- "
            "it barely moves rank but makes the dynamics loss monotone, 521 -> 0.42 "
            "against a baseline that wandered to 197 in one run and not in another. A "
            "claim about stability from a single seed is exactly what Step 7.2 forbids.",
    },
    {
        "id": "abl_trust_region",
        "question": "Trust region on / off (from Step 6.1)",
        "status": "MEASURED",
        "metric": "realised gain fraction, and predicted-fitness inflation",
        "arms": {
            "TEV, B=100, off":
                ledger("6.1", "trust_region_ablation", "gain_trust_region_off",
                       {"landscape": "TEV", "budget": 100}),
            "TEV, B=100, on":
                ledger("6.1", "trust_region_ablation", "gain_trust_region_on",
                       {"landscape": "TEV", "budget": 100}),
            "TrpB4, B=300, off":
                ledger("6.1", "trust_region_ablation", "gain_trust_region_off",
                       {"landscape": "TrpB4", "budget": 300}),
            "TrpB4, B=300, on":
                ledger("6.1", "trust_region_ablation", "gain_trust_region_on",
                       {"landscape": "TrpB4", "budget": 300}),
            "GB1, B=100, inflation off":
                ledger("6.1", "trust_region_ablation", "predicted_fitness_inflation_off",
                       {"landscape": "GB1", "budget": 100}),
            "GB1, B=100, inflation on":
                ledger("6.1", "trust_region_ablation", "predicted_fitness_inflation_on",
                       {"landscape": "GB1", "budget": 100}),
        },
        "note":
            "this ablation IS Step 6.1, over 4 landscapes x 3 budgets. The trust region "
            "removes predicted-fitness inflation almost exactly (to 1e-9) and costs "
            "realised gain on TrpB4 while buying it on TEV -- it is a safeguard, not an "
            "improvement, and it is reported as one.",
    },
]


def main() -> int:
    plan_ids = _registered_ids()
    got = [a["id"] for a in ABLATIONS]
    if sorted(plan_ids) != sorted(got):
        raise SystemExit(
            "the inventory does not cover plan.yaml's Step 7.1 experiments.\n"
            f"  in the plan but not here: {sorted(set(plan_ids) - set(got))}\n"
            f"  here but not in the plan: {sorted(set(got) - set(plan_ids))}"
        )

    con = sqlite3.connect(DB)
    cur = con.cursor()
    out = {"ablations": [], "summary": {}}

    for a in ABLATIONS:
        rec = {k: v for k, v in a.items() if k not in ("arms", "also")}
        rec["arms"] = {}
        rec["also"] = {}
        for bucket, key in (("arms", "arms"), ("also", "also")):
            for name, src in a.get(key, {}).items():
                val, origin = resolve(cur, src)
                rec[bucket][name] = {"value": val, "source": origin,
                                     "kind": src["kind"]}
        # a MEASURED ablation must have at least two arms that both resolve from a
        # recorded run. Prose is context, never evidence of a measurement.
        hard = [v for v in rec["arms"].values()
                if v["value"] is not None and v["kind"] != "prose"]
        if a["status"] == "MEASURED" and len(hard) < 2:
            raise SystemExit(
                f"{a['id']} is marked MEASURED but only {len(hard)} arm(s) resolve "
                f"from a recorded run: {json.dumps(rec['arms'], indent=2)}"
            )
        if a["status"] == "MISSING" and len(hard) >= 2:
            raise SystemExit(
                f"{a['id']} is marked MISSING but {len(hard)} arms resolve -- if the "
                "comparison is now clean, change the status and say why"
            )
        out["ablations"].append(rec)

    measured = [a["id"] for a in out["ablations"] if a["status"] == "MEASURED"]
    missing = [a["id"] for a in out["ablations"] if a["status"] == "MISSING"]
    out["summary"] = {"n_registered": len(ABLATIONS), "n_measured": len(measured),
                      "n_missing": len(missing), "measured": measured,
                      "missing": missing}

    for a in out["ablations"]:
        print(f"\n[{a['status']:8}] {a['id']:20} {a['question']}")
        print(f"            metric: {a['metric']}")
        for name, v in list(a["arms"].items()) + list(a["also"].items()):
            shown = "n/a" if v["value"] is None else f"{v['value']:+.4g}"
            print(f"              {shown:>10}  {name}")
            print(f"                          <- {v['source']}")
    print(f"\n{len(measured)} of {len(ABLATIONS)} measured by an earlier phase; "
          f"{len(missing)} to run: {', '.join(missing)}")

    OUT.write_text(json.dumps(out, indent=1))
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


def _registered_ids() -> list[str]:
    """Step 7.1's experiment ids, read from plan.yaml rather than copied."""
    import yaml

    plan = yaml.safe_load(open(ROOT / "plan.yaml"))
    for phase in plan["phases"]:
        for step in phase.get("steps", []):
            if step["id"] == "7.1":
                return [e["id"] for e in step["experiments"]]
    raise SystemExit("plan.yaml has no Step 7.1")


if __name__ == "__main__":
    raise SystemExit(main())
