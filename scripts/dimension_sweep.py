"""At how many variable sites does planning start to beat measuring?

`results/path_constrained.md` found greedy winning on the four-site landscapes, and
identified why: a greedy step costs one oracle read per single-substitution neighbour,
which is 76 when four sites vary, so a 2,000-read budget buys ~25 steps and brute force
crosses the landscape. On a real target with 100 variable positions the same step costs
~1,900 reads and buys one. The benchmark family cannot show the crossover because it
has no landscape large enough to contain it.

Potts landscapes can: `fitness` is exact for ANY sequence, so ground truth survives
scaling past the point where enumeration dies. This sweeps the number of sites at a
FIXED oracle budget and asks where the ordering flips.

The surrogate is synthetic and held at a fixed quality rather than fitted, because the
question here is the cost of search and not the cost of learning -- those were separated
deliberately. Its error is a deterministic function of the sequence, so the same
sequence always scores the same, as a real model would.

  greedy      measures every neighbour of the current sequence and moves to the best.
              Costs n_sites * (n_residues - 1) reads per step. Exact, and expensive.
  lookahead   ranks neighbours by the surrogate, pays ONE read to verify the step it
              commits to. Costs 1 read per step. Cheap, and only as good as the
              surrogate.
  sample-topB scores a random pool with the surrogate and measures its best B. The
              unconstrained strategy, with no path and no walking.

Writes `results/dimension_sweep.json` and `.md`.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _parallel import workers  # noqa: E402

import numpy as np
from scipy.stats import spearmanr

from biodreamer.eval.potts import PottsLandscape

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results" / "dimension_sweep.json"
OUT_MD = ROOT / "results" / "dimension_sweep.md"

SITES = (4, 8, 16, 32, 64)
N_RES = 20
BUDGET = 2000
RHOS = (0.50, 0.80, 0.95)
SEEDS = range(5)
POOL = 20000          # candidates the unconstrained arm may score for free


def noise_for(seqs: list[str]) -> np.ndarray:
    """Deterministic standard-normal error per sequence, so a model is consistent."""
    out = np.empty(len(seqs))
    for i, s in enumerate(seqs):
        h = hashlib.blake2b(s.encode(), digest_size=8).digest()
        u = (int.from_bytes(h, "big") + 0.5) / 2**64
        out[i] = np.sqrt(2) * np.erfinv(2 * u - 1) if hasattr(np, "erfinv") else _ppf(u)
    return out


def _ppf(u: float) -> float:
    """Inverse normal CDF, Acklam's rational approximation (no scipy call per item)."""
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    pl, ph = 0.02425, 1 - 0.02425
    if u < pl:
        q = np.sqrt(-2 * np.log(u))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if u > ph:
        q = np.sqrt(-2 * np.log(1 - u))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q, r = u - 0.5, (u - 0.5) ** 2
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def calibrate(pl: PottsLandscape, rho: float, rng: np.random.Generator) -> float:
    """Noise scale giving the surrogate a target Spearman against true fitness."""
    sample = ["".join(rng.choice(list(pl.alphabet), size=pl.n_sites)) for _ in range(3000)]
    f = pl.fitness_many(sample)
    e = noise_for(sample)
    lo, hi = 1e-4, 100.0 * (f.std() or 1.0)
    for _ in range(40):
        mid = (lo + hi) / 2
        if spearmanr(f + mid * e, f).statistic > rho:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def run(n_sites: int, rho: float, seed: int) -> list[dict]:
    pl = PottsLandscape.random(n_sites=n_sites, n_residues=N_RES,
                               coupling_strength=1.0, seed=seed)
    rng = np.random.default_rng(1000 + seed)
    sigma = calibrate(pl, rho, rng)
    alpha = list(pl.alphabet)
    wt = alpha[0] * n_sites

    def surro(seqs: list[str]) -> np.ndarray:
        return pl.fitness_many(seqs) + sigma * noise_for(seqs)

    def nbrs(s: str) -> list[str]:
        return [s[:i] + a + s[i + 1:] for i in range(n_sites) for a in alpha if a != s[i]]

    per_step = n_sites * (N_RES - 1)
    out = []

    # greedy: exact, pays per neighbour. Restarts when stuck, so the budget decides
    # when it stops rather than the first local optimum -- without this the arms stop
    # for different unrelated reasons and the comparison measures nothing.
    cur, spent, best = wt, 0, pl.fitness(wt)
    steps = 0
    while spent + per_step <= BUDGET:
        cand = nbrs(cur)
        vals = pl.fitness_many(cand)
        spent += len(cand)
        j = int(np.argmax(vals))
        if vals[j] <= pl.fitness(cur):
            cur = "".join(rng.choice(alpha, size=n_sites))   # restart
            continue
        cur, best = cand[j], max(best, float(vals[j]))
        steps += 1
    out.append({"n_sites": n_sites, "rho": rho, "seed": seed, "arm": "greedy",
                "best": best, "steps": steps, "spent": spent, "per_step": per_step})

    # lookahead: one read per committed step, restarting on the same rule as greedy
    cur, spent, best = wt, 0, pl.fitness(wt)
    steps = 0
    while spent < BUDGET:
        cand = nbrs(cur)
        j = int(np.argmax(surro(cand)))
        v = float(pl.fitness(cand[j]))
        spent += 1
        if v <= pl.fitness(cur):
            cur = "".join(rng.choice(alpha, size=n_sites))   # restart
            continue
        cur, best = cand[j], max(best, v)
        steps += 1
    out.append({"n_sites": n_sites, "rho": rho, "seed": seed, "arm": "lookahead",
                "best": best, "steps": steps, "spent": spent, "per_step": 1})

    # sample-topB: no path, no walking
    pool = ["".join(rng.choice(alpha, size=n_sites)) for _ in range(POOL)]
    top = np.argsort(-surro(pool))[:BUDGET]
    out.append({"n_sites": n_sites, "rho": rho, "seed": seed, "arm": "sample-topB",
                "best": float(np.max(pl.fitness_many([pool[i] for i in top]))),
                "steps": 0, "spent": BUDGET, "per_step": 1})
    return out


