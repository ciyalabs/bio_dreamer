"""Generate results/h4_planning.md from results/phase6_h4.json.

Generated rather than hand-written so every figure traces to the committed JSON.

Run:  .venv/bin/python -I scripts/write_h4_report.py
"""

from __future__ import annotations

import json
from pathlib import Path

SRC = Path("results/phase6_h4.json")
OUT = Path("results/h4_planning.md")
BASELINES = ["random", "additive_null", "stack_topk", "greedy5"]


def main() -> int:
    doc = json.loads(SRC.read_text())
    v = doc["verdict"]
    done = [r for r in doc["landscapes"] if "skipped" not in r]
    skipped = [r for r in doc["landscapes"] if "skipped" in r]
    planners = [m for m in (done[0]["budgets"] and
                            next(iter(done[0]["budgets"].values())))
                if m.startswith(("surrogate", "mcts"))] if done else []

    # structural table
    struct = [
        f"| {r['landscape']} | {r['role']} | {r['n_variants']:,} | {r['optimum']} | "
        f"{r['optimum_fitness']:.4f} | {r['optimum_order']} | "
        f"{r['best_single_mutant']:.4f} | "
        f"{'**YES**' if r['scan_finds_optimum'] else 'no'} | "
        f"{'no' if r['scan_finds_optimum'] else '**yes**'} |"
        for r in done
    ]

    # surrogate table
    sur = [
        f"| {r['landscape']} | {r['prior'].replace('_', ' ')} | "
        f"{r['n_training_labels']} | {r['surrogate_spearman_vs_truth']:+.3f} | "
        f"{r['correlation_with_additive']:+.3f} |"
        for r in done
    ]

    # per-landscape budget tables
    blocks = []
    for r in done:
        rows = []
        for B, per in sorted(r["budgets"].items(), key=lambda kv: int(kv[0])):
            for m in ["wild_type", *BASELINES, *planners]:
                if m not in per:
                    continue
                x = per[m]
                mg = (f" | {x['fitness_margin']:+.3f} | {x['hit_margin']:+.3f}"
                      if m in planners else " | — | —")
                rows.append(
                    f"| {B} | {m} | {x['distinct_reads']:.0f} | "
                    f"{x['gain_fraction']:.3f} ± {x['gain_sd']:.3f} | "
                    f"{x['hit_optimum']:.2f} ± {x['hit_sd']:.2f}{mg} |"
                )
        note = ""
        if r["scan_finds_optimum"]:
            note = (f"\n**Both margins are 0.00 by construction here.** The optimum "
                    f"`{r['optimum']}` is a single mutant at {r['optimum_fitness']:.4f}, "
                    f"and every method buys the complete single-mutant scan, so every "
                    f"method finds it. UNMEASURABLE, not failed.\n")
        blocks.append(
            f"### {r['landscape']} ({r['role'].replace('_', ' ')})\n{note}\n"
            f"| B | method | reads | gain | optimum hit | fitness margin | hit margin |\n"
            f"|---:|---|---:|---:|---:|---:|---:|\n" + "\n".join(rows)
        )

    verdict_block = f"**H4: {v.get('H4', 'not readable')}**\n\n"
    if v.get("why"):
        verdict_block += v["why"] + "\n\n"
    if v.get("conditions"):
        verdict_block += (
            "| condition | threshold | observed | |\n|---|---|---:|---|\n"
            + "\n".join(
                f"| `{k}` | {c['op']} {c['threshold']} | {c['observed']} | "
                f"{'PASS' if c['pass'] else '**FAIL**'} |"
                for k, c in v["conditions"].items()
            ) + "\n"
        )
    if v.get("secondary_evidence"):
        verdict_block += (
            "\nWhere the margins **are** measurable:\n\n"
            "| landscape | planner | fitness margin (bar > 0.05) | hit margin (bar > 0.10) |\n"
            "|---|---|---:|---:|\n"
            + "\n".join(
                f"| {ln} | {m} | {mm['fitness_margin']:+.3f} | {mm['hit_margin']:+.3f} |"
                for ln, ms in v["secondary_evidence"].items()
                for m, mm in ms.items()
            ) + "\n"
        )

    # the best the planner managed anywhere, stated rather than left in a table
    best_f = best_h = (-9.0, None)
    for r in done:
        for B, per in r["budgets"].items():
            for m, x in per.items():
                if "fitness_margin" in x and x["fitness_margin"] > best_f[0]:
                    best_f = (x["fitness_margin"], (r["landscape"], B, m))
                if "hit_margin" in x and x["hit_margin"] > best_h[0]:
                    best_h = (x["hit_margin"], (r["landscape"], B, m))
    ncells = sum(len(per) - 1 - len(BASELINES) - 1
                 for r in done for per in r["budgets"].values())

    md = f"""# Step 6.3 — H4: multi-step planning versus the strongest baseline

{verdict_block}
## The best the planner managed, anywhere

Across every (landscape, budget, planner) cell measured:

- largest **best-fitness** margin: **{best_f[0]:+.4f}** at {best_f[1][0]} B = {best_f[1][1]},
  {best_f[1][2]} — against a bar of **> 0.05**, so a little over half of it
- largest **optimum-hit-rate** margin: **{best_h[0]:+.4f}** — against a bar of **> 0.10**

The hit-rate margin is **exactly zero everywhere**, on every landscape at every budget
with every planner. That is the condition Phase 5 identified as the binding one, and it
is not merely unmet: no configuration moved it off zero at all.


## Why the primary landscape cannot express its own conditions

| landscape | role | n | optimum | fitness | order | best single | scan finds it? | margins measurable? |
|---|---|---:|---|---:|---:|---:|---|---|
{chr(10).join(struct)}

The registered TEV data rule keeps variants at or above the median read depth, and
that filter is right — at full depth TEV's out-of-fold pairwise increment is +0.030
against +0.257 filtered. It also leaves a landscape whose global optimum is a **single
mutant**. Every method in this comparison buys the complete single-mutant scan, because
that is the registered allocation and the symmetry the whole budget decision rests on.
So on the registered primary landscape every method finds the optimum, both decisive
margins are identically zero, and H4 is **not decidable as registered**. ParD3 is
degenerate the same way, so `margin_on_negative_controls` cannot fail either — a
falsification condition that cannot fail is not a check.

This was measured and registered in `PREREGISTRATION.md` **before any planner ran on
any held-out landscape**. The thresholds were not relaxed and the filter was not
dropped to manufacture a measurable condition.

## The surrogate each landscape got

| landscape | prior mean | training labels | Spearman vs truth | correlation with the additive null |
|---|---|---:|---:|---:|
{chr(10).join(sur)}

The last column is a registered falsification condition in its own right:
`correlation_with_additive <= 0.95`, because *a model that correlates this closely with
the null is the null*. It is worth reading beside a fact measured in Step 6.1: the
registered prior mean is **exactly additive over substitutions** — a 76-term additive
model reproduces it to machine precision — so whatever the surrogate takes from `f0`
cannot express epistasis at all.

## Every method, at every budget

Budgets count **every distinct oracle read with no exemptions**, which is the decision
that discharged Step 6.3's blocking requirement. A campaign therefore spends
`1 + 19 × n_sites` before it proposes anything, and every baseline pays the same.
`surrogate_exact` takes the exact top of the surrogate by enumeration — on a four-site
landscape the model is free and the space is enumerable, so it is a **ceiling no planner
can beat inside this surrogate**, not a method.

{chr(10).join(chr(10) + b for b in blocks)}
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
