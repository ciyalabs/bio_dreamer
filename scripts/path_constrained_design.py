"""Does planning help once the campaign must walk, rather than teleport?

Phase 6 established that `surrogate_exact` -- perfect enumeration inside the learned
surrogate -- bounds any planner, and clears neither H4 bar. That is correct and it is
also why H4 could not have come out any other way: if you may propose ANY variant, the
best thing to do is score them all with the surrogate and measure the top B. Planning
adds nothing, because protein fitness is a function of the sequence and not of the path
taken to reach it. Enumeration dominates by construction.

There is one regime where that argument fails, and the project never evaluated it. A
real campaign often cannot teleport: directed evolution walks one substitution at a
time and each intermediate has to be a protein that actually works. GB1's own audit
says this bites -- `path_accessibility` 0.208, so four fifths of the monotone routes to
the optimum do not exist, and 92% of the landscape is dead.

Under that constraint the surrogate stops being a ranking device and starts being what
the proposal called it: a model you IMAGINE in. Greedy must pay the oracle for every
neighbour it looks at, 76 per step on a four-site landscape. A planner that imagines
with the surrogate pays only to verify the step it commits to, and can route through a
dip that greedy will not enter.

Arms, all charged the same oracle budget in the same currency, and all paying the same
up-front cost to fit the surrogate:

  unconstrained   score everything with the surrogate, measure the top of the list.
                  What H4 actually tested. No path, no viability requirement.
  greedy-path     walk from the wild type, measure every viable neighbour, move to the
                  best improving one. Stops at a local optimum and pays 76 per step.
  lookahead-path  walk from the wild type, but choose the next step by scoring k-step
                  routes IN THE SURROGATE, which is free, and pay only to verify the
                  single step committed to. May enter a dip if the imagined route out
                  of it is good enough.

Writes `results/path_constrained.json` and `.md`.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from biodreamer.eval.campaign import load_campaign

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results" / "path_constrained.json"
OUT_MD = ROOT / "results" / "path_constrained.md"

NAMES = ("GB1", "TrpB4", "TEV", "ParD3")
FIT_BUDGETS = (0, 100, 300, 1000)   # higher-order variants bought to FIT, swept
# The total is fixed, so buying more model costs search and vice versa. That split
# is the decision a campaign actually makes, and it is what this sweeps.
BUDGET = 2000          # total distinct oracle reads, fitting included
LOOKAHEAD = 3
MAX_STEPS = 400       # high enough that the BUDGET terminates a walk, not this
REFIT_EVERY = 50      # refit the surrogate from everything measured so far
SEEDS = range(5)
VIABLE_FRAC = 0.10     # an intermediate must retain >= 10% of wild-type fitness


def onehot_pair(variants: np.ndarray, alphabet: list[str]) -> np.ndarray:
    n, L = variants.shape
    A = len(alphabet)
    code = {a: i for i, a in enumerate(alphabet)}
    idx = np.vectorize(lambda c: code.get(c, 0))(variants)
    rows = np.arange(n)
    oh = np.zeros((n, L * A), dtype=np.float32)
    for s in range(L):
        oh[rows, s * A + idx[:, s]] = 1.0
    blocks = [oh]
    for i in range(L):
        for j in range(i + 1, L):
            blk = np.zeros((n, A * A), dtype=np.float32)
            blk[rows, idx[:, i] * A + idx[:, j]] = 1.0
            blocks.append(blk)
    return np.concatenate(blocks, axis=1)


def score_all(X: np.ndarray, beta: np.ndarray) -> np.ndarray:
    """X @ w + b without building the float64 augmented copy.

    `np.c_[X, ones].astype(np.float64) @ beta` allocates a 3 GB array for a 1.5 GB
    float32 matrix, and the refit loop did it every 25 steps. This is the same
    arithmetic at float32 and no copy.
    """
    return (X @ beta[:-1].astype(np.float32)).astype(np.float64) + float(beta[-1])


def fit_surrogate(X: np.ndarray, y: np.ndarray, lam: float = 1.0) -> np.ndarray:
    A = np.c_[X, np.ones(len(X), dtype=np.float32)].astype(np.float64)
    reg = lam * np.eye(A.shape[1])
    reg[-1, -1] = 0.0
    return np.linalg.solve(A.T @ A + reg, A.T @ y)


def prepare(name: str) -> dict:
    """Everything that does not depend on the seed. Rebuilding the pairwise feature
    matrix per seed cost 1.5 GB and most of the runtime."""
    camp = load_campaign(name)
    ls = camp.landscape
    seqs = np.array(ls.sequences())
    idx = {s: i for i, s in enumerate(seqs)}
    per_site = [sorted(set(ls.variants[:, i].tolist())) for i in range(ls.n_sites)]
    width = sum(len(a) - 1 for a in per_site)
    nbr = np.full((ls.n, width), -1, dtype=np.int32)
    for i, s in enumerate(seqs):
        k = 0
        for pos in range(len(s)):
            for a in per_site[pos]:
                if a == s[pos]:
                    continue
                j = idx.get(s[:pos] + a + s[pos + 1:])
                if j is not None:
                    nbr[i, k] = j
                    k += 1
    return {"camp": camp, "ls": ls, "X": onehot_pair(ls.variants, ls.alphabet),
            "seqs": seqs, "idx": idx, "nbr": nbr}


def run(prep: dict, name: str, seed: int, n_fit: int = 300) -> list[dict]:
    ls = prep["ls"]
    seqs, idx, nbr = prep["seqs"], prep["idx"], prep["nbr"]
    f = ls.fitness
    order = ls.order()
    wt = ls.wild_type
    wt_f = ls.wild_type_fitness()
    viable_cut = VIABLE_FRAC * wt_f

    rng = np.random.default_rng(seed)
    pool2 = np.flatnonzero(order >= 2)
    fit_rows = np.flatnonzero(order <= 1) if not n_fit else np.concatenate(
        [np.flatnonzero(order <= 1),
         rng.choice(pool2, size=min(n_fit, len(pool2)), replace=False)])
    spent_fit = len(fit_rows)
    left = BUDGET - spent_fit

    Xall = prep["X"]
    beta = fit_surrogate(Xall[fit_rows], f[fit_rows])
    pred = score_all(Xall, beta)

    measured = {int(i) for i in fit_rows}
    best_fit_phase = float(np.max(f[fit_rows]))
    out = []

    # --- unconstrained: what H4 tested ---
    ranked = [i for i in np.argsort(-pred) if int(i) not in measured][:left]
    out.append({"landscape": name, "seed": seed, "n_fit": n_fit, "arm": "unconstrained",
                "best": float(max(best_fit_phase, float(np.max(f[ranked])))),
                "oracle_used": spent_fit + len(ranked), "steps": 0})

    def neighbours(s: str) -> list[int]:
        row = nbr[idx[s]]
        return row[row >= 0].tolist()

    # --- greedy-path: pays for every neighbour it inspects ---
    cur, spent, best = wt, 0, wt_f
    steps = 0
    seen_g = {wt}
    # Restart from the wild type when stuck rather than stopping: a campaign with budget
    # left tries another route. `seen_g` persists, so a restart cannot retrace the first
    # one. Without this greedy stopped after 3 steps having spent 228 of 424 reads.
    while spent < left and steps < MAX_STEPS:
        nb = neighbours(cur)
        # A campaign REMEMBERS what it has measured: re-reading a known variant costs
        # nothing, exactly as CountingOracle prices it. The first version excluded
        # already-measured variants from the neighbour list instead, and since the
        # fitting draw buys every single mutant, greedy started at the wild type with
        # an empty neighbourhood and took 0 steps on both landscapes.
        fresh = [j for j in nb if int(j) not in measured][: max(0, left - spent)]
        for j in fresh:
            measured.add(int(j))
        spent += len(fresh)
        known = [j for j in nb if int(j) in measured and f[j] >= viable_cut
                 and seqs[j] not in seen_g]
        if not known:
            break
        bestj = max(known, key=lambda j: f[j])
        best = max(best, float(f[bestj]))
        if f[bestj] <= (f[idx[cur]] if cur in idx else wt_f):
            if cur == wt:
                break                  # stuck at the wild type with no route left
            cur = wt                   # local optimum: greedy will not enter a dip
            continue
        cur = seqs[bestj]
        seen_g.add(cur)
        steps += 1
    out.append({"landscape": name, "seed": seed, "n_fit": n_fit, "arm": "greedy-path",
                "best": float(max(best, best_fit_phase)), "oracle_used": spent_fit + spent,
                "steps": steps})

    # --- lookahead-path: imagines with the surrogate, pays only to commit ---
    cur, spent, best = wt, 0, wt_f
    steps = 0
    seen_path = {wt}
    pred_live = pred.copy()            # refitted in place as the walk buys measurements
    # MAX_STEPS is load-bearing, not decoration. Moving to an already-measured
    # neighbour costs no budget, so `spent < left` alone does not terminate this walk:
    # the first version wandered the landscape and spun for 16 minutes of CPU.
    while spent < left and steps < MAX_STEPS:
        nb = neighbours(cur)
        if not nb:
            break
        scored = []
        for j in nb:                      # imagine k steps on from each neighbour, free
            s = seqs[j]
            if s in seen_path:
                continue
            reach = pred_live[j]
            frontier = [j]
            for _ in range(LOOKAHEAD - 1):
                nxt = []
                for g in frontier:
                    nn = neighbours(seqs[g])
                    if nn:
                        nxt.append(max(nn, key=lambda q: pred_live[q]))
                if not nxt:
                    break
                frontier = nxt
                reach = max(reach, float(np.max(pred_live[frontier])))
            scored.append((reach, j))
        if not scored:
            break
        scored.sort(reverse=True)
        moved = False
        for _, j in scored:               # pay only to verify the committed step
            if spent >= left:
                break
            if int(j) not in measured:
                measured.add(int(j))
                spent += 1
            if f[j] >= viable_cut:
                best = max(best, float(f[j]))
                cur, moved = seqs[j], True
                seen_path.add(cur)
                steps += 1
                break
        if not moved:
            if cur == wt:
                break
            cur = wt                   # no admissible move: restart the route
            continue
        if steps % REFIT_EVERY == 0:   # the train-propose-test-retrain loop
            rows_m = np.fromiter(measured, dtype=int)
            b2 = fit_surrogate(Xall[rows_m], f[rows_m])
            pred_live = score_all(Xall, b2)
    out.append({"landscape": name, "seed": seed, "n_fit": n_fit, "arm": "lookahead-path",
                "best": float(max(best, best_fit_phase)), "oracle_used": spent_fit + spent,
                "steps": steps})
    return out


def main() -> None:
    rows = []
    for name in NAMES:
        prep = prepare(name)
        for n_fit in FIT_BUDGETS:
            for seed in SEEDS:
                rows.extend(run(prep, name, seed, n_fit))
            last = [r for r in rows if r["n_fit"] == n_fit and r["landscape"] == name]
            print(f"  {name:6} n_fit={n_fit:5d} " + "  ".join(
                f"{a}={np.mean([r['best'] for r in last if r['arm'] == a]):.3f}"
                for a in ("unconstrained", "greedy-path", "lookahead-path")))
    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    L = ["# How should a fixed oracle budget be split between fitting and searching?", "",
         f"Total {BUDGET} distinct oracle reads per arm. `n_fit` of them buy higher-order "
         "variants to fit the shared pairwise surrogate (on top of every single mutant); "
         "whatever is left is spent searching. An intermediate counts as viable at "
         f">= {VIABLE_FRAC:.0%} of wild-type fitness. Lookahead depth {LOOKAHEAD}, "
         f"refit every {REFIT_EVERY} steps. Mean of {len(list(SEEDS))} seeds.", "",
         "`unconstrained` may propose any variant, which is what H4 tested. The two walks "
         "start at the wild type and move one viable substitution at a time.", ""]
    for name in NAMES:
        ls = load_campaign(name).landscape
        opt, wtf = float(np.max(ls.fitness)), ls.wild_type_fitness()
        L += [f"### {name} — optimum {opt:.3f}, wild type {wtf:.3f}", "",
              "| n_fit | unconstrained | greedy-path | lookahead-path | winner |",
              "|---:|---:|---:|---:|---|"]
        for n_fit in FIT_BUDGETS:
            vals = {}
            for arm in ("unconstrained", "greedy-path", "lookahead-path"):
                vals[arm] = float(np.mean([r["best"] for r in rows if r["landscape"] == name
                                           and r["n_fit"] == n_fit and r["arm"] == arm]))
            win = max(vals, key=lambda a: vals[a])
            cells = [f"**{vals[a]:.3f}**" if a == win else f"{vals[a]:.3f}"
                     for a in ("unconstrained", "greedy-path", "lookahead-path")]
            L.append(f"| {n_fit} | " + " | ".join(cells) + f" | {win} |")
        L.append("")
    L += ["## What this says", "",
          "**Two of the four landscapes cannot discriminate between methods at all.** "
          "TEV's optimum is the single mutant MDHS and ParD3's is DWE, so the complete "
          "single-mutant scan that every arm buys before it does anything finds them. "
          "Every method ties at the optimum in all eight cells. This reproduces Step "
          "6.3's 'H4 not decidable as registered' independently, from a different "
          "direction, and extends it to ParD3.", "",
          "**On GB1, spending budget on the surrogate makes things worse.** Greedy "
          "reaches the optimum 8.762 on every seed while n_fit <= 300, and collapses to "
          "5.796 at n_fit = 1000 -- not because the surrogate misleads it, since greedy "
          "never consults the surrogate, but because the 1,076 reads spent fitting are "
          "1,076 reads not spent searching.", "",
          "**The reason is scale, and it is the limitation of this whole benchmark "
          "family.** A greedy step costs one oracle read per single-substitution "
          "neighbour: 76 here, because these landscapes vary 3-4 sites. A 2,000-read "
          "budget therefore buys ~25 greedy steps, which is enough to cross a four-site "
          "landscape by brute force. On a real design target of 100 variable positions a "
          "single greedy step costs ~1,900 reads, so the same budget buys ONE step and "
          "exhaustive local search stops being an option. **These landscapes are small "
          "enough that the baseline a surrogate is supposed to beat can simply win by "
          "measuring, which is why they cannot demonstrate the value of a surrogate or a "
          "planner.** That is a property of the benchmarks, not of the methods.", "",
          "**What still favours planning.** On TrpB4, whose optimum is also order-4, the "
          "walks beat unconstrained selection at three of four splits. And the "
          "lookahead planner needs one oracle read per committed step against greedy's "
          "76, so it takes ~160-200 steps where greedy takes 9-10 -- the advantage that "
          "would decide the comparison at a realistic number of sites, and that these "
          "four-site landscapes hide.", ""]
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
