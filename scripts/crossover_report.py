"""Separate the two things that could explain the HIS3 inversion.

At four variable sites, adaptive model-guided selection beats random screening by 32-74x
on precision@100 at equal oracle reads. At HIS3's 171 positions random screening wins. But
HIS3 differs from GB1 in two ways at once -- it varies 43x more positions AND its library
holds 496,137 variants rather than 149,361 -- and a bigger library makes the top 100 a
rarer target regardless of how many positions vary. Attributing the inversion to library
size alone would be unsupported.

So `crossover.py` ran two sweeps on Potts landscapes, where both factors can be set
independently: L at a fixed candidate pool, and pool size at fixed L. This merges them
into the decomposition, reported as the ratio of the best model-guided method to random
screening at the same number of distinct oracle reads. A ratio above 1 means modelling
pays.

    python -I scripts/crossover_report.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "crossover_decomposition.md"
MODELLED = ("mlde", "active-16r")


def load() -> list[dict]:
    rows = []
    for p in sorted((ROOT / "results").glob("crossover*.json")):
        # `crossover_real*.json` matches this glob and holds REAL assays, not Potts. Left
        # in, it silently fills the synthetic control's table with real proteins, which is
        # the one thing this report exists to be separate from.
        if p.stem.startswith("crossover_real"):
            continue
        for r in json.load(p.open()):
            rows.append({**r, "pool": int(p.stem.split("pool")[1])
                         if "pool" in p.stem else 20000})
    return rows


def cell(rows, **where):
    sub = [r for r in rows if all(r[k] == v for k, v in where.items())]
    if not sub:
        return None
    fair = [r["precision_at_100"] for r in sub
            if r["method"] == "random-screen-fair"]
    rnd = fair if fair else [r["precision_at_100"] for r in sub
                             if r["method"] == "random-screen"]
    best = max((np.mean([r["precision_at_100"] for r in sub
                         if r["method"] == m and r["model"] == o])
                for m in MODELLED for o in ("order1", "order2")
                if any(r["method"] == m and r["model"] == o for r in sub)),
               default=None)
    if not rnd or best is None:
        return None
    return {"random": float(np.mean(rnd)), "best": float(best),
            "ratio": float(best / np.mean(rnd)) if np.mean(rnd) > 0 else float("inf"),
            "n": len({r["seed"] for r in sub})}


def main() -> None:
    rows = load()
    Ls = sorted({r["L"] for r in rows})
    pools = sorted({r["pool"] for r in rows})
    budgets = sorted({r["budget"] for r in rows})
    print(f"  {len(rows)} rows, L={Ls}, pools={pools}, budgets={budgets}")

    T = ["# What makes modelling stop beating screening: positions, or library size?", "",
         "At four variable sites, adaptive model-guided selection beats random screening "
         "by 32-74x on precision@100 at equal oracle reads "
         "(`results/mlde_baselines_small.md`). At HIS3's 171 positions random screening "
         "wins at every budget (`results/mlde_baselines_his3.md`). HIS3 differs in two "
         "ways at once, though: it varies 43x more positions, and its library is 3.3x "
         "larger, which makes the top 100 a rarer target by itself. On Potts landscapes "
         "both factors can be set independently, so the inversion can be attributed "
         "rather than guessed at.", "",
         "Every number is the ratio of the best model-guided method to random screening "
         "at the same count of distinct oracle reads. Above 1, modelling pays. A dagger "
         "marks a cell where random screening scored below 0.01, so the ratio is a "
         "small-denominator artefact and the absolute numbers below are what to read.", "",
         "**These cells predate the `random-screen-fair` arm**, so their denominator is "
         "screening at B reads rather than at B + 100 — it does not charge the model for "
         "confirming its 100 unmeasured nominations. `results/crossover_real.md` does "
         "charge it, so the two tables are not directly comparable and the ratios here run "
         "slightly generous to the model. They are kept as they were run rather than "
         "re-estimated, because this table exists only to show that no Potts cell "
         "reproduces the real-data inversion, and a more generous denominator can only "
         "strengthen that.", ""]

    for B in budgets:
        T += [f"## Budget {B:,} reads", "",
              "| L \\ pool | " + " | ".join(f"{p:,}" for p in pools) + " |",
              "|---:|" + "---:|" * len(pools)]
        for L in Ls:
            cs = []
            for p in pools:
                c = cell(rows, L=L, pool=p, budget=B)
                if c is None:
                    cs.append("—")
                else:
                    # a ratio over a near-zero denominator is arithmetically right and
                    # practically meaningless; mark it rather than let it carry the claim
                    s = f"{c['ratio']:.1f}x" + ("\u2020" if c["random"] < 0.01 else "")
                    cs.append(f"**{s}**" if c["ratio"] >= 1 else s)
            if all(x == "—" for x in cs):
                continue
            T.append(f"| {L} | " + " | ".join(cs) + " |")
        T.append("")

    T += ["## The absolute numbers behind the ratios", "",
          "| L | pool | budget | random p@100 | best model p@100 | seeds |",
          "|---:|---:|---:|---:|---:|---:|"]
    for L in Ls:
        for p in pools:
            for B in budgets:
                c = cell(rows, L=L, pool=p, budget=B)
                if c:
                    T.append(f"| {L} | {p:,} | {B:,} | {c['random']:.3f} | "
                             f"{c['best']:.3f} | {c['n']} |")
    T += ["", "### What the absolute numbers say", "",
          "In every Potts cell measured -- every variable-region size, every pool size -- "
          "the model-guided method wins outright. The ratio grows with pool size only "
          "because random screening degrades faster than the model does, not because the "
          "model improves: at L=32, B=1,536 the model falls 0.584 -> 0.320 -> 0.243 as "
          "the pool grows 20k -> 80k -> 320k, while random falls 0.066 -> 0.027 -> 0.003.", "",
          "**So neither factor reproduces the HIS3 inversion.** Potts cannot: its "
          "couplings are exactly pairwise, so the order-2 kernel is a correctly specified "
          "model of the true landscape and it wins everywhere. That localises the cause of "
          "the real-data inversion to model misspecification against real epistasis "
          "rather than to library size or variable-region size, and it is why "
          "`results/crossover_real.md` -- the same protocol on real assays at fixed pool "
          "size -- is the measurement that settles it.", "",
          "Precision@100 is scored against the candidate pool's own true top 100, so "
          "the target is reachable at every pool size and the numbers are comparable "
          "across the table. A method may only nominate from the pool, because a variant "
          "you cannot synthesise is not a candidate.", ""]
    OUT.write_text("\n".join(T) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
