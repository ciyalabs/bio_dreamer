"""Merge the sharded active-learning runs into one table.

`his3_active_full.py` shards by seed so several processes can share a GPU. Each writes
`results/his3_active_full_s<n>.json`; this merges them and renders the combined report,
so the shard count is an implementation detail rather than something the result depends
on.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
STRATEGIES = ("random", "exploit", "ucb-1", "ucb-2")


def main() -> None:
    rows = []
    for f in sorted(RES.glob("his3_active_full_s*.json")):
        rows.extend(json.loads(f.read_text()))
    if not rows:
        raise SystemExit("no shards found")
    (RES / "his3_active_full.json").write_text(json.dumps(rows, indent=2) + "\n")
    budgets = sorted({r["budget"] for r in rows})
    seeds = sorted({r["seed"] for r in rows})
    print(f"  merged {len(rows)} campaigns, {len(seeds)} seeds, budgets {budgets}")

    def get(b, s, k="n_better"):
        return np.array([r[k] for r in sorted((x for x in rows if x["budget"] == b
                                               and x["strategy"] == s), key=lambda x: x["seed"])])

    out = ["# Active learning on HIS3: how much does choosing what to measure buy?", "",
           f"496,137 variants over 171 positions. Every strategy gets the same budget, "
           f"1,000 of it random before any model exists, then rounds of 500. "
           f"**{len(seeds)} seeds.** Models warm-start across rounds.", "",
           "**How many variants in the whole landscape beat the best one found** — lower "
           "is better; 0 means the campaign found the global optimum.", "",
           "| budget | " + " | ".join(STRATEGIES) + " |", "|---:|" + "---:|" * len(STRATEGIES)]
    for b in budgets:
        cells = []
        for s in STRATEGIES:
            v = get(b, s)
            cells.append(f"{np.median(v):.0f} ({np.percentile(v,25):.0f}–{np.percentile(v,75):.0f})"
                         if len(v) else "—")
        out.append(f"| {b:,} | " + " | ".join(cells) + " |")
    out += ["", "Median with interquartile range.", "",
            "## Paired against random on the same seed", "",
            "| budget | " + " | ".join(s for s in STRATEGIES if s != "random") + " |",
            "|---:|" + "---:|" * (len(STRATEGIES) - 1)]
    for b in budgets:
        base = get(b, "random")
        cells = []
        for s in STRATEGIES:
            if s == "random":
                continue
            v = get(b, s)
            if not len(v) or not len(base):
                cells.append("—")
                continue
            d = base - v
            cells.append(f"{np.median(d):+.0f} ({int((d > 0).sum())}/{len(d)} seeds)")
        out.append(f"| {b:,} | " + " | ".join(cells) + " |")
    out += ["", "Positive means the strategy beat random on that seed. The seeds differ "
            "enormously in difficulty, so the paired difference is the honest comparison "
            "and an unpaired mean would hide it.", ""]
    hits = [(b, s, int((get(b, s) == 0).sum()), len(get(b, s)))
            for b in budgets for s in STRATEGIES if len(get(b, s)) and (get(b, s) == 0).any()]
    if hits:
        out += ["## Campaigns that found the global optimum", "",
                "| budget | strategy | seeds |", "|---:|---|---:|"]
        out += [f"| {b:,} | {s} | {n}/{tot} |" for b, s, n, tot in hits]
        out.append("")
    (RES / "his3_active_full.md").write_text("\n".join(out) + "\n")
    print(f"  wrote results/his3_active_full.md")


if __name__ == "__main__":
    main()
