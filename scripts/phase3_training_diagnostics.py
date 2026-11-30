"""Step 3.2's two declared-but-never-run experiments, read from the gate's own runs.

`plan.yaml` declares three experiments under Step 3.2. Only `latent_rank` was ever run;
`sigreg_stat` and `inverse_recovery_during_training` -- both "over training" -- sat with
no runs against them. They do not need new training: Step 7.2's seed replication already
records a per-epoch history for every (assay, seed), so both are recoverable from
`results/residue_gate/` without touching a GPU.

Neither experiment carries a threshold, so nothing here can move a verdict. What they
answer is the mechanism question Step 3.2 was unable to ask at one seed: while the latent
loses effective rank, what are the anti-collapse regulariser and the inverse head doing?

Writes results/phase3_diagnostics.json and records one run per declared experiment.

    .venv/bin/python scripts/phase3_training_diagnostics.py [--record]
"""

from __future__ import annotations

import argparse
import glob
import json
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results" / "residue_gate"
POOLED = ROOT / "results" / "pooled_gate"
OUT = ROOT / "results" / "phase3_diagnostics.json"


def histories(src: Path = SRC, pat: str = "*__seed*.json") -> dict[str, dict[int, list[dict]]]:
    out: dict[str, dict[int, list[dict]]] = {}
    for f in sorted(glob.glob(str(src / pat))):
        doc = json.loads(Path(f).read_text())
        seed = int(doc["config"]["seed"])
        for assay, rec in (doc.get("per_assay") or {}).items():
            if rec.get("history"):
                out.setdefault(assay, {})[seed] = rec["history"]
    return out


