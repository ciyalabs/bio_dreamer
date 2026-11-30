"""results/gate_metric.md — what Step 3.2's rank clause actually measures.

Generated from results/rank_vs_data/ and the two gate readings. Do not edit by hand.
"""

from __future__ import annotations

import glob
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "gate_metric.md"


def sweep() -> list[tuple]:
    rows = []
    for f in sorted(glob.glob(str(ROOT / "results/rank_vs_data/phot_pooled_n*.json")),
                    key=lambda x: int(re.search(r"n(\d+)", x).group(1))):
        d = json.loads(Path(f).read_text())
        s = d["summary"]
        rows.append((
            int(re.search(r"n(\d+)", f).group(1)),
            s["input_effective_rank"],
            s["latent_effective_rank_ratio"] * int(d["config"]["d_model"]),
            s["rank_preserved_vs_input"],
            s["one_step_vs_identity"],
        ))
    return rows


def main() -> int:
    rows = sweep()
    if not rows:
        raise SystemExit("no sweep under results/rank_vs_data/")
    lo, hi = min(r[3] for r in rows), max(r[3] for r in rows)
    L: list[str] = []
    add = L.append

    add("# What Step 3.2's rank clause measures\n")
    add("**Generated from `results/rank_vs_data/`. Do not edit by hand.**\n")
    add("Step 3.2's gate is `rank_preserved_vs_input` **mean >= 0.70, min >= 0.50** plus "
        "two one-step clauses. `rank_preserved_vs_input` is a ratio: the latent's "
        "effective rank over the *input's* effective rank. Phase 7 found it confounded "
        "in three ways, and the gate's verdict is sensitive to all three.\n")

    add("## 1. It moves by 2.6x on data volume alone\n")
    add("One assay (PHOT), one state (pooled), one seed, 20 epochs. **Only the number of "
        "transitions changes.**\n")
    add("| transitions | input eff. rank | latent eff. rank | `rank_preserved` | "
        "`one_step/identity` |")
    add("|---:|---:|---:|---:|---:|")
    for n, i, l, p, o in rows:
        add(f"| {n:,} | {i:.2f} | {l:.2f} | **{p:.4f}** | {o:.4f} |")
    add("")
    add(f"The ratio spans **{lo:.3f} to {hi:.3f}**, a factor of {hi / lo:.1f}, and "
        "crosses the 0.70 threshold inside a single assay. It moves for two compounding "
        "reasons: the latent's rank genuinely grows with data (4.06 -> 7.72, which is "
        "learning), **and the input's effective rank falls** (8.60 -> 6.32) as more "
        "states concentrate the covariance spectrum. Only the first is a property of the "
        "model.\n")
    add("`one_step_vs_identity` over the same sweep is monotone in the right direction, "
        f"{rows[0][4]:.4f} -> {rows[-1][4]:.4f}. The two clause families do not share "
        "this problem.\n")

    add("## 2. The denominator depends on the state, so it cannot compare states\n")
    add("Mean-pooling destroys rank before the world model is given the input. Measured "
        "on PHOT at 20,000 transitions, 3 seeds:\n")
    add("| state | input eff. rank | latent eff. rank | `rank_preserved` |")
    add("|---|---:|---:|---:|")
    add("| pooled | 7.5 | **5.0** | 0.6671 |")
    add("| per-residue (registered) | 90.4 | **21.3** | 0.2354 |")
    add("")
    add("The pooled arm preserves a larger fraction of a twelve-times-smaller quantity. "
        "In absolute terms the per-residue latent carries **4.3x more effective "
        "dimensions**, so the ratio ranks the two states in the opposite order to the "
        "thing the gate is trying to measure. Phase 7's `abl_pooling` was first reported "
        "on the ratio alone and that reading is withdrawn.\n")

    add("## 3. The gate averages across assays that differ threefold in data\n")
    add("The mean clause is a mean over six planning assays whose transition counts run "
        "from 20,513 (D7PM05) to the 60,000 cap (PHOT). Given (1), that mean is part "
        "architecture and part data volume. In the pooled reading PHOT scores 1.2128 and "
        "the other five fall between 0.2589 and 0.4384, so one assay carries the mean.\n")

    add("## What this does and does not change\n")
    add("It does **not** rescue Step 3.2. Both states fail both rank clauses at three "
        "seeds, and the one-step clauses -- which are not confounded this way -- are the "
        "ones that cleanly separate configurations. It does mean that `rank_preserved_vs_"
        "input` should not be read as a measure of representation quality without its "
        "denominator and its transition count beside it, and that comparisons across "
        "states or across assays on this metric alone are not valid.\n")
    add("The honest summary of the metric: a model that has learned nothing can score "
        "1.447 on it (Step 7.1's `abl_inverse_head`), and a fixed model can score "
        "anywhere from 0.47 to 1.22 depending on how much data it was shown.\n")
    add("## A note on the clause this one replaced\n")
    add("Step 3.2 superseded `latent_effective_rank_ratio >= 0.5` on 2026-11-28 in "
        "favour of `rank_preserved_vs_input`. The superseded clause divides by "
        "`d_model`, which is a design choice, and that is a real objection. But it does "
        "**not** divide by the input, so it is immune to confounds (2) and (3) above, "
        "and it ranks the two states in the direction the absolute numbers do: "
        "per-residue 21.3/256 = 0.083 against pooled 5.0/256 = 0.020.\n")
    add("This is an observation, not a proposal to change a registered threshold after "
        "seeing the data. Both clauses fail on both states by a wide margin, so nothing "
        "turns on which is used here. It is recorded because the replacement was made on "
        "the grounds that a ratio to `d_model` is arbitrary, and the ratio that replaced "
        "it turns out to be arbitrary in a way that was not noticed -- it varies with "
        "the state, the assay and the amount of data, none of which is the model.\n")

    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(L)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
