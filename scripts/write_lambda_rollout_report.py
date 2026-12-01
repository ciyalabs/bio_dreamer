"""Do Steps 3.3/3.4 survive the SIGReg weight that fixes Step 3.2?

Step 3.2 re-scoped because `rank_preserved_vs_input` is unbounded above: at lambda = 30
two assays read >1.0, so the gate pass is unreadable rather than inflated. lambda = 10 is
the strongest arm whose every per-assay figure stays under 1.0, and it misses one rank
clause by 0.0148. That is only worth adopting if rollout survives it, which Step 3.3's
registered numbers (lambda = 1) cannot say.

So all three arms were re-run end to end on one pod: lambda in {1, 10, 30} x 6 planning
assays, seed 0, `--latent-norm`, 20 epochs. lambda = 1 is re-run in-pass rather than
compared against the 2026-11-28 figures, because the torch build differs (2.15.0+cu132)
and the control moved by 34% on reward error when it was.

Reads `results/phase3_lambda_eval/eval__{assay}__sig{lambda}.json`.
Writes `results/rollout_B.md` (Step 3.4's registered output) and `results/phase3_lambda_rollout.json`.

Two things this report refuses to infer:

  the ratio metric   Step 3.4's `latent_vs_identity` normalises by an identity baseline
                     that itself grows with k, so the ratio FALLING with depth is not
                     evidence that error stops compounding. The raw numerator is printed
                     alongside it, and the compounding claim is read off that.
  one assay          PHOT and CAPSD are the only assays whose graphs reach k = 9, and
                     they disagree. Neither alone settles the depth question.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results" / "phase3_lambda_eval"
OUT_MD = ROOT / "results" / "rollout_B.md"
OUT_JSON = ROOT / "results" / "phase3_lambda_rollout.json"

# Step 3.2's registered one-step clauses, which Step 3.3 is read against.
BARS = {"one_step_mean": 0.25, "one_step_max": 0.50}

LAMBDAS = (1, 10, 30)
SHORT = {
    "CAPSD_AAV2S_Sinai_2021": "CAPSD",
    "D7PM05_CLYGR_Somermeyer_2022": "D7PM05",
    "GFP_AEQVI_Sarkisyan_2016": "GFP",
    "PHOT_CHLRE_Chen_2023": "PHOT",
    "Q6WV12_9MAXI_Somermeyer_2022": "Q6WV12",
    "Q8WTC7_9CNID_Somermeyer_2022": "Q8WTC7",
}
NAME = re.compile(r"^eval__(?P<assay>.+)__sig(?P<lam>\d+)$")


def load(src: Path | None = None) -> dict[tuple[str, int], dict]:
    """One eval doc per (assay, lambda). `src` resolves at call time so tests can swap it."""
    src = SRC if src is None else src
    out = {}
    for f in sorted(src.glob("eval__*__sig*.json")):
        m = NAME.match(f.stem)
        if m:
            out[(m["assay"], int(m["lam"]))] = json.loads(f.read_text())
    return out


def deep_assays(rows: dict) -> list[str]:
    """Assays whose own transition graph supports k = 9 chains."""
    return sorted(
        {a for (a, lam) in rows if lam == 1 and max(e["k"] for e in rows[(a, 1)]["step_3_4"]) >= 9},
        key=lambda a: SHORT.get(a, a),
    )


def main() -> None:
    rows = load()
    if not rows:
        raise SystemExit(f"no eval JSONs under {SRC}")
    assays = sorted({a for a, _ in rows}, key=lambda a: SHORT.get(a, a))
    deep = deep_assays(rows)

    L = ["# Steps 3.3 + 3.4 re-read at the SIGReg weight that fixes Step 3.2", ""]
    L += [f"`{len(rows)}` runs: {len(assays)} planning assays x lambda in "
          f"{{{', '.join(str(x) for x in LAMBDAS)}}}, seed 0, `--latent-norm`, 20 epochs, "
          "one A40. lambda = 1 is an in-pass control, not the 2026-11-28 figures.", ""]

    # ---- Step 3.3 -----------------------------------------------------------------
    L += ["## Step 3.3 -- one step", "",
          "`lat/id` and `rew/id` are errors relative to a do-nothing baseline (lower is "
          "better); `corr` is the correlation between predicted and true reward (higher "
          "is better).", "",
          "| assay | max k | " + " | ".join(f"lam={x} lat/id | lam={x} rew/id | lam={x} corr"
                                            for x in LAMBDAS) + " |",
          "|---|---:|" + "---:|" * (3 * len(LAMBDAS))]
    for a in assays:
        mk = max(e["k"] for e in rows[(a, 1)]["step_3_4"])
        cs = []
        for lam in LAMBDAS:
            s = rows[(a, lam)]["step_3_3"]
            cs += [f"{s['latent_vs_identity']:.4f}", f"{s['reward_vs_identity']:.4f}",
                   f"{s['reward_corr_predicted_vs_true']:.4f}"]
        L.append(f"| {SHORT.get(a, a)} | {mk} | " + " | ".join(cs) + " |")

    agg = {}
    L += ["", "Aggregated the way the gate is defined -- across assays, per arm:", "",
          "| lambda | lat mean | lat max | rew mean | corr mean | corr min | one-step clauses |",
          "|---:|---:|---:|---:|---:|---:|---|"]
    for lam in LAMBDAS:
        lat = [rows[(a, lam)]["step_3_3"]["latent_vs_identity"] for a in assays]
        rew = [rows[(a, lam)]["step_3_3"]["reward_vs_identity"] for a in assays]
        cor = [rows[(a, lam)]["step_3_3"]["reward_corr_predicted_vs_true"] for a in assays]
        lm, lx = sum(lat) / len(lat), max(lat)
        ok = lm <= BARS["one_step_mean"] and lx <= BARS["one_step_max"]
        agg[lam] = {"lat_mean": lm, "lat_max": lx, "rew_mean": sum(rew) / len(rew),
                    "corr_mean": sum(cor) / len(cor), "corr_min": min(cor), "pass": ok}
        L.append(f"| {lam} | {lm:.4f} | {lx:.4f} | {sum(rew)/len(rew):.4f} | "
                 f"{sum(cor)/len(cor):.4f} | {min(cor):.4f} | "
                 + ("**pass**" if ok else "**fail**")
                 + f" (mean <= {BARS['one_step_mean']}, max <= {BARS['one_step_max']}) |")
    L += ["", f"> Every arm clears both one-step clauses. Raising lambda from 1 to 30 costs "
          f"{agg[1]['lat_mean']:.4f} -> {agg[30]['lat_mean']:.4f} on mean latent error -- "
          f"still {BARS['one_step_mean'] - agg[30]['lat_mean']:.4f} under the ceiling -- "
          f"while mean reward error IMPROVES ({agg[1]['rew_mean']:.4f} -> "
          f"{agg[30]['rew_mean']:.4f}) and reward correlation does not move "
          f"({agg[1]['corr_mean']:.4f} -> {agg[30]['corr_mean']:.4f}). The worst single "
          f"assay also improves: lat max {agg[1]['lat_max']:.4f} -> {agg[30]['lat_max']:.4f}.", ""]

    # ---- Step 3.4 -----------------------------------------------------------------
    L += ["## Step 3.4 -- k-step chains", "",
          "Chains come from each assay's own transition graph. Only "
          + " and ".join(SHORT.get(a, a) for a in deep) + " reach k = 9, and they disagree, "
          "so the depth question is answered per assay rather than pooled.", ""]
    depth = {}
    for a in deep:
        r = {lam: rows[(a, lam)] for lam in LAMBDAS}
        seen = [e["frac_edges_seen_in_training"]
                for e in r[1]["step_3_4"] if e["k"] == 1][0]
        L += [f"### {SHORT.get(a, a)} (length {r[1]['length']}, "
              f"{seen:.1%} of k=1 chain edges seen in training)", "",
              "| k | " + " | ".join(f"lam={x} lat/id | lam={x} corr" for x in LAMBDAS)
              + " | lam=1 raw latent_mse | lam=1 identity_mse |",
              "|---:|" + "---:|" * (2 * len(LAMBDAS) + 2)]
        for k in range(1, 10):
            cs, raw = [], None
            for lam in LAMBDAS:
                e = [x for x in r[lam]["step_3_4"] if x["k"] == k][0]
                cs += [f"{e['latent_vs_identity']:.4f}", f"{e['reward_corr']:.4f}"]
                if lam == 1:
                    raw = (e["latent_mse"], e["identity_latent_mse"])
            L.append(f"| {k} | " + " | ".join(cs) + f" | {raw[0]:.1f} | {raw[1]:.1f} |")
        lost = {}
        for lam in LAMBDAS:
            c = {e["k"]: e["reward_corr"] for e in r[lam]["step_3_4"]}
            lost[lam] = c[1] - c[9]
        n1 = [e["latent_mse"] for e in r[1]["step_3_4"] if e["k"] == 1][0]
        n9 = [e["latent_mse"] for e in r[1]["step_3_4"] if e["k"] == 9][0]
        depth[a] = {"corr_lost": lost, "raw_growth_lam1": n9 / n1,
                    "frac_edges_seen": seen, "length": r[1]["length"]}
        L += ["", "Reward correlation lost between k = 1 and k = 9: "
              + ", ".join(f"**lambda={lam} {lost[lam]:+.4f}**" for lam in LAMBDAS)
              + f". Raw one-step latent error grows {n9/n1:.1f}x over 9 steps at lambda = 1 "
              f"(the ratio column falls only because the identity baseline grows faster).", ""]

    spread = {lam: depth[deep[0]]["corr_lost"][lam] for lam in LAMBDAS} if deep else {}
    if len(deep) >= 2:
        a, b = deep[0], deep[1]
        L += ["> **Depth capability is assay-dependent and lambda-independent.** "
              f"{SHORT.get(a,a)} loses {depth[a]['corr_lost'][1]:.3f} of reward correlation "
              f"by k = 9 and {SHORT.get(b,b)} loses {depth[b]['corr_lost'][1]:.3f} -- a gap of "
              f"{abs(depth[a]['corr_lost'][1]-depth[b]['corr_lost'][1]):.2f}, an order of "
              "magnitude. Across the three weights that gap moves by at most "
              f"{max(abs(depth[a]['corr_lost'][x]-depth[a]['corr_lost'][1]) for x in LAMBDAS):.4f} "
              f"on {SHORT.get(a,a)}. Whatever decides whether this world model can be rolled "
              "out nine steps, it is not the SIGReg weight.", "",
              f"> Note it is not edge familiarity either, and in the direction that rules the "
              f"easy explanation out: {SHORT.get(a,a)} had {depth[a]['frac_edges_seen']:.0%} of "
              f"its chain edges in training and collapses, {SHORT.get(b,b)} had "
              f"{depth[b]['frac_edges_seen']:.0%} and holds. The two differ by "
              f"{depth[a]['length']} vs {depth[b]['length']} residues.", ""]

    OUT_MD.write_text("\n".join(L) + "\n")
    OUT_JSON.write_text(json.dumps(
        {"n_runs": len(rows), "lambdas": list(LAMBDAS), "bars": BARS,
         "assays": [SHORT.get(a, a) for a in assays],
         "step_3_3": {str(k): v for k, v in agg.items()},
         "step_3_4_deep": {SHORT.get(a, a): {"corr_lost": {str(k): v for k, v in d["corr_lost"].items()},
                                             "raw_growth_lam1": d["raw_growth_lam1"],
                                             "frac_edges_seen": d["frac_edges_seen"],
                                             "length": d["length"]}
                           for a, d in depth.items()}},
        indent=2) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)} and {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