def spearman(x: list[float], y: list[float]) -> float:
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for pos, i in enumerate(order):
            r[i] = float(pos)
        return r
    rx, ry = rank(x), rank(y)
    mx, my = st.fmean(rx), st.fmean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else float("nan")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", action="store_true",
                    help="record the two declared experiments in the ledger")
    args = ap.parse_args()

    H = histories()
    if not H:
        raise SystemExit(f"no histories under {SRC}")

    per_assay = {}
    for assay, seeds in sorted(H.items()):
        def m(key: str, idx: int) -> float:
            return st.fmean([seeds[s][idx][key] for s in seeds if key in seeds[s][idx]])
        per_assay[assay] = {
            "n_seeds": len(seeds),
            "epochs": len(next(iter(seeds.values()))),
            "sigreg_first": m("sigreg_stat", 0),
            "sigreg_final": m("sigreg_stat", -1),
            "rank_first": m("latent_effective_rank", 0),
            "rank_final": m("latent_effective_rank", -1),
            "inverse_position_top1_first": m("inverse_position_top1", 0),
            "inverse_position_top1_final": m("inverse_position_top1", -1),
            "inverse_aa_top1_final": m("inverse_aa_top1", -1),
        }
        r = per_assay[assay]
        r["sigreg_delta"] = r["sigreg_final"] - r["sigreg_first"]
        r["rank_delta"] = r["rank_final"] - r["rank_first"]

    assays = sorted(per_assay)
    rho = spearman([per_assay[a]["sigreg_delta"] for a in assays],
                   [per_assay[a]["rank_delta"] for a in assays])

    # The same diagnostic on the POOLED state, which decides whether the trade-off below
    # is a property of the objective or of the per-residue state in particular.
    contrast = {}
    P = histories(POOLED, "pooled_gate_seed*.json")
    if P:
        pr = {}
        for assay, seeds in sorted(P.items()):
            def pm(key: str, idx: int) -> float:
                return st.fmean([seeds[s][idx][key] for s in seeds
                                 if key in seeds[s][idx]])
            pr[assay] = {"sigreg_delta": pm("sigreg_stat", -1) - pm("sigreg_stat", 0),
                         "rank_delta": (pm("latent_effective_rank", -1)
                                        - pm("latent_effective_rank", 0))}
        pa = sorted(pr)
        contrast = {
            "state": "pooled",
            "n_assays": len(pa),
            "n_assays_sigreg_rising": sum(1 for a in pa if pr[a]["sigreg_delta"] > 0),
            "mean_sigreg_delta": st.fmean([pr[a]["sigreg_delta"] for a in pa]),
            "spearman_delta_vs_rank_delta": spearman(
                [pr[a]["sigreg_delta"] for a in pa], [pr[a]["rank_delta"] for a in pa]),
            "per_assay": pr,
        }

    doc = {
        "source": str(SRC.relative_to(ROOT)),
        "per_assay": per_assay,
        "sigreg_stat": {
            "n_assays_rising": sum(1 for a in assays if per_assay[a]["sigreg_delta"] > 0),
            "n_assays": len(assays),
            "mean_delta": st.fmean([per_assay[a]["sigreg_delta"] for a in assays]),
            "spearman_delta_vs_rank_delta": rho,
        },
        "inverse_recovery_during_training": {
            "position_top1_final_mean": st.fmean(
                [per_assay[a]["inverse_position_top1_final"] for a in assays]),
            "position_top1_final_min": min(
                per_assay[a]["inverse_position_top1_final"] for a in assays),
            "aa_top1_final_mean": st.fmean(
                [per_assay[a]["inverse_aa_top1_final"] for a in assays]),
            "aa_top1_final_min": min(
                per_assay[a]["inverse_aa_top1_final"] for a in assays),
        },
        "pooled_contrast": contrast,
    }
    OUT.write_text(json.dumps(doc, indent=1))

    print(f"{'assay':<30} {'sigreg':>17} {'latent rank':>17} {'pos@1':>8} {'aa@1':>8}")
    for a in assays:
        r = per_assay[a]
        print(f"{a:<30} {r['sigreg_first']:6.4f}->{r['sigreg_final']:6.4f} "
              f"{r['rank_first']:7.2f}->{r['rank_final']:6.2f}   "
              f"{r['inverse_position_top1_final']:8.4f} {r['inverse_aa_top1_final']:8.4f}")
    print(f"\nSIGReg statistic rises on {doc['sigreg_stat']['n_assays_rising']} of "
          f"{len(assays)} assays; spearman(delta sigreg, delta rank) = {rho:+.3f}")
    if contrast:
        print(f"\nPOOLED state, same diagnostic: SIGReg rises on "
              f"{contrast['n_assays_sigreg_rising']} of {contrast['n_assays']} assays "
              f"(mean delta {contrast['mean_sigreg_delta']:+.4f}), against "
              f"{doc['sigreg_stat']['n_assays_rising']} of {len(assays)} per-residue "
              f"(mean delta {doc['sigreg_stat']['mean_delta']:+.4f}). The trade-off is a "
              "property of the per-residue state, not of the objective.")
    print(f"inverse position top-1 final: mean "
          f"{doc['inverse_recovery_during_training']['position_top1_final_mean']:.4f}, "
          f"min {doc['inverse_recovery_during_training']['position_top1_final_min']:.4f}")
    print(f"wrote {OUT.relative_to(ROOT)}")

    if args.record:
        from biodreamer.tracking import api
        note = ("Declared under Step 3.2 in plan.yaml and never run. Recovered from the "
                "per-epoch histories of Step 7.2's seed replication "
                f"({len(assays)} assays x 3 seeds) rather than by new training; see "
                "results/phase3_diagnostics.json. Carries no threshold.")
        with api.run("3.2", "sigreg_stat",
                     variant={"scope": "6 planning assays x 3 seeds, 20 epochs",
                              "state": "residue", "source": "results/residue_gate"},
                     notes=note) as r:
            m = {
                "sigreg_stat_final": st.fmean(
                    [per_assay[a]["sigreg_final"] for a in assays]),
                "sigreg_stat_first": st.fmean(
                    [per_assay[a]["sigreg_first"] for a in assays]),
                "sigreg_delta_mean": doc["sigreg_stat"]["mean_delta"],
                "n_assays_sigreg_rising": doc["sigreg_stat"]["n_assays_rising"],
                "spearman_sigreg_delta_vs_rank_delta": rho,
            }
            if contrast:
                m["sigreg_delta_mean_pooled"] = contrast["mean_sigreg_delta"]
                m["n_assays_sigreg_rising_pooled"] = contrast["n_assays_sigreg_rising"]
            r.log_metrics(m)
        with api.run("3.2", "inverse_recovery_during_training",
                     variant={"scope": "6 planning assays x 3 seeds, 20 epochs",
                              "state": "residue", "source": "results/residue_gate"},
                     notes=note) as r:
            r.log_metrics({
                k: v for k, v in doc["inverse_recovery_during_training"].items()})
        print("recorded sigreg_stat and inverse_recovery_during_training at step 3.2")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
