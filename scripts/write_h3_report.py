"""Generate results/h3_policy.md from results/phase6_h3.json."""

from __future__ import annotations

import json
from pathlib import Path

SRC = Path("results/phase6_h3.json")
OUT = Path("results/h3_policy.md")


def main() -> int:
    doc = json.loads(SRC.read_text())
    v = doc["verdict"]
    done = [r for r in doc["landscapes"] if "skipped" not in r]
    skipped = [r for r in doc["landscapes"] if "skipped" in r]

    verdict_block = f"**H3: {v.get('H3', 'not readable')}**\n\n"
    if v.get("conditions"):
        verdict_block += (
            "| condition | threshold | observed | |\n|---|---|---:|---|\n"
            + "\n".join(
                f"| `{k}` | {c['op']} {c['threshold']} | "
                f"{c['observed']:.4f}" if isinstance(c["observed"], float)
                else f"| `{k}` | {c['op']} {c['threshold']} | {c['observed']}"
                for k, c in v["conditions"].items()
            )
        )
        verdict_block = (
            f"**H3: {v.get('H3')}**\n\n"
            "| condition | threshold | observed | |\n|---|---|---:|---|\n"
            + "\n".join(
                f"| `{k}` | {c['op']} {c['threshold']} | "
                f"{c['observed'] if not isinstance(c['observed'], float) else format(c['observed'], '+.4f')} | "
                f"{'PASS' if c['pass'] else '**FAIL**'} |"
                for k, c in v["conditions"].items()
            ) + "\n"
        )

    blocks = []
    for r in done:
        rows = []
        for c, lv in sorted(r["levels"].items(), key=lambda kv: float(kv[0])):
            best = lv["ranking"][0]
            rows.append(
                f"| ×{float(c):g} | {lv['coverage_1sd']:.3f} | {best} | "
                f"{lv['policies'][best]['gain_mean']:.3f} | "
                f"{lv['top_gap']:.4f} | {lv['gap_over_seed_sd']:.2f} | "
                f"{lv['epistemic_advantage_over_eta0']:+.4f} |"
            )
        pol = sorted({p for lv in r["levels"].values() for p in lv["policies"]})
        at1 = r["levels"].get("1.0") or next(iter(r["levels"].values()))
        per = "\n".join(
            f"| {p} | {at1['policies'][p]['gain_mean']:.3f} ± "
            f"{at1['policies'][p]['gain_sd']:.3f} | {at1['policies'][p]['hit_mean']:.2f} |"
            for p in pol if p in at1["policies"]
        )
        blocks.append(
            f"### {r['landscape']}\n\n"
            f"{r['n_training_labels']} training labels, {r['k_verified']} verification "
            f"reads at B = {doc['config']['budget']}.\n\n"
            f"| sd scale | 1-sd coverage | best policy | its gain | top gap | gap/seed sd | epistemic advantage over η=0 |\n"
            f"|---|---:|---|---:|---:|---:|---:|\n" + "\n".join(rows)
            + f"\n\nEvery policy at the surrogate's own calibration (sd ×1):\n\n"
            f"| policy | gain | optimum hit |\n|---|---:|---:|\n{per}"
        )

    md = f"""# Step 6.2 — H3: policy classes, and whether calibration explains the ranking

{verdict_block}
H3 as registered is deliberately weak: *no policy class will dominate when uncertainty
is miscalibrated*. Its conditions are a real-difference bar
(`policy_gap_over_seed_sd >= 2.0`), a seed floor, a mechanism test
(`spearman_calibration_vs_policy_rank >= 0.5`) and a mandatory `eta = 0` ablation.
**The expected outcome is explicitly allowed to be negative**, and no η was re-tuned
after seeing an outcome.

## A registered deviation, declared before the run

`spearman_calibration_vs_policy_rank` does not say what the correlation runs over. Read
across landscapes it would have n = 4 at best, which cannot resolve a 0.5 bar — the
underpowering defect this project has now hit three times. So the correlation runs
across a deliberate **miscalibration sweep**: the posterior sd is scaled by
c ∈ {doc['config']['miscalibration_sd_scales']}, which moves interval coverage in a known
direction without touching the mean, and the question becomes whether the advantage of
the uncertainty-using policies over `η = 0` tracks how well calibrated the uncertainty
is. That is H3's stated mechanism, tested with enough points to see.

## Two facts about shape that make a null more likely for the wrong reasons

At four sites with a fixed assignment order a **GFlowNet's state graph is a tree** —
every sequence has exactly one trajectory, so trajectory balance has nothing to balance
and the distinctive thing a GFlowNet does cannot occur. For the same reason **PPO's
episode is a one-step bandit**: there is no credit assignment problem, so the entropy
bonus is the only part of PPO doing work. A tie between them here is a statement about
the landscape's shape, not evidence that the methods are equivalent.

## What the run says

**Active Inference's epistemic term contributes nothing.** η ∈ {{0.5, 1, 2, 4}} give
results identical to η = 0 on GB1 and TEV, and +0.011 over it on TrpB4. The
pre-registration states the consequence in advance: *"If PPO with an entropy bonus
matches or beats Active Inference, that is the reported result."* It beats it.

**And the reason is Step 6.1's calibration result, acting as a mechanism.** On GB1 all
seven non-PPO policies tie at **exactly 0.5250** — η = 0, the GFlowNet and MCTS all rank
by the posterior mean, and the η > 0 policies do too, because the posterior sd is small
enough that `mean + η·sd` never reorders the top 23. Step 6.1 measured that posterior as
wildly overconfident (1-sd coverage 0.013–0.060 on GB1 against a calibrated 0.683). **An
epistemic acquisition needs an epistemic term large enough to change a decision, and this
one is not.** Expected free energy therefore collapses to greedy whatever η is set to.

**The dominance is landscape-specific**, and the single number in the verdict table hides
that. On GB1 PPO + entropy leads by 0.042 against seven policies tied at 0.5250 — three
times its own seed sd. On TrpB4 the gap is 0.000. On TEV everything reaches 1.000, because
its optimum is a single mutant bought by the mandatory scan, so no policy can be
distinguished there at all.

**A denominator worth naming.** `policy_gap_over_seed_sd` is reported against the leading
policy's own seed sd. Pooling the sd across all policies — the first version of this
collector — gives **24.0** instead of 3.0 on GB1, because seven of the eight are exactly
deterministic (a fixed ranking's top-k does not vary with the seed) and averaging over
seven zeros drives the denominator to 0.0018. The gap is real either way and the verdict
is unchanged, but 24.0 is an artefact and is not the number quoted.

**The mechanism test fails.** `spearman_calibration_vs_policy_rank` is +0.244 against a
bar of 0.5, so H3's proposed explanation — that the policy ranking is explained by how
well calibrated the uncertainty is — is not supported by this measurement.

## Results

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
