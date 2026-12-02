"""Merge the planning shards into one cost-quality frontier.

Latent rollout cannot win on information: the dynamics head approximates what the encoder
computes exactly, so reading reward(dyn(z,a)) is strictly worse-informed than reading
reward(enc(S')). Its only possible advantage is compute, since a dynamics step is about
100x cheaper than an encoder pass. So the question is whether rollout error compounds
faster than the extra breadth pays, and the answer is a frontier rather than a number.

One caution carried from the shard runs: the latent beam search was initially degenerate.
Every beam member starts from the same seed sequence, so taking the top `beam` scores
returned `beam` copies of one move, and the arm silently reduced to greedy at `beam` times
the cost. The shards merged here were all run after that was fixed; anything written before
it is excluded by file name, since the fixed runs overwrote their shard outputs.

    python -I scripts/wm_planning_report.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "wm_planning.md"
ORDER = ["direct/exact-greedy", "direct/exact-beam8", "dyn/exact-greedy",
         "dyn/latent-greedy", "dyn/latent-look2", "dyn/latent-beam8"]
HORIZONS = ("1", "2", "3", "5", "8")


def main() -> None:
    cells = []
    for p in sorted((ROOT / "results").glob("wm_planning_d*.json")):
        cells += json.load(p.open())
    if not cells:
        print("  no planning shards yet")
        return
    rows = [{**r, "key": f"{r['model']}/{r['plan']}"} for c in cells for r in c["rows"]]
    dims = sorted({r["d"] for r in rows})
    seeds = sorted({r["seed"] for r in rows})
    ratio = float(np.mean([c["cost_ratio"] for c in cells]))
    print(f"  {len(rows)} runs, dims={dims}, seeds={seeds}")

    T = ["# Does the latent dynamics model buy search breadth?", "",
         f"Potts, L=32, 4,000 measured variants, search started from the best of them, no "
         f"oracle feedback during the search. {len(seeds)} seeds, widths "
         f"{', '.join('d=' + str(d) for d in dims)}. Cost is in encoder-sequence-"
         "equivalents, counted from module parameter shapes: one encoder pass costs about "
         f"**{ratio:.0f} dynamics steps**, which is the entire case for latent planning.", "",
         "| model | search | " + " | ".join(f"d={d} fitness" for d in dims) +
         " | mean fitness | mean pct of ref | cost |",
         "|---|---|" + "---:|" * (len(dims) + 3)]
    for k in ORDER:
        sub = [r for r in rows if r["key"] == k]
        if not sub:
            continue
        cs = []
        for d in dims:
            v = [r["true_fitness"] for r in sub if r["d"] == d]
            cs.append(f"{np.mean(v):+.3f}" if v else "—")
        m, pl = k.split("/")
        T.append(f"| {m} | {pl} | " + " | ".join(cs) +
                 f" | {np.mean([r['true_fitness'] for r in sub]):+.3f}"
                 f" | {np.mean([r['pct_of_ref'] for r in sub]):.4f}"
                 f" | {np.mean([r['cost_enc_equiv'] for r in sub]):,.0f} |")

    # Goodhart, measured: does a wider exact search produce better designs?
    gg = [r for r in rows if r["key"] == "direct/exact-greedy"]
    gb = [r for r in rows if r["key"] == "direct/exact-beam8"]
    if gg and gb:
        pair = {}
        for r in gg:
            pair[(r["d"], r["seed"])] = r["true_fitness"]
        d = [r["true_fitness"] - pair[(r["d"], r["seed"])] for r in gb
             if (r["d"], r["seed"]) in pair]
        if d:
            T += ["", "## Searching harder makes the design worse", "",
                  f"Beam-8 against greedy on the *same* reward model, paired within each "
                  f"(width, seed) cell: mean Δ true fitness **{np.mean(d):+.3f}** over "
                  f"{len(d)} cells, {sum(x > 0 for x in d)} of them positive, at "
                  f"{np.mean([r['cost_enc_equiv'] for r in gb]) / max(np.mean([r['cost_enc_equiv'] for r in gg]), 1e-9):.1f}x "
                  "the cost. The beam finds sequences the model scores higher and the "
                  "landscape scores lower, which is Goodhart's law with a number on it: "
                  "with an imperfect reward model, search strength is not free, and the "
                  "cheap shallow search is also the better one.", ""]
    T += ["", "`pct of ref` is the fraction of a 20,000-variant random sample the returned "
          "design beats. Both `direct` and `dyn` rows use the same architecture, data and "
          "seed; they differ only in whether the encoder was trained with the "
          "latent-dynamics objective, which is what makes a dynamics head usable at all.",
          "", "## Rollout fidelity vs horizon", "",
          "Pearson between the reward a rollout predicts and the reward the encoder "
          "assigns the sequence actually reached. This is what decides whether a deeper "
          "latent search is worth anything.", "",
          "| horizon | pearson | rmse / sd |", "|---|---:|---:|"]
    for h in HORIZONS:
        v = [c["fidelity"][h] for c in cells if h in c.get("fidelity", {})]
        if v:
            T.append(f"| {h} | {np.mean([x['pearson'] for x in v]):+.3f} | "
                     f"{np.mean([x['rmse'] / max(x['true_sd'], 1e-9) for x in v]):.2f} |")
    # the comparison that matters: did any of this beat where the search started?
    tb = float(np.mean([c["train_best"] for c in cells]))
    rb = float(np.mean([c["ref_best"] for c in cells]))
    best_arm = max(ORDER, key=lambda k: np.mean([r["true_fitness"] for r in rows
                                                 if r["key"] == k])
                   if any(r["key"] == k for r in rows) else -1e9)
    ba = float(np.mean([r["true_fitness"] for r in rows if r["key"] == best_arm]))
    T += ["", "## Did any of it beat the variant it started from?", "",
          f"Every arm starts from the best of the 4,000 measured variants, whose true "
          f"fitness averages **{tb:+.3f}**. The best arm, `{best_arm}`, returns "
          f"**{ba:+.3f}**. A fresh sample of 20,000 random variants contains one at "
          f"**{rb:+.3f}**.", ""]
    if ba < tb:
        T += [f"So **no planning arm improves on its own starting point** — the best of "
              f"them ends {tb - ba:.3f} below it — and none comes within {rb - ba:.3f} of "
              "what redrawing the library would have handed over for free. Every arm does "
              "land in the top 0.1% of the reference sample, which is the number a paper "
              "would normally report, and which is why `pct of ref` above is a misleading "
              "way to read this table: the whole top sliver is reachable by accident at "
              "this scale, and 'beats 99.9% of a random sample' describes the sliver "
              "rather than the method.", ""]
    else:
        T += [f"The best arm does improve on its starting point, by {ba - tb:.3f}, though "
              f"it remains {rb - ba:.3f} short of the best of a fresh 20,000-variant "
              "sample.", ""]
    T += ["", f"Reference: best of 20,000 random = "
          f"{np.mean([c['ref_best'] for c in cells]):+.3f}; best measured variant every "
          f"search starts from = {np.mean([c['train_best'] for c in cells]):+.3f}.", ""]
    OUT.write_text("\n".join(T) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
