"""results/seeds_variance.md -- Step 7.2, from the committed JSON.

Written by a script and not by hand, for the reason Step 6.2's report was: a table
copied out of a terminal drifts from the file it came from, and nobody notices.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ROOT / "results" / "phase7_seeds.json"
REPRO = ROOT / "results" / "phase7_repro.json"
OUT = ROOT / "results" / "seeds_variance.md"


def main() -> int:
    s = json.loads(SEEDS.read_text())
    r = json.loads(REPRO.read_text()) if REPRO.exists() else {"targets": []}
    L: list[str] = []
    add = L.append

    add("# Step 7.2 — seeds, variance and reproducibility\n")
    add("**Generated from `results/phase7_seeds.json` and `results/phase7_repro.json`. "
        "Do not edit by hand.**\n")

    add("## What counts as a headline number\n")
    add("A definition chosen before the answer was known, and not by me: **a headline "
        "number is a metric with a threshold in `plan.yaml`**. There are "
        f"{s['n_headline_numbers']} of them besides Step 7.2's own. They are exactly the "
        "numbers that decided a hypothesis or a gate, they were registered in Phase 0, "
        "and no selection among them was possible after the fact.\n")

    counted = [c for c in s["census"] if c["n_seeds"] is not None and not c["deterministic"]]
    under = sorted([c for c in counted if c["n_seeds"] < 3],
                   key=lambda c: (c["n_seeds"], c["step"]))
    add(f"- **{len(counted)}** carry a seed count that the gate reads")
    add(f"- **{s['n_deterministic']}** are deterministic *and verified* by an identical "
        "re-run, so a seed count does not apply")
    add(f"- **{s['n_not_measured']}** were never measured at all")
    add(f"- **`min_seeds_on_headline` = {s['min_seeds_on_headline']}**, against a "
        "registered floor of 3")

    nm = [c for c in s["census"] if c["n_seeds"] is None and not c["deterministic"]]
    if not under and s["min_seeds_on_headline"] is not None:
        add("\n### Two things to read with that number\n")
        if nm:
            add(f"**The minimum excludes {len(nm)} registered threshold"
                f"{'' if len(nm) == 1 else 's'} that "
                f"{'was' if len(nm) == 1 else 'were'} never measured** — "
                + ", ".join(f"`{c['step']} {c['metric']}`" for c in nm)
                + ". A number that was never produced has no seed count to take a "
                "minimum over, so excluding it is the only coherent reading; but it is "
                "excluded, not satisfied, and counting it as zero would fail this gate. "
                "It is recorded as an unmeasured threshold in its own right, which is a "
                "worse deficiency than a thin seed count and is not fixed by this "
                "step.\n")
            if any(c["metric"] == "error_growth_slope_ratio" for c in nm):
                add("That one is unmeasured for a reason that is on the record rather "
                    "than by neglect: `results/h2_dynamics.md` reports it **NOT "
                    "APPLICABLE** because the denominator, World Model B's error-growth "
                    "slope, is itself <= 0 (-0.00096 +/- 0.00020) -- B's rollout error "
                    "does not compound, so a ratio against it is undefined -- and the "
                    "flow arm it would be compared to diverged on all three seeds. The "
                    "condition is **not met rather than waived**; it cannot be made "
                    "meaningful by running more seeds.\n")
        split = sorted({c["step"] for c in counted
                        if c["source"].startswith("distinct seed")
                        and c["step"].startswith("2.")})
        if split:
            add(f"**For step(s) {', '.join(split)} the seeds are *split* seeds, not "
                "training seeds.** They re-draw H1's 300-point training split and "
                "refit; they do not re-initialise a network. That is the variance the "
                "H1 headline was most exposed to, and re-seeding it is what withdrew "
                "`zeroshot_feature_margin`'s PASS below — but it is a narrower claim "
                "than seed-robustness of a trained model, and the census's seed column "
                "does not distinguish them.\n")

    if under:
        add("\n### The numbers that fall short\n")
        add("| step | condition | seeds | where the count comes from |")
        add("|---|---|---:|---|")
        for c in under:
            add(f"| {c['step']} | `{c['condition']}` | {c['n_seeds']} | {c['source']} |")
        add("")

    add("\n## The full census\n")
    add("| step | hypothesis | condition | seeds | source |")
    add("|---|---|---|---:|---|")
    for c in sorted(s["census"], key=lambda c: (c["step"], c["metric"])):
        n = "det" if c["deterministic"] else ("--" if c["n_seeds"] is None
                                              else str(c["n_seeds"]))
        add(f"| {c['step']} | {c['hypothesis']} | `{c['condition']}` | {n} | "
            f"{c['source']} |")

    sweep = s.get("h1_split_seed_sweep")
    add("\n## H1's headline could not be re-seeded at all\n")
    add("`h1_split` draws 300 training points at random from each assay's order<=2 pool. "
        "Only the draw seed 0 made was ever encoded -- 300 of D7PM05's 11,317 -- so every "
        "other seed asked for a variant with no embedding and died on a `KeyError`. H1's "
        "verdict rested on one split not because one was judged enough but because one "
        "was all the cache could serve.\n")
    add("Fixing it took encoding the whole order<=2 pool: **60,424 variants, 21.4M "
        "residues**, on a rented A40. Two things about that encode are part of the "
        "result:\n")
    add("- **The leakage firewall bans four of H1's eleven assays from the training "
        "corpus** (`F7YBW8_MESOW` x2, `HIS7_YEAST`, `SPG1_STRSG`). They were not widened. "
        "Their training draw is whatever was already cached and does not move with the "
        "seed, so the spread below is a **lower bound** on H1's split-to-split variance.")
    add("- `h1_split` now takes an eligibility mask, applied **only as a fallback** after "
        "the registered draw. An earlier version applied it up front and silently moved "
        "the seed-0 split wherever more variants happened to be cached; "
        "`scripts/phase7_repro.py` caught it at max |delta| 0.328 before anything was "
        "committed. `tests/unit/test_reward.py` pins both halves.")
    add("")

    if sweep:
        add("| metric | registered bar | seed 0 | mean ± sd (n=5) | seeds clearing |")
        add("|---|---|---:|---:|---:|")
        for label, rec in sweep.items():
            bar = (f"`{rec['op']} {rec['threshold']}`" if "threshold" in rec else "--")
            clearing = (f"**{rec['n_seeds_clearing']}/{rec['n_seeds']}**"
                        if "n_seeds_clearing" in rec else "--")
            add(f"| `{label}` | {bar} | {rec['headline_value']:.4f} | "
                f"{rec['mean']:.4f} ± {rec['sd']:.4f} | {clearing} |")
        add("")
        # `headline_value` is seed 0's value, kept as its own field because a JSON
        # round-trip turns the per_seed keys into strings and `per_seed[0]` misses.
        def _clears(v, r):
            return v > r["threshold"] if r["op"] == ">" else v >= r["threshold"]

        flipped = [l for l, r in sweep.items()
                   if "threshold" in r and not r["passes_on_mean"]
                   and r["n_seeds_clearing"] == 1
                   and r.get("headline_value") is not None
                   and _clears(r["headline_value"], r)]
        for label in flipped:
            fr = sweep[label]
            h = fr["headline_value"]
            z = (h - fr["mean"]) / fr["sd"] if fr["sd"] else float("nan")
            add(f"### `{label}` — a recorded PASS that does not survive re-seeding\n")
            add(f"The ledger records **PASS** at {h:.4f} against "
                f"`{fr['op']} {fr['threshold']}`. Over five split seeds the mean is "
                f"**{fr['mean']:.6f} ± {fr['sd']:.6f}** and **"
                f"{fr['n_seeds_clearing']} of {fr['n_seeds']}** seeds clear the bar -- "
                f"the one that does is the registered seed, which sits {z:.1f} sd above "
                "the mean.\n")
            add("Nothing was done wrong. The seed was locked before measurement "
                "(`--seed`'s own help reads \"split seed; LOCKED to H1's 0\"), and the "
                "recorded value is what seed 0 gives. The problem is that this "
                f"quantity's seed noise ({fr['sd']:.4f}) is the same size as its "
                f"distance from its threshold "
                f"({abs(fr['mean'] - fr['threshold']):.4f}), "
                "so a one-seed reading could not resolve the comparison it was asked to "
                "decide. Logged in `PREREGISTRATION.md`'s amendment table; the "
                "threshold is unchanged and the PASS is withdrawn as not "
                "reproducible.\n")
            add("The other two conditions re-seed cleanly in opposite directions, so "
                "this is not a case of re-seeding washing everything out: "
                "`gp_margin_over_ridge` passes at every seed and `spearman_mean_gp` "
                "fails at every seed.\n")
    else:
        add("*The sweep has not been run yet; `scripts/phase7_h1_seeds.sh` produces it.*\n")

    add("\n## Reproducibility\n")
    add(f"Re-run at `{r.get('git_sha', '?')[:8]}`, working tree "
        f"{'DIRTY' if r.get('tree_dirty') else 'clean'}.\n")
    add("| target | what | outcome | values compared | max abs | max rel |")
    add("|---|---|---|---:|---:|---:|")
    for t in r.get("targets", []):
        d = t.get("diff") or {}
        n = d.get("n_values_compared", "--")
        a = f"{d['max_abs_diff']:.3g}" if d else "--"
        rel = f"{d['max_rel_diff']:.3g}" if d else "--"
        add(f"| `{t['target']}` | {t['what']} | {t['outcome']} | {n} | {a} | {rel} |")
    add("")
    add("Wall-clock fields are excluded from the comparison. They are stored inside "
        "`epistasis_audit.json` and reported a 182-second \"disagreement\" on a run whose "
        "every number was identical.\n")

    add("### The dirty-tree flag is about provenance, not arithmetic\n")
    add("The tracker has flagged *\"306 completed runs from a dirty tree\"* since Phase 0. "
        "That flag is correct and it still stands: the recorded git sha does not identify "
        "the code those runs used. What it does **not** say is that the numbers are "
        "wrong, and the re-runs above are the first direct evidence either way. Every "
        "shared value reproduced exactly, including a GP fitted by 300 steps of Adam on a "
        "GPU. The honest statement is: the arithmetic reproduces; the provenance chain "
        "does not, and only committing before running fixes that.\n")

    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(L)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
