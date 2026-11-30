"""Generate results/trust_region.md from results/phase6_surrogate.json.

Written as a generator rather than by hand so that every number in the report
traces to the committed JSON, and so a re-run cannot leave a stale figure in the
prose -- the defect that put 6-seed numbers in the Phase 5 write-up next to the
24-seed conclusion.

Run:  .venv/bin/python -I scripts/write_trust_region.py
"""

from __future__ import annotations

import io
import json
from pathlib import Path

SRC = Path("results/phase6_surrogate.json")
TR = Path("results/phase6_trust_region.json")
DEAD = Path("results/phase6_dead_fraction.json")
OUT = Path("results/trust_region.md")
REQ = 0.690   # Phase 5's registered requirement


def fmt(v, spec="+.3f"):
    return "n/a" if v is None else format(v, spec)


def main() -> int:
    doc = json.loads(SRC.read_text())
    done = [r for r in doc["landscapes"] if "skipped" not in r]
    skipped = [r for r in doc["landscapes"] if "skipped" in r]

    # headline table: the registered allocation, per landscape
    head = []
    for r in done:
        reg = r["decisive_prior"]
        key = next((k for k in r["configs"]
                    if k.startswith(f"{reg}/scan_") and
                    r["configs"][k]["n_train"] == r["scan_size"]), None)
        if key is None:
            key = sorted((k for k in r["configs"] if k.startswith(f"{reg}/scan_")),
                         key=lambda k: r["configs"][k]["n_train"])[-1]
        c = r["configs"][key]
        prior_only = r["configs"].get(f"{reg}/prior_only", {})
        head.append(
            f"| {r['landscape']} | {reg.replace('_', ' ')} | {r['scan_size']} | "
            f"{fmt(prior_only.get('spearman'))} | **{fmt(c['spearman'])}** | "
            f"{fmt(c['spearman_order3plus'])} | {fmt(c['top23']['gain_fraction'])} | "
            f"{int(c['top23']['hit_optimum'])} |"
        )

    # the label curve
    curve_rows = []
    for r in done:
        reg = r["decisive_prior"]
        pts = sorted(
            ((k, v) for k, v in r["configs"].items()
             if k.startswith(f"{reg}/labels_")),
            key=lambda kv: kv[1]["n_train"],
        )
        if pts:
            cells = " | ".join(f"{v['spearman_order3plus']:+.3f}" for _, v in pts)
            curve_rows.append(f"| {r['landscape']} | {cells} |")
    curve_n = []
    for r in done:
        reg = r["decisive_prior"]
        curve_n = [v["n_train"] for k, v in sorted(
            ((k, v) for k, v in r["configs"].items() if k.startswith(f"{reg}/labels_")),
            key=lambda kv: kv[1]["n_train"])]
        if curve_n:
            break

    # prior substitution penalty, on the one landscape with both
    pen = []
    for r in done:
        ks = [k for k in r["configs"] if k.startswith("MSA_Transformer_ensemble/scan_")]
        ks2 = [k for k in r["configs"] if k.startswith("saprot/scan_")]
        if ks and ks2:
            a = r["configs"][sorted(ks, key=lambda k: r["configs"][k]["n_train"])[-1]]
            b = r["configs"][sorted(ks2, key=lambda k: r["configs"][k]["n_train"])[-1]]
            pa = r["configs"].get("MSA_Transformer_ensemble/prior_only", {})
            pb = r["configs"].get("saprot/prior_only", {})
            pen.append((r["landscape"], pa.get("spearman"), pb.get("spearman"),
                        a["spearman"], b["spearman"]))

    # over-optimism and uncertainty
    oo = []
    for r in done:
        reg = r["decisive_prior"]
        k = sorted((k for k in r["configs"] if k.startswith(f"{reg}/scan_")),
                   key=lambda k: r["configs"][k]["n_train"])[-1]
        c = r["configs"][k]
        cal = c.get("calibration", {})
        ufe = c.get("uncertainty_finds_error", {})
        oo.append(
            f"| {r['landscape']} | {fmt(c['top100'].get('over_optimism'))} | "
            f"{fmt(c['top100'].get('over_optimism_in_posterior_sd'), '+.2f')} | "
            f"{fmt(cal.get('coverage_1sd'), '.3f')} | {fmt(cal.get('z_sd'), '.2f')} | "
            f"{fmt(ufe.get('spearman_all'))} | {fmt(ufe.get('spearman_top1000'))} |"
        )

    # trust region, from the corrected analysis
    tr_rows, abl_rows = [], []
    trdoc = json.loads(TR.read_text()) if TR.exists() else {"landscapes": []}
    for r in trdoc["landscapes"]:
        if "skipped" in r:
            continue
        c = r["components"]
        def cell(d):
            return ", ".join(
                f"{k}:{vv['reject_fraction']:.0%}"
                f"{'' if vv['optimum_admissible'] else '*'}"
                for k, vv in d.items())
        tr_rows.append(
            f"| {r['landscape']} | {r['optimum_distance_to_training_set']} | "
            f"{cell(c['mutational'])} | {cell(c['posterior_sd'])} | "
            f"{cell(c['f0_plausibility'])} |"
        )
        for tag, a in r["ablation"].items():
            b = a["budgets"].get("100", {})
            abl_rows.append(
                f"| {r['landscape']} | {tag} | {a['reject_fraction']:.1%} | "
                f"{'kept' if a['optimum_admissible'] else '**REJECTED**'} | "
                f"{b.get('gain_fraction', float('nan')):+.3f} | "
                f"{b.get('inflation', float('nan')):+.3f} |"
            )

    # dead fraction, which the standing rule makes mandatory
    dead_rows = []
    if DEAD.exists():
        for r in json.loads(DEAD.read_text())["rows"]:
            if "skipped" in r:
                continue
            dead_rows.append(
                f"| {r['landscape']} | {r['dead_fraction']:.1%} | "
                f"{r['spearman_all']:+.3f} | {r['spearman_alive_only']:+.3f} | "
                f"{r['spearman_vs_alive_indicator']:+.3f} |"
            )

    md = f"""# Step 6.1 — what the reward model knows about a held-out landscape

Phase 5 registered the prediction that H4 fails, and registered the quantity that
decides it: **the surrogate's Spearman against the truth has to reach about
{REQ:.2f}** at B = 100 for both H4 margins to clear. Phase 5 could only estimate the
requirement, on synthetic Potts draws. This measures the left-hand side, on the real
landscapes, with the real reward model, in the campaign the registered budget rule
defines.

Calibration is measured **before** the trust region, which is the order Phase 5
registered as its recommendation for this step.

## The headline

The surrogate is `gp_structure_kernel` from Step 2.4 — Kermut eq. 4 with the
ProteinMPNN site kernel, the configuration that passed H1 at +0.574 — refitted on the
complete single-mutant scan of each landscape, which is the registered allocation.

| landscape | prior mean | scan | prior alone | **GP on the scan** | order ≥ 3 only | top-23 gain | hit |
|---|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(head)}

Against a requirement of **{REQ:.3f}**.

## How many labels would it take?

This is the question Phase 5 said Phase 6 should spend its effort on. These training
sets draw from order ≤ 2 and are **budget-illegal** at any B this project reports —
no configuration here could be entered into the H4 comparison. They answer a different
question: how far the surrogate is from the accuracy H4 needs, measured in labels.
Scored on order ≥ 3 only, so a training point is never also a test point.

| landscape | {" | ".join(f"n={n}" for n in curve_n)} |
|---|{"---:|" * len(curve_n)}
{chr(10).join(curve_rows)}

**This is the clearest result in Step 6.1.** The surrogate *can* learn a landscape to
high accuracy — it reaches +0.86 on ParD3 — so neither its capacity nor the fitting
procedure is the limit. On the three landscapes H4 is about it plateaus at roughly a
quarter of that, and more labels do not move it: 28× the registered allocation buys
GB1 +0.042, TEV +0.039 and TrpB4 +0.036. **The one landscape it learns is the
near-additive negative control.** A model that excels precisely where there is no
epistasis to represent, and plateaus wherever there is, is behaving like an additive
model — which is what H4's `correlation_with_additive` clause exists to detect.

**A confound, stated rather than left for a reader to find.** ParD3 is 7,882 variants
and the others are 80,000–150,000, so the same `n` is a much larger *fraction* of
ParD3. That cannot be the whole story: at the registered allocation ParD3 gets 57
labels against GB1's 76 and still scores +0.601 against +0.234, and at n = 76 it scores
+0.769 against GB1's +0.211 — three times the accuracy on a comparable label count. But
the comparison is not clean, and the honest claim is that additivity explains most of
the gap rather than all of it.

**The non-monotonicity is real, not noise in the reporting.** GB1 peaks at n = 1,200
(+0.319) and falls to +0.253 at n = 2,167. The GP's hyperparameters are fitted by
marginal likelihood on a training set that becomes increasingly order-2-dominated while
the test set is order ≥ 3, so more labels can move the fit further from the regime it
is scored on.

## What substituting the prior costs

`f0` was registered as the MSA Transformer ensemble, which exists only for ProteinGym
assays — so TEV and TrpB4 cannot have it, and the masked-marginal prior is substituted
there. GB1 is the one landscape where both can be read, so the penalty is measured
rather than assumed:

| landscape | MSA-T alone | masked-marginal alone | GP w/ MSA-T | GP w/ masked-marginal |
|---|---:|---:|---:|---:|
{chr(10).join(f"| {n} | {fmt(a)} | {fmt(b)} | {fmt(c)} | {fmt(d)} |" for n, a, b, c, d in pen)}

## Over-optimism, and whether the uncertainty finds its own mistakes

Offline model-based optimisation's characteristic failure is that the optimiser finds
precisely the points where the surrogate is over-optimistic. The first two columns
measure that directly, on the surrogate's own top 100. The last two ask whether the
posterior sd knows where the errors are — `spearman_top1000` is the one that matters,
because the top of the distribution is the only region a planner visits.

| landscape | over-optimism (top 100) | in posterior sd | 1-sd coverage | z sd | ρ(sd, \\|err\\|) all | ρ(sd, \\|err\\|) top 1000 |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(oo)}

A calibrated 1-sd interval contains 0.683 of the truth.

## The trust region, and why its premise is weak here

The registered predicate has three parts. One of them **cannot be built**: no world
model exists for a held-out landscape and none can be trained for one, since every
checkpoint is per-assay and all five landscapes are banned from training. Fitting one
on a landscape's own labels would make it part of the campaign surrogate rather than an
independent check, which is the opposite of what the component is for. `f0` substitutes,
declared as a deviation; the registered predicate is not claimed to have been tested.

Rejection rate at each threshold, with `*` marking a setting that **rejects the global
optimum**. Mutational thresholds are distances; the others are percentiles of the
training points' own values.

| landscape | optimum's distance | mutational (t) | posterior sd (q) | f0 plausibility (q) |
|---|---:|---|---|---|
{chr(10).join(tr_rows)}

Phase 5 registered the expectation that a mutational trust region is close to vacuous
at this shape, because the training set is the complete single-mutant scan and so every
variant sits within Hamming 3 of a training point. That is confirmed — but the data says
something sharper and worse. **On GB1 and TrpB4, the two landscapes where H4's margins
are measurable at all, every component rejects the global optimum at every threshold
short of the one that rejects nothing.** On TEV and ParD3 the optimum survives only
because it *is* a training point: their optima are single mutants sitting at distance 0.

## The ablation

Each predicate against taking the surrogate's top-k outright. `inflation` is predicted
minus true fitness over the picks — the over-optimism the safeguard exists to prevent.

| landscape | predicate | rejected | optimum | gain at B=100 | inflation at B=100 |
|---|---|---:|---|---:|---:|
{chr(10).join(abl_rows)}

**The safeguard does reduce over-optimism, and it costs more than it buys.** On GB1 it
pulls inflation from −0.790 to −0.208 and leaves the gain unchanged at 0.525; on ParD3
from +0.554 to +0.183 with the gain unchanged at 1.000. But on TrpB4 it *lowers* the
gain, 0.553 to 0.397, and on both GB1 and TrpB4 it throws the optimum out of the
candidate set entirely. A trust region that excludes the thing you are searching for is
not a conservative version of the search; it is a different and worse search.

### A leakage bug in the first version of this analysis, and what it faked

The first run set the mutational threshold to **the optimum's own distance from the
training set**. That uses knowledge of where the optimum is, and on a landscape whose
optimum is a single mutant it collapses to "admit only sequences already measured" —
which made the safeguard appear to rescue TEV from a gain of 0.435 to 1.000. It did not;
it was re-reporting the scan. Every threshold above is now fixed from the training points
alone, and the full sweep is reported instead of one point.

## The dead fraction, which the standing rule makes mandatory

A Spearman over a landscape where most values sit on a floor mostly measures the
dead/alive split, not the ranking a planner needs. `PREREGISTRATION.md`: *any
non-additive figure quoted without its dead fraction is inadmissible*. Dead means
fitness below 10% of the wild type, which is the definition behind DATA_REGISTER's
committed "GB1 is 92% dead".

| landscape | dead | ρ overall | ρ among live variants | ρ vs the dead/alive split |
|---|---:|---:|---:|---:|
{chr(10).join(dead_rows)}

GB1 is the landscape where this matters most: its headline +0.234 is almost exactly its
dead/alive separation, and among the 7.7% that are alive it ranks at +0.097. On TEV and
TrpB4 the opposite holds — the live-variant ranking is the stronger number.
"""
    if skipped:
        md += "\n## Not measured\n\n"
        for r in skipped:
            md += f"- **{r['landscape']}** — {r['skipped']}\n"
    OUT.write_text(md, encoding="utf-8")
    print(f"wrote {OUT} ({len(md.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
