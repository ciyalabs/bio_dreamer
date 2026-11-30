"""Step 7.1's four unmeasured ablations, collected from the per-run JSONs.

`scripts/phase7_pod.sh` writes one file per (assay, arm, seed). This turns that into the
table the step owes: per arm, the mean and standard deviation over seeds of Step 3.2's
gate metrics, and the signed difference from the registered architecture.

Two rules it follows, both of them learned earlier in this project:

  * every arm is reported with its seed spread, not a mean alone. Phase 4 found an arm
    whose 19.6% seed noise made a 10% threshold unreadable, and Phase 3's own baseline
    blew up on one run and not on an identical one.
  * the difference is reported against the REGISTERED arm only. Comparing the best
    non-registered arm against the second best would be picking a winner after the fact;
    the question each ablation asks is what removing one registered decision does.

`one_step_vs_identity` is reported but never used to rank: a collapsed latent is trivial
to predict, so a low value can mean the model is good or that there is nothing left to
predict. Phase 3 measured exactly that on four assays.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POD = ROOT / "results" / "pod_phase7"
OUT = ROOT / "results" / "phase7_ablations.json"

# `rank_preserved_vs_input` is a RATIO and must never be read without its denominator.
# Mean-pooling destroys rank before the world model sees the input: measured on PHOT,
# the pooled input's effective rank is 7.6 against the per-residue input's 90.1, so the
# pooled arm preserves a larger fraction of a far smaller quantity. In absolute terms
# the per-residue latent carries 24.5 effective dimensions and the pooled one 5.0.
# `input_effective_rank` and `latent_effective_rank` are therefore collected alongside
# it and printed in the same table.
METRICS = ["rank_preserved_vs_input", "input_effective_rank",
           "latent_effective_rank", "latent_effective_rank_ratio",
           "one_step_vs_identity", "inverse_position_top1", "inverse_aa_top1",
           "sigreg_stat"]

# arm -> (the ablation it belongs to, what it removes or adds)
ARMS = {
    "registered":         (None, "the registered architecture: SIGReg on, inverse head "
                                 "on, no EMA, per-residue state"),
    "sigreg_off":         ("abl_sigreg", "--sigreg 0: removes the only anti-collapse term"),
    "contrastive":        ("abl_sigreg", "--sigreg 0 --contrastive 1.0: the "
                                         "action-contrastive alternative in SIGReg's place"),
    "inverse_off":        ("abl_inverse_head", "--inverse-weight 0: removes the "
                                               "inverse-dynamics head's gradient"),
    "ema":                ("abl_ema", "--ema-decay 0.996: takes the dynamics target "
                                      "from a trailing copy instead of a stop-gradient"),
    "registered_residue": (None, "the registered per-residue state"),
    "registered_pooled":  ("abl_pooling", "--state pooled: the mean-pooled 1280-d state "
                                          "the reward head uses"),
}
BASELINE_OF = {"registered_pooled": "registered_residue"}


def load() -> dict[tuple[str, str], dict[int, dict]]:
    out: dict[tuple[str, str], dict[int, dict]] = {}
    for f in sorted(POD.glob("*__*__seed*.json")):
        assay, arm, seedpart = f.stem.split("__")
        doc = json.loads(f.read_text())
        summary = dict(doc.get("summary") or {})
        if not summary:
            print(f"  {f.name}: no summary (every assay skipped?), ignored")
            continue
        # the absolute latent rank lives in the per-assay block, not the summary
        for rec in (doc.get("per_assay") or {}).values():
            fin = rec.get("final") or {}
            if "latent_effective_rank" in fin:
                summary.setdefault("latent_effective_rank",
                                   fin["latent_effective_rank"])
        out.setdefault((assay, arm), {})[int(seedpart.removeprefix("seed"))] = summary
    return out


def stats(per_seed: dict[int, dict], metric: str) -> dict:
    vals = [s[metric] for s in per_seed.values() if metric in s]
    if not vals:
        return {"n": 0}
    return {"n": len(vals), "mean": statistics.fmean(vals),
            "sd": statistics.stdev(vals) if len(vals) > 1 else 0.0,
            "per_seed": {k: per_seed[k][metric] for k in sorted(per_seed)
                         if metric in per_seed[k]}}


def main() -> int:
    runs = load()
    if not runs:
        raise SystemExit(f"no runs under {POD} -- has scripts/phase7_pod.sh finished?")

    assays = sorted({a for a, _ in runs})
    out = {"assays": assays, "arms": {}, "comparisons": []}

    for (assay, arm), per_seed in sorted(runs.items()):
        out["arms"][f"{assay}/{arm}"] = {
            "assay": assay, "arm": arm,
            "ablation": ARMS.get(arm, (None, ""))[0],
            "what": ARMS.get(arm, (None, "unknown arm"))[1],
            "n_seeds": len(per_seed),
            "metrics": {m: stats(per_seed, m) for m in METRICS},
        }

    for (assay, arm), per_seed in sorted(runs.items()):
        base_arm = BASELINE_OF.get(arm, "registered")
        if arm == base_arm or (assay, base_arm) not in runs:
            continue
        base = runs[(assay, base_arm)]
        rec = {"assay": assay, "arm": arm, "against": base_arm,
               "ablation": ARMS.get(arm, (None, ""))[0], "deltas": {}}
        for m in METRICS:
            a, b = stats(per_seed, m), stats(base, m)
            if not a.get("n") or not b.get("n"):
                continue
            # The pooled seed sd of the two arms is the scale a difference is read
            # against -- but only when both arms HAVE a spread. With one seed each the
            # denominator is zero and the ratio is meaningless, so it is reported as
            # null rather than as the 1e10 a clamped divisor would produce.
            both_seeded = a["n"] > 1 and b["n"] > 1
            pooled_sd = (a["sd"] ** 2 + b["sd"] ** 2) ** 0.5
            rec["deltas"][m] = {
                "arm_mean": a["mean"], "arm_sd": a["sd"], "arm_n": a["n"],
                "baseline_mean": b["mean"], "baseline_sd": b["sd"],
                "baseline_n": b["n"],
                "delta": a["mean"] - b["mean"],
                "delta_over_seed_sd": ((a["mean"] - b["mean"]) / pooled_sd
                                       if both_seeded and pooled_sd > 0 else None),
            }
        out["comparisons"].append(rec)

    for assay in assays:
        print(f"\n=== {assay} ===")
        print(f"{'arm':<20} {'n':>2} {'rank_preserved':>22} {'one_step/identity':>20} "
              f"{'inv pos@1':>10}")
        for key, a in out["arms"].items():
            if a["assay"] != assay:
                continue
            def spread(d):
                return "--" if not d.get("n") else f"{d['mean']:.4f} +/- {d['sd']:.4f}"

            m = a["metrics"]
            inv = m["inverse_position_top1"]
            inv_s = f"{inv['mean']:.3f}" if inv.get("n") else "--"
            ir = m.get("input_effective_rank", {})
            lr = m.get("latent_effective_rank", {})
            ranks = (f"{lr['mean']:.1f}/{ir['mean']:.1f}"
                     if ir.get("n") and lr.get("n") else "--")
            print(f"{a['arm']:<20} {a['n_seeds']:>2} "
                  f"{spread(m['rank_preserved_vs_input']):>22} {ranks:>12} "
                  f"{spread(m['one_step_vs_identity']):>20} {inv_s:>8}")
        for c in out["comparisons"]:
            if c["assay"] != assay or "rank_preserved_vs_input" not in c["deltas"]:
                continue
            d = c["deltas"]["rank_preserved_vs_input"]
            scale = ("n/a" if d["delta_over_seed_sd"] is None
                     else f"{d['delta_over_seed_sd']:+.1f} seed sd")
            print(f"  {c['arm']:<18} vs {c['against']:<18} "
                  f"rank_preserved {d['delta']:+.4f}  ({scale})   [{c['ablation']}]")

    OUT.write_text(json.dumps(out, indent=1))
    print(f"\nwrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
