"""Step 2.5's three registered thresholds, computed from the Step 7.2 split-seed sweeps.

Step 2.5 has sat at 0/4 with all three of its conditions reading "observed --" since it
was registered. Two of them need no new compute at all: `structure_kernel_margin` and
`spearman_mean_gp_complete` are both already inside every run `scripts/gp_reward.py`
writes, and Step 7.2 produced five split seeds of them. The third,
`msa_prior_margin_over_esm2`, needs the ESM-2 prior at the same five seeds, which
`scripts/phase7_h1_seeds.sh`'s sibling sweep supplies.

All three are reported with their seed spread rather than from seed 0 alone, because the
lesson of Step 7.2 is that one of H1's margins is the same size as its own seed noise.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MSA = ROOT / "data" / "processed" / "h1_seeds"          # --zs-backbone msa-transformer
ESM2 = Path("/tmp") / "esm2"                             # overridden by --esm2-dir
OUT = ROOT / "results" / "phase7_step25.json"

# metric -> (threshold, op) exactly as plan.yaml registers them
REGISTERED = {
    "msa_prior_margin_over_esm2": (0.05, ">"),
    "structure_kernel_margin": (0.05, ">"),
    "spearman_mean_gp_complete": (0.55, ">="),
}


def _per_seed(d: Path, key: str) -> dict[int, float]:
    out = {}
    for f in sorted(d.glob("seed*.json")):
        doc = json.loads(f.read_text())
        m = doc.get("metrics", {})
        if key in m:
            out[int(doc["seed"])] = float(m[key])
    return out


def _spread(vals: dict[int, float]) -> dict:
    v = [vals[k] for k in sorted(vals)]
    return {"per_seed": vals, "mean": statistics.fmean(v),
            "sd": statistics.stdev(v) if len(v) > 1 else 0.0, "n_seeds": len(v)}


def main(esm2_dir: Path) -> int:
    # the complete model: MSA-Transformer prior AND the structure kernel
    complete = _per_seed(MSA, "gp_structure_kernel/mean")
    # the same run without the structure kernel, so the pair differs only in the kernel
    seq_only = _per_seed(MSA, "gp_composite_kernel/mean")
    # the published Kermut-sequence primary under each prior
    msa_primary = _per_seed(MSA, "gp_zeroshot_mean/mean")
    esm2_primary = _per_seed(esm2_dir, "gp_zeroshot_mean/mean")

    if not complete:
        raise SystemExit(f"no sweep under {MSA}; run scripts/phase7_h1_seeds.sh first")

    res: dict[str, dict] = {}

    shared = sorted(set(complete) & set(seq_only))
    res["structure_kernel_margin"] = _spread(
        {s: complete[s] - seq_only[s] for s in shared})
    res["structure_kernel_margin"]["note"] = (
        "both arms come from the SAME run, so they share the split, the assays and the "
        "mean function and differ only in the kernel")

    res["spearman_mean_gp_complete"] = _spread(complete)
    res["spearman_mean_gp_complete"]["note"] = (
        "the complete model: MSA-Transformer prior mean AND Kermut's structure kernel")

    if esm2_primary:
        shared2 = sorted(set(msa_primary) & set(esm2_primary))
        res["msa_prior_margin_over_esm2"] = _spread(
            {s: msa_primary[s] - esm2_primary[s] for s in shared2})
        res["msa_prior_margin_over_esm2"]["note"] = (
            "gp_zeroshot_mean -- the published Kermut-sequence configuration -- under "
            "each prior, embeddings held at SaProt, same splits")
    else:
        print(f"  no ESM-2 sweep under {esm2_dir}; msa_prior_margin_over_esm2 skipped")

    out = {"registered": {k: {"value": v[0], "op": v[1]}
                          for k, v in REGISTERED.items()}, "measured": res}
    for name, (thr, op) in REGISTERED.items():
        r = res.get(name)
        if r is None:
            print(f"{name:34} NOT MEASURED")
            continue
        passes = r["mean"] > thr if op == ">" else r["mean"] >= thr
        per = ", ".join(f"{k}:{v:+.4f}" for k, v in sorted(r["per_seed"].items()))
        n_pass = sum(1 for v in r["per_seed"].values()
                     if (v > thr if op == ">" else v >= thr))
        print(f"{name:34} {r['mean']:+.4f} +/- {r['sd']:.4f}  (n={r['n_seeds']})  "
              f"{op} {thr} -> {'PASS' if passes else 'FAIL'} on the mean; "
              f"{n_pass}/{r['n_seeds']} seeds clear it")
        print(f"{'':34} per seed {per}")
        r["threshold"], r["op"] = thr, op
        r["passes_on_mean"] = bool(passes)
        r["n_seeds_clearing"] = n_pass

    OUT.write_text(json.dumps(out, indent=1))
    print(f"\nwrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--esm2-dir", default=str(ESM2))
    a = ap.parse_args()
    raise SystemExit(main(Path(a.esm2_dir)))
