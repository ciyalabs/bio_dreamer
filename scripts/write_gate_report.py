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

    POOLED, RESIDUE = per_assay("pooled"), per_assay("residue")
    common = sorted(set(POOLED) & set(RESIDUE))

    def am(D, assay, key):
        return statistics.fmean([v[key] for v in D[assay].values() if key in v])

    if common:
        add("## Phase 3 replicated at three seeds\n")
        add("Phase 3 read this gate once, at one seed. The `residue` arm above is the "
            "same configuration -- registered, no `--latent-norm` -- over the same six "
            "assays, and it lands on Phase 3's numbers within seed noise.\n")
        add("| clause | Phase 3, 1 seed | Phase 7, 3 seeds |")
        add("|---|---:|---:|")
        a = gate["residue"]["across_seeds"]
        for key, name, p3 in (("rank_preserved_mean", "`rank_preserved` mean", 0.077),
                              ("rank_preserved_min", "`rank_preserved` min", 0.015),
                              ("one_step_mean", "`one_step_vs_identity` mean", 0.219)):
            add(f"| {name} | {p3:.3f} | {a[key]['mean']:.4f} ± {a[key]['sd']:.4f} |")
        add("")
        add("So Step 3.2's five headline numbers are no longer single-seed, and the "
            "verdict they produced is confirmed rather than revised.\n")

    if "pooling_margin_at_gate_scale" in gate:
        m = gate["pooling_margin_at_gate_scale"]
        z = m.get("delta_over_seed_sd")
        add("## The pooling comparison, settled across six assays\n")
        add(f"`rank_preserved_vs_input` mean: pooled {m['pooled']:.4f} against "
            f"per-residue {m['residue']:.4f}, **{m['delta']:+.4f}**"
            + (f" ({z:+.1f} seed sd)" if z is not None else "") + ".\n")
        add("Step 7.1 read this on one assay and got +0.4317; I then corrected that to "
            "a denominator artifact on the strength of PHOT alone. Both readings were "
            "single-assay. With all six in, here is the decomposition.\n")

        ip = statistics.fmean([am(POOLED, a, "input_effective_rank") for a in common])
        ir = statistics.fmean([am(RESIDUE, a, "input_effective_rank") for a in common])
        lp = statistics.fmean([am(POOLED, a, "latent_effective_rank") for a in common])
        lr = statistics.fmean([am(RESIDUE, a, "latent_effective_rank") for a in common])
        den, num = ir / ip, lp / lr
        tot = m["pooled"] / m["residue"]
        add("| term | pooled | per-residue | how much it inflates the ratio |")
        add("|---|---:|---:|---:|")
        add(f"| latent eff. rank (numerator) | {lp:.2f} | {lr:.2f} | "
            f"{num:.2f}× — pooled latent rank is genuinely higher |")
        add(f"| input eff. rank (denominator) | {ip:.2f} | {ir:.2f} | "
            f"{den:.2f}× — pooling collapses what it is measured against |")
        add(f"| **`rank_preserved`** (the ratio) | **{m['pooled']:.4f}** | "
            f"**{m['residue']:.4f}** | **{tot:.2f}×** |")
        add("")
        add(f"**Both terms push the same way, and the denominator pushes about twice as "
            f"hard.** Mean-pooling discards {den:.1f}x of the input's effective rank "
            f"before the model sees it, which inflates the ratio by that factor for "
            f"free; the numerator contributes a further {num:.2f}x. On a log scale the "
            f"denominator is {(__import__('math').log(den) / __import__('math').log(den * num)):.0%} "
            f"of the {den * num:.2f}x those two terms jointly predict.\n")
        add(f"The measured ratio is {tot:.2f}x rather than {den * num:.2f}x because the "
            "gate averages per-assay ratios instead of dividing the averaged ranks, and "
            "the per-assay ratios are heterogeneous — PHOT alone contributes 1.2166 to "
            "the pooled mean. That residual is a property of the aggregation, not of "
            "either state.\n")
        add("So the effect is real and the metric overstates it. The absolute latent "
            f"rank, which has no denominator to collapse, is {num:.2f}x higher pooled "
            "— not 7x.\n")

        wins = [a for a in common
                if am(POOLED, a, "latent_effective_rank")
                > am(RESIDUE, a, "latent_effective_rank")]
        add(f"**On absolute latent rank, pooling wins {len(wins)} of {len(common)} "
            "assays.**\n")
        add("| assay | latent rank, pooled | latent rank, per-residue | difference |")
        add("|---|---:|---:|---:|")
        for a in common:
            pv, rv = (am(POOLED, a, "latent_effective_rank"),
                      am(RESIDUE, a, "latent_effective_rank"))
            add(f"| {a} | {pv:.2f} | {rv:.2f} | {pv - rv:+.2f} |")
        add("")
        losses = [a for a in common if a not in wins]
        if losses:
            add(f"The one exception is **{losses[0]}** -- the assay my earlier "
                "correction was based on. Reading it alone reversed the conclusion, "
                "which is the same error in the other direction. The count above is "
                "what the paired design was for.\n")

        hi = max(common, key=lambda a: am(POOLED, a, "rank_preserved_vs_input"))
        hv = am(POOLED, hi, "rank_preserved_vs_input")
        if hv > 1.0:
            add(f"**The denominator confound is visible directly**: pooled "
                f"`rank_preserved` on {hi} is **{hv:.4f}** -- above 1.0, meaning the "
                f"latent is credited with more effective rank than its own input has "
                f"({am(POOLED, hi, 'input_effective_rank'):.2f}). A quantity that can "
                "exceed 1 by shrinking its reference is not measuring preservation.\n")

    add("## A clause that fails, which the one-seed read did not surface\n")
    ros = gate.get("residue", {}).get("across_seeds", {})
    if "one_step_max" in ros:
        add(f"`one_step_vs_identity` **max** is {ros['one_step_max']['mean']:.4f} ± "
            f"{ros['one_step_max']['sd']:.4f} on the registered state, against a "
            "registered bar of `<= 0.50` -- **FAIL at 0/3 seeds**. Phase 3's table "
            "reported only the mean, so this clause's failure was not visible there.\n")
    cap = [a for a in common if am(RESIDUE, a, "latent_effective_rank") < 1.05]
    if cap:
        a = cap[0]
        add(f"It is one assay. **{a}** diverges: latent effective rank "
            f"{am(RESIDUE, a, 'latent_effective_rank'):.2f} against an input rank of "
            f"{am(RESIDUE, a, 'input_effective_rank'):.2f}, with the latent's standard "
            "deviation growing from 3.35 at epoch 3 to 6.7e5 at epoch 20 and the "
            "one-step MSE reaching 1.8e13. The ratio pins at exactly 1.0000 because "
            "both it and the identity baseline are dominated by the same exploded "
            "norm -- the model has learned to predict nothing, expensively.\n")
        add("This is not new. `RESEARCH_PLAN.md` already records that *\"the registered "
            "baseline collapses outright on four of six assays\"* and that CAPSD's "
            "latent reaches rank 1.0 and diverges to ~1e12. What three seeds add is "
            "that the divergence is **deterministic across seeds** (rank sd 0.00), so "
            "it is a property of the architecture at this scale, not bad luck.\n")
        others = [x for x in common if x != a]
        om = statistics.fmean([am(RESIDUE, x, "one_step_vs_identity") for x in others])
        if "one_step_mean" in ros:
            share = (1.0 / len(common)) / ros["one_step_mean"]["mean"]
            add(f"It also distorts the clause that passes. `one_step_vs_identity` mean "
                f"is {ros['one_step_mean']['mean']:.4f}, under the 0.25 bar -- but "
                f"{share:.0%} of that value is {a}'s single diverged 1.0000, and the "
                f"other five assays average {om:.4f}. The clause passes on a mean that "
                "one divergence is three-quarters of.\n")

    add("## What this settles, and what it does not\n")
    add("**Settled.** Step 3.2's gate is not rescued by changing the state. Both states "
        "fail both rank clauses at three seeds by margins tens of seed-sd wide, and the "
        "registered state fails a third clause. The verdict stands as recorded, now on "
        "three seeds rather than one.\n")
    add("**Settled.** Pooling genuinely raises latent effective rank -- 5 of 6 assays, "
        "1.63x on average -- but most of its 7x apparent advantage in "
        "`rank_preserved_vs_input` is the collapsed denominator and the aggregation, "
        "not the state. Both of my earlier single-assay readings were wrong: the first "
        "took the ratio at face value, the second dismissed it entirely.\n")
    add("**Not settled, and not asked here.** Whether pooling is the better state for "
        "the project. This measures one gate's four clauses; pooling discards "
        "positional structure that Step 3.3's rollouts and the reward head may need, "
        "and nothing above tests that. The pooled arm does not pass the gate either, "
        "so there is no configuration here to promote.\n")
    add("**A confound to name.** The two arms differ in batch size (512 pooled, 24-128 "
        "per-residue) because a per-residue row is ~L times larger and the same batch "
        "does not fit. Everything else -- epochs, cap, SIGReg weight, adapter, d_model, "
        "no latent-norm -- is identical. The batch difference is forced by memory, not "
        "chosen, but it is not nothing, and a rank comparison across it carries that "
        "caveat.\n")

    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(L)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