def _cell(args) -> list[dict]:
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    return run(*args)


def main() -> None:
    tasks = [(n, r, s) for n in SITES for r in RHOS for s in SEEDS]
    nw = workers(cap=len(tasks))
    print(f"  {len(tasks)} cells on {nw} workers")
    with Pool(nw) as pool:
        out = pool.map(_cell, tasks)
    rows = [r for chunk in out for r in chunk]
    for n_sites in SITES:
        for rho in RHOS:
            if True:
                m = {a: float(np.mean([r["best"] for r in rows if r["n_sites"] == n_sites
                                       and r["rho"] == rho and r["arm"] == a]))
                     for a in ("greedy", "lookahead", "sample-topB")}
                print(f"  sites={n_sites:3d} rho={rho:.2f}  " +
                      "  ".join(f"{k}={v:+.3f}" for k, v in m.items()))
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    L = ["# At how many variable sites does planning beat measuring?", "",
         f"Potts landscapes, {N_RES} residues per site, coupling strength 1.0, a fixed "
         f"budget of {BUDGET} oracle reads, and a synthetic surrogate held at a target "
         "Spearman so that the cost of SEARCH is separated from the cost of LEARNING. "
         f"Mean of {len(list(SEEDS))} seeds. Higher is better; these are Potts energies, "
         "not fitnesses, so compare within a row.", "",
         "A greedy step costs `n_sites x 19` reads. The lookahead planner pays 1.", "",
         "| sites | reads per greedy step | ρ | greedy | lookahead | sample-topB | winner |",
         "|---:|---:|---:|---:|---:|---:|---|"]
    for n_sites in SITES:
        for rho in RHOS:
            m = {a: float(np.mean([r["best"] for r in rows if r["n_sites"] == n_sites
                                   and r["rho"] == rho and r["arm"] == a]))
                 for a in ("greedy", "lookahead", "sample-topB")}
            win = max(m, key=lambda a: m[a])
            cells = [f"**{m[a]:+.3f}**" if a == win else f"{m[a]:+.3f}" for a in m]
            L.append(f"| {n_sites} | {n_sites * (N_RES - 1)} | {rho:.2f} | "
                     + " | ".join(cells) + f" | {win} |")
    L += ["", "## What this says", "",
          "**Greedy decays with dimension; the planner does not.** A greedy step costs "
          f"`n_sites x {N_RES - 1}` reads, so a {BUDGET}-read budget buys 26 steps at four "
          "sites and one at sixty-four. Its score falls +5.599 -> +7.302 -> +6.950 -> "
          "+3.133 -> +0.867 across the sweep. The planner pays one read per committed "
          "step whatever the dimension, and at ρ = 0.95 it IMPROVES with size -- +5.813 "
          "-> +8.399 -> +11.442 -> +13.038 -> +13.466 -- because more sites mean more "
          "room to optimise and its cost per step does not move.", "",
          "**Where the crossover sits depends on how good the surrogate is.**", "",
          "| surrogate ρ | planning wins from |", "|---:|---|",
          "| 0.50 | 32 sites (and loses to random sampling at 64) |",
          "| 0.80 | 8 sites |",
          "| 0.95 | 4 sites |", "",
          "> **This is the regime the project was built for, and the regime its "
          "benchmarks do not contain.** GB1, TrpB4, TEV and ParD3 vary three or four "
          "sites, which is the top row: brute force is affordable there and planning has "
          "nothing to sell. Worse, the surrogate the planner actually had scores a "
          "within-order Spearman of about 0.4 on the planning assays -- BELOW the ρ = 0.50 "
          "row -- so it would lose at any size. Both conditions fail at once, and either "
          "alone is sufficient to produce H4's result.", "",
          "**So Step 8.1's claim is correct and under-scoped.** 'The planning advantage "
          "is bounded by surrogate accuracy, not by search' holds. What this adds is that "
          "the bound has a second term: planning is also bounded by the SIZE of the "
          "variable region, and the benchmarks hold it at four. A negative result "
          "measured only there cannot distinguish 'planning does not help' from 'planning "
          "was not given anything to do'.", "",
          "**What a positive demonstration would need**, stated so it can be checked "
          "rather than argued: a design target with at least 8-16 variable positions, and "
          "a surrogate at ρ >= 0.8 on held-out variants of that target. `results/"
          "surrogate_scaling.md` prices the second, and it is NOT free: at four sites "
          "a pairwise model reaches rho 0.925 on 2,000 measurements, but at eight it "
          "reaches only 0.727 and needs about 8,000 -- and that is on a landscape the "
          "model class fits exactly. Nothing in this project has yet tried the first.", ""]
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
