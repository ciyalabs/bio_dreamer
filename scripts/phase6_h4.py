"""Step 6.3 -- H4, the project's central claim, priced in one currency.

H4 says multi-step planning beats the strongest baseline per oracle call: a margin
of > 0.10 on optimum hit rate and > 0.05 on best fitness at B = 100 on TEV, with
`correlation_with_additive <= 0.95` and `margin_on_negative_controls <= 0.05` able to
falsify it regardless of absolute performance.

Everything here is fixed in advance and nothing is chosen after seeing a result:

  the surrogate     `gp_structure_kernel` from Step 2.4 -- Kermut eq. 4 with the
                    ProteinMPNN site kernel -- fitted on the complete single-mutant
                    scan, which is the registered allocation
  the planner       `MCTSPlanner`'s frozen Phase 5 defaults, c_puct = 0.25 and
                    rollout_depth = 0, which may not be re-tuned here
  the budget        B counts EVERY distinct oracle read with no exemptions, the
                    decision that discharged Step 6.3's blocking requirement. So a
                    campaign spends 1 + 19*n_sites before it proposes anything, and
                    every baseline pays the same
  the seeds         20, against a registered minimum of 5, because a hit rate over
                    5 runs moves in steps of 0.20 against a threshold of 0.10

Two planners are reported, and the pair is the point. `surrogate_exact` takes the
exact top of the surrogate by enumeration: on a four-site landscape the model is free
and the space is 160,000 sequences, so this is the best any planner could do inside
this surrogate, and it is a CEILING rather than a method. `mcts_*` is the registered
planner at two model-query budgets. If the two agree, search is not the constraint
and H4's outcome is a statement about the world model.

Run:  .venv/bin/python -I scripts/phase6_h4.py
Out:  results/phase6_h4.json
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gp_reward import (  # noqa: E402
    assay_vocabulary,
    fit,
    load_site_data,
    pair_distances,
    score_from_matrix,
)

from biodreamer.eval.baselines import (  # noqa: E402
    AdditiveNull,
    BudgetExhausted,
    CountingOracle,
    GreedyWalk,
    RandomSearch,
    StackTopK,
)
from biodreamer.eval.campaign import PRIOR_REGISTERED, PRIOR_SUBSTITUTE, load_campaign  # noqa: E402
from biodreamer.eval.landscape import Landscape  # noqa: E402
from biodreamer.planning.mcts import MCTSPlanner  # noqa: E402

OUT = Path("results/phase6_h4.json")
MPNN = Path("data/processed/mpnn_matrix.npz")

PRIMARY = "TEV"
SECONDARY = ["TrpB4", "GB1"]
NEGATIVE_CONTROLS = ["ParD3"]
LANDSCAPES = [PRIMARY, *SECONDARY, *NEGATIVE_CONTROLS]

BUDGETS = [30, 100, 300, 1000]
SEEDS = list(range(20))
MODEL_BUDGETS = [2_000, 20_000]
STEPS, LR, GP_SEED, CHUNK = 300, 0.05, 0, 20_000

H4_FITNESS_MARGIN = 0.05
H4_HIT_MARGIN = 0.10
H4_MAX_ADDITIVE_CORR = 0.95
H4_MAX_CONTROL_MARGIN = 0.05

BASELINES = ["random", "additive_null", "stack_topk", "greedy5"]
PLANNERS = ["surrogate_exact", *(f"mcts_{q}" for q in MODEL_BUDGETS)]


def _struct_scores(camp, mpnn: np.ndarray) -> np.ndarray:
    """ProteinMPNN score per feature row, with the wild type handled explicitly.

    A wild type's substitution string is empty, and the shared `parse_subs` indexes
    into each token without checking -- so scoring it raises IndexError. Its score
    is 0 by definition (the summed log-odds of no substitutions), so it is set
    rather than parsed. This only shows up on ParD3, where the wild type has a
    feature row; GB1's does not, because ProteinGym stores only mutants.
    """
    out = np.zeros(len(camp.mutant))
    nonempty = np.array([bool(str(m)) for m in camp.mutant])
    if nonempty.any():
        out[nonempty] = score_from_matrix(
            camp.mutant[nonempty], mpnn, camp.parent
        )
    return out


def fit_surrogate(camp) -> tuple[np.ndarray, np.ndarray, str, np.ndarray]:
    """(prediction, posterior sd, which prior was used, train feature rows).

    One fit per landscape, reused across every seed and budget: with the training
    set fixed to the complete scan, the surrogate is deterministic and refitting it
    per seed would only add optimiser noise.
    """
    prior = PRIOR_REGISTERED if PRIOR_REGISTERED in camp.priors else PRIOR_SUBSTITUTE
    f0_all = camp.priors[prior]
    ls, rows = camp.landscape, camp.feat_rows
    y = ls.fitness[rows]
    tr = camp.training_rows()
    te = np.arange(len(rows))

    site = load_site_data(camp.mpnn_key)
    with np.load(MPNN) as m:
        struct = _struct_scores(camp, m[camp.mpnn_key])

    emb = camp.emb.astype(np.float64)
    mu, sd = emb[tr].mean(0), emb[tr].std(0) + 1e-8
    xtr = torch.tensor((emb[tr] - mu) / sd)
    ytr = y[tr]
    yt = torch.tensor((ytr - ytr.mean()) / (ytr.std() + 1e-12))
    f0m, f0s = f0_all[tr].mean(), f0_all[tr].std() + 1e-12
    stm, sts = struct[tr].mean(), struct[tr].std() + 1e-12

    def f0_block(idx):
        return torch.stack([
            torch.tensor((f0_all[idx] - f0m) / f0s),
            torch.tensor((struct[idx] - stm) / sts),
        ], dim=1)

    S_tr, S_te, keys, train_cols = assay_vocabulary(camp.mutant[tr], camp.mutant[te])
    train_keys = [keys[i] for i in train_cols]
    dists_cross = [torch.tensor(d) for d in pair_distances(keys, train_keys, site)]
    dists_tr = [d[train_cols] for d in dists_cross]
    str_tr = torch.tensor(S_tr[:, train_cols].toarray())

    gp = fit(xtr, yt, f0_block(tr), True, STEPS, LR, GP_SEED,
             str_tr=str_tr, dists_tr=dists_tr)

    def chunks():
        for s0 in range(0, len(te), CHUNK):
            blk = te[s0 : s0 + CHUNK]
            yield (torch.tensor((emb[blk] - mu) / sd), f0_block(blk),
                   S_te[s0 : s0 + CHUNK])

    p_s, v_s = gp.predict(xtr, yt, f0_block(tr), chunks(), with_var=True,
                          str_tr=str_tr, dists_tr=dists_tr, dists_cross=dists_cross)
    scale = ytr.std() + 1e-12
    return p_s * scale + ytr.mean(), np.sqrt(np.maximum(v_s, 0.0)) * scale, prior, tr


def buy_the_scan(ls: Landscape, oracle) -> None:
    """Read the wild type and every single mutant. What the registered allocation costs."""
    oracle(ls.wild_type)
    for i in range(ls.n_sites):
        for a in ls.alphabet:
            if a != ls.wild_type[i]:
                cand = ls.wild_type[:i] + a + ls.wild_type[i + 1 :]
                if cand in ls.index():
                    oracle(cand)


def planner_order(method: str, camp, pred: np.ndarray, seed: int,
                  cache: dict) -> list[str]:
    """A planner's ranked candidate list, which does NOT depend on the true budget.

    In the surrogate economy the planner searches inside the model and the true
    oracle is spent only on verifying the front of its ranking, so the same ranking
    serves every B. Recomputing it per budget was four times the work for an
    identical answer -- and with a 20,000-iteration MCTS at 20 seeds on four
    landscapes, four times the work is hours.
    """
    key = (method, seed)
    if key in cache:
        return cache[key]
    ls, rows = camp.landscape, camp.feat_rows
    seqs = ls.sequences()
    if method == "surrogate_exact":
        order = [seqs[rows[i]] for i in np.argsort(pred)[::-1]]
    else:
        q = int(method.split("_")[1])
        surr = Landscape(f"{ls.name}:surrogate", ls.variants[rows], pred, ls.wild_type)
        order = MCTSPlanner(seed=seed).propose(surr, q, CountingOracle(surr, budget=q))
    cache[key] = order
    return order


def run_method(method: str, camp, pred: np.ndarray, B: int, seed: int,
               cache: dict | None = None) -> dict:
    """One method at one budget and seed, every true read counted by one oracle."""
    ls, rows = camp.landscape, camp.feat_rows
    oracle = CountingOracle(ls, budget=B)
    try:
        if method == "wild_type":
            oracle(ls.wild_type)
        elif method == "random":
            for s in RandomSearch(seed=seed).propose(ls, B):
                oracle(s)
        elif method == "additive_null":
            buy_the_scan(ls, oracle)
            for s in AdditiveNull().fit_on_singles(ls).propose(ls, 10**9):
                oracle(s)
        elif method == "stack_topk":
            StackTopK(k=ls.n_sites).propose(ls, 10**9, oracle)
        elif method == "greedy5":
            GreedyWalk(max_steps=20, restarts=5, seed=seed).propose(ls, 10**9, oracle)
        elif method in PLANNERS:
            buy_the_scan(ls, oracle)
            order = planner_order(method, camp, pred, seed,
                                  cache if cache is not None else {})
            for s in order:
                oracle(s)       # raises BudgetExhausted once B is spent
        else:
            raise ValueError(method)
    except BudgetExhausted:
        pass

    wt = ls.wild_type_fitness()
    _, opt = ls.global_optimum()
    _, best = oracle.best()
    return {
        "best_true_fitness": float(best),
        "gain_fraction": float((best - wt) / (opt - wt)),
        "hit_optimum": float(abs(best - opt) < 1e-9),
        "distinct_reads": int(oracle.distinct),
    }


def measure(name: str) -> dict:
    camp = load_campaign(name)
    ls, rows = camp.landscape, camp.feat_rows
    t0 = time.time()
    pred, sd_post, prior, tr = fit_surrogate(camp)
    y = ls.fitness[rows]
    wt_fit = ls.wild_type_fitness()
    opt_seq, opt_fit = ls.global_optimum()
    rho_truth = float(spearmanr(pred, y).statistic)

    # the falsification clause: how much of the surrogate IS the additive null
    o = CountingOracle(ls)
    buy_the_scan(ls, o)
    add = AdditiveNull().fit_on_singles(ls)
    # `Landscape.sequences()` is not cached, so `ls.sequences()[r]` inside a
    # comprehension rebuilds the whole list once per row -- O(n^2), about 6e9
    # operations on TEV, which is why the first H4 launch produced no output at all.
    all_seqs = np.array(ls.sequences())
    add_pred = add.predict(all_seqs[rows].tolist())
    rho_add = float(spearmanr(pred, add_pred).statistic)

    # Can either margin be measured here at all? If the best single mutant IS the
    # global optimum then the mandatory scan finds it by construction, every method
    # reaches gain 1.0 and hit 1.0, and both margins are identically 0.00 -- not
    # failed, unmeasurable. Registered in PREREGISTRATION.md before this was run;
    # it is true of depth-filtered TEV, the registered primary, and of ParD3.
    order = ls.order()
    best_single = float(ls.fitness[order == 1].max())
    scan_finds_optimum = bool(abs(best_single - opt_fit) < 1e-9)

    print(f"\n=== {name} ===  prior {prior}, {len(tr)} training labels, "
          f"surrogate rho vs truth {rho_truth:+.3f}, vs additive null {rho_add:+.3f} "
          f"({time.time() - t0:.0f}s)")
    if scan_finds_optimum:
        print(f"  !! the optimum {opt_seq} is a SINGLE MUTANT at {opt_fit:.4f}, which "
              "the mandatory scan buys. Both H4 margins are 0.00 by construction here "
              "-- UNMEASURABLE, not failed.")

    rowsout = {}
    cache: dict = {}        # planner rankings, shared across budgets
    for B in BUDGETS:
        per = {}
        for m in ["wild_type", *BASELINES, *PLANNERS]:
            runs = [run_method(m, camp, pred, B, s, cache) for s in SEEDS]
            per[m] = {
                k: float(np.mean([r[k] for r in runs]))
                for k in ("gain_fraction", "hit_optimum", "distinct_reads")
            } | {
                "gain_sd": float(np.std([r["gain_fraction"] for r in runs])),
                "hit_sd": float(np.std([r["hit_optimum"] for r in runs])),
            }
        best_gain = max(per[b]["gain_fraction"] for b in BASELINES)
        best_hit = max(per[b]["hit_optimum"] for b in BASELINES)
        strongest = max(BASELINES, key=lambda b: per[b]["gain_fraction"])
        for p in PLANNERS:
            per[p]["fitness_margin"] = per[p]["gain_fraction"] - best_gain
            per[p]["hit_margin"] = per[p]["hit_optimum"] - best_hit
        per["_best_baseline"] = {"gain_fraction": best_gain, "hit_optimum": best_hit,
                                 "strongest_by_gain": strongest}
        rowsout[B] = per
        print(f"  B={B:>4d}  best baseline gain {best_gain:.3f} hit {best_hit:.2f} "
              f"({strongest})")
        for m in ["wild_type", *BASELINES, *PLANNERS]:
            v = per[m]
            extra = (f"  margins {v['fitness_margin']:+.3f}/{v['hit_margin']:+.3f}"
                     if m in PLANNERS else "")
            print(f"     {m:16s} reads {v['distinct_reads']:7.1f}  gain "
                  f"{v['gain_fraction']:.3f}+-{v['gain_sd']:.3f}  hit "
                  f"{v['hit_optimum']:.2f}+-{v['hit_sd']:.2f}{extra}")
    return {
        "landscape": name,
        "role": ("primary" if name == PRIMARY else
                 "negative_control" if name in NEGATIVE_CONTROLS else "secondary"),
        "prior": prior,
        "n_training_labels": int(len(tr)),
        "surrogate_spearman_vs_truth": rho_truth,
        "correlation_with_additive": rho_add,
        "n_variants": ls.n,
        "n_featured": len(rows),
        "optimum": opt_seq,
        "optimum_fitness": opt_fit,
        "optimum_order": int(order[int(np.argmax(ls.fitness))]),
        "best_single_mutant": best_single,
        "scan_finds_optimum": scan_finds_optimum,
        "margins_measurable": not scan_finds_optimum,
        "budgets": rowsout,
    }


def verdict(results: list[dict]) -> dict:
    """H4 against the registered thresholds, read on the primary at B = 100."""
    by = {r["landscape"]: r for r in results if "skipped" not in r}
    out: dict = {"readable": PRIMARY in by}
    if PRIMARY not in by:
        out["why_not"] = f"{PRIMARY} has no features; see results['landscapes']"
        return out
    prim = by[PRIMARY]
    if not prim["margins_measurable"]:
        # The registered primary cannot express either decisive condition: its
        # optimum is a single mutant, so the scan every method pays for finds it.
        out.update({
            "H4": "NOT DECIDABLE AS REGISTERED",
            "why": (
                f"{PRIMARY}'s optimum {prim['optimum']} is a single mutant at "
                f"{prim['optimum_fitness']:.4f}; the mandatory single-mutant scan "
                "finds it, so both decisive margins are identically 0.00 for every "
                "method. Not failed -- unmeasurable. See PREREGISTRATION.md."
            ),
            "measurable_landscapes": [
                r["landscape"] for r in by.values() if r["margins_measurable"]
            ],
            "secondary_evidence": {
                r["landscape"]: {
                    m: {"fitness_margin": r["budgets"][100][m]["fitness_margin"],
                        "hit_margin": r["budgets"][100][m]["hit_margin"]}
                    for m in PLANNERS
                }
                for r in by.values()
                if r["margins_measurable"] and 100 in r["budgets"]
            },
            "correlation_with_additive": max(
                r["correlation_with_additive"] for r in by.values()
            ),
        })
        return out
    p = prim["budgets"][100]
    # the registered planner, not the enumeration ceiling
    reg = max((f"mcts_{q}" for q in MODEL_BUDGETS),
              key=lambda m: p[m]["gain_fraction"])
    corr = max(r["correlation_with_additive"] for r in by.values())
    ctrl = [by[c] for c in NEGATIVE_CONTROLS if c in by]
    ctrl_margin = (
        max(max(c["budgets"][100][m]["fitness_margin"] for m in PLANNERS) for c in ctrl)
        if ctrl else None
    )
    cond = {
        "optimum_hit_rate_margin_over_best_baseline": (
            p[reg]["hit_margin"], ">", H4_HIT_MARGIN),
        "best_fitness_margin_over_best_baseline": (
            p[reg]["fitness_margin"], ">", H4_FITNESS_MARGIN),
        "correlation_with_additive": (corr, "<=", H4_MAX_ADDITIVE_CORR),
        "n_seeds": (len(SEEDS), ">=", 5),
    }
    if ctrl_margin is not None:
        cond["margin_on_negative_controls"] = (
            ctrl_margin, "<=", H4_MAX_CONTROL_MARGIN)
    checks = {}
    for k, (v, op, thr) in cond.items():
        ok = v > thr if op == ">" else v <= thr if op == "<=" else v >= thr
        checks[k] = {"observed": v, "op": op, "threshold": thr, "pass": bool(ok)}
    out.update({
        "read_on": {"landscape": PRIMARY, "budget": 100, "planner": reg},
        "conditions": checks,
        "H4": "PASS" if all(c["pass"] for c in checks.values()) else "FAIL",
        "negative_controls_measured": [c["landscape"] for c in ctrl],
    })
    return out


def main() -> int:
    results = []
    for n in LANDSCAPES:
        try:
            results.append(measure(n))
        except (FileNotFoundError, KeyError, ValueError) as e:
            print(f"\n=== {n} === SKIPPED: {e}")
            results.append({"landscape": n, "skipped": str(e)})
    v = verdict(results)
    print("\n==== H4 ====")
    if not v["readable"]:
        print(f"  NOT READABLE: {v['why_not']}")
    elif v.get("H4") == "NOT DECIDABLE AS REGISTERED":
        print(f"  verdict: {v['H4']}")
        print(f"  {v['why']}")
        print(f"  margins ARE measurable on: {v['measurable_landscapes']}")
        for ln, ms in v["secondary_evidence"].items():
            for m, mm in ms.items():
                print(f"     {ln:8s} {m:16s} fitness {mm['fitness_margin']:+.3f} "
                      f"(bar >0.05)   hit {mm['hit_margin']:+.3f} (bar >0.10)")
        print(f"  correlation_with_additive (max) {v['correlation_with_additive']:+.4f} "
              f"(bar <=0.95)")
    else:
        for k, c in v["conditions"].items():
            print(f"  {'PASS' if c['pass'] else 'FAIL'}  {k} {c['op']} "
                  f"{c['threshold']}   observed {c['observed']:+.4f}"
                  if isinstance(c["observed"], float)
                  else f"  {'PASS' if c['pass'] else 'FAIL'}  {k} {c['op']} "
                       f"{c['threshold']}   observed {c['observed']}")
        print(f"  verdict: {v['H4']}  (read on {v['read_on']})")
        if not v["negative_controls_measured"]:
            print("  WARNING: no negative control measured; the falsification "
                  "condition margin_on_negative_controls was NOT tested")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "config": {
            "budgets": BUDGETS, "seeds": SEEDS, "model_budgets": MODEL_BUDGETS,
            "surrogate": "gp_structure_kernel, fitted on the complete single-mutant scan",
            "planner": "MCTSPlanner frozen Phase 5 defaults (c_puct 0.25, rollout 0)",
            "budget_rule": "B counts every distinct oracle read, no exemptions",
        },
        "landscapes": results,
        "verdict": v,
    }, indent=2))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
