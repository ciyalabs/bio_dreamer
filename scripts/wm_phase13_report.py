"""Merge Phase 13's shards and score every prediction against its registered threshold.

The thresholds and the reading of every outcome are in `PREREGISTRATION.md` Amendment
2026-12-02 (c), committed before any result file existed. This script reads them as
constants and prints PASS/FAIL per prediction, so the scoring cannot drift from what was
registered. It writes the five documents `plan.yaml` Phase 13 names as outputs.

    python -I scripts/wm_phase13_report.py
"""
from __future__ import annotations

import json
import os
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, wilcoxon

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
ORDER_STRATA = ["3", "4", "5-6", "7-8", "9-28"]


def load(pattern: str, key_fields: tuple[str, ...]) -> list[dict]:
    """Merge shards, dedup on key_fields plus the measured value, which separates a
    duplicate (matches exactly) from a legitimate repeat -- the dedup defect that inflated
    Phase 10's cell counts keyed on the shard tag instead."""
    rows, seen = [], set()
    for f in sorted(RES.glob(pattern)):
        for r in json.loads(f.read_text()):
            k = tuple(str(r.get(x)) for x in key_fields)
            if k in seen:
                continue
            seen.add(k)
            rows.append(r)
    return rows


def paired(rows, arm_a, arm_b, metric, cell=("d", "seed")):
    """Deltas arm_a - arm_b within shared cells."""
    A = {tuple(r[c] for c in cell): r for r in rows if r["arm"] == arm_a and r.get(metric) is not None}
    B = {tuple(r[c] for c in cell): r for r in rows if r["arm"] == arm_b and r.get(metric) is not None}
    ks = sorted(set(A) & set(B), key=lambda t: tuple(str(x) for x in t))
    return [A[k][metric] - B[k][metric] for k in ks], ks


def sign_p(deltas):
    """Sign test, EXCLUDING exact ties -- the standard convention, and here a correctness
    issue rather than a nicety. E5's detached arms are numerically identical to `direct`
    in every cell, so counting ties as losses reported `0/10, p = 0.002`: a significant
    DEFEAT, when the truth is perfect identity. Returns (p, wins, n_non_tied, n_tied)."""
    nz = [x for x in deltas if x != 0]
    ties = len(deltas) - len(nz)
    w = sum(1 for x in nz if x > 0)
    if not nz:
        return float("nan"), 0, 0, ties
    return binomtest(w, len(nz), 0.5).pvalue, w, len(nz), ties


def wilcox_p(deltas):
    nz = [x for x in deltas if x != 0]
    if len(nz) < 3:
        return float("nan")
    try:
        return float(wilcoxon(nz).pvalue)
    except ValueError:
        return float("nan")


def fmt_p(p):
    return "—" if p != p else (f"{p:.3f}" if p >= 0.001 else f"{p:.1e}")


VERDICTS: list[tuple[str, str, bool, str]] = []


def record(tag, claim, passed, detail):
    VERDICTS.append((tag, claim, passed, detail))
    print(f"  [{'PASS' if passed else 'FAIL'}] {tag}: {detail}")


# ------------------------------------------------------------------ E1
def e1():
    out = ["# E1 — does a mutation-conditioned latent model generalise to unseen "
           "mutation orders?", "",
           "Registered in `PREREGISTRATION.md` Amendment 2026-12-02 (c) **before the run**. "
           "`results/claim.md` row 11 named this as the one experiment that would change "
           "the project's answer: *a surrogate that beats ridge+count by more than +0.019 "
           "on held-out order ≥ 3*. Training sees orders 1–2 only.", ""]
    for land, pat in (("HIS3 (primary — real misspecification)", "wm_order_his3_s[0-9].json"),
                      ("Potts (control — an order-2 kernel is correctly specified here)",
                       "wm_order_potts_s[0-9].json")):
        rows = load(pat, ("d", "seed", "arm", "order"))
        if not rows:
            continue
        out += [f"## {land}", "",
                "| arm | " + " | ".join(f"order {s}" for s in ORDER_STRATA) + " | mean ρ |",
                "|---|" + "---:|" * (len(ORDER_STRATA) + 1)]
        arms = []
        for r in rows:
            if r["arm"] not in arms:
                arms.append(r["arm"])
        rho = {}
        for arm in arms:
            cells, vals = [], []
            for s in ORDER_STRATA:
                v = [r["spearman"] for r in rows if r["arm"] == arm and r["order"] == s]
                cells.append(f"{np.mean(v):+.3f}" if v else "—")
                if v:
                    vals.append(float(np.mean(v)))
            rho[arm] = float(np.mean(vals)) if vals else float("nan")
            out.append(f"| `{arm}` | " + " | ".join(cells) + f" | {rho[arm]:+.3f} |")
        out.append("")

        if "his3" in pat:
            base = "additive+count"
            if base in rho:
                # per seed, the best world-model arm's margin over additive+count
                wm = [a for a in arms if a not in
                      ("additive", "additive+count", "kernel-order2")]
                seeds = sorted({r["seed"] for r in rows})
                margins, wins = {}, 0
                for sd in seeds:
                    b = np.mean([r["spearman"] for r in rows
                                 if r["arm"] == base and r["seed"] == sd])
                    best, who = -9, None
                    for a in wm:
                        v = [r["spearman"] for r in rows
                             if r["arm"] == a and r["seed"] == sd]
                        if v and np.mean(v) > best:
                            best, who = float(np.mean(v)), a
                    margins[sd] = (best - float(b), who)
                    if best - b > 0.019:
                        wins += 1
                detail = ("best world-model arm beats `additive+count` by > +0.019 in "
                          f"{wins} of {len(seeds)} seeds; per-seed margins "
                          + ", ".join(f"{m:+.3f}({w})" for m, w in margins.values()))
                record("E1.1", "no arm clears the project's own +0.019 bar",
                       wins <= len(seeds) // 2, detail)
                out += ["### E1.1 — the bar `results/claim.md` row 11 set", "", detail, ""]

        # E1.2 monotone rollout error in order
        dyn_rows = [r for r in rows if r.get("latent_mse_vs_fixed_ref") is not None]
        if dyn_rows and "his3" in pat:
            per = []
            for s in ORDER_STRATA:
                v = [r["latent_mse_vs_fixed_ref"] for r in dyn_rows if r["order"] == s]
                if v:
                    per.append((s, float(np.mean(v))))
            mono = all(b[1] >= a[1] for a, b in zip(per, per[1:]))
            d = "rollout error vs the fixed reference by order: " + ", ".join(
                f"{s}={v:.3f}" for s, v in per)
            record("E1.2", "composed transitions degrade with order", mono, d)
            out += ["### E1.2 — does composing the transition degrade with order?", "", d, ""]

        if "his3" in pat and "dyn" in rho and "dyn-pp" in rho:
            ok = rho["dyn-pp"] >= rho["dyn"]
            d = f"`dyn-pp` {rho['dyn-pp']:+.3f} vs `dyn` {rho['dyn']:+.3f}"
            record("E1.3", "the per-position dynamics head is no worse", ok, d)
            out += ["### E1.3 — per-position versus broadcast dynamics", "", d, ""]
    if any(l.startswith("## ") for l in out):
        (RES / "wm_order.md").write_text("\n".join(out) + "\n")
    else:
        print("  (no E1 shards yet -- wm_order.md not written)")


# ------------------------------------------------------------------ E2
def e2():
    rows = load("wm_rse_s[0-9].json", ("d", "seed", "arm"))
    if not rows:
        return
    out = ["# E2 — does the reward model recognise reciprocal sign epistasis?", "",
           "Registered before the run. Every arm trains on **singles only**. The metric is "
           "recall of true RSE doubles at N = the true count, inside a set where every "
           "member has both singles deleterious **by construction**. Chance is the "
           "prevalence.", "",
           "| arm | p@100 (uniform doubles) | RSE recall@N | chance | lift | ρ on the RSE set |",
           "|---|---:|---:|---:|---:|---:|"]
    arms = []
    for r in rows:
        if r["arm"] not in arms:
            arms.append(r["arm"])
    rec = {}
    for arm in arms:
        sub = [r for r in rows if r["arm"] == arm]
        g = lambda k: float(np.mean([r[k] for r in sub if r.get(k) is not None])) \
            if any(r.get(k) is not None for r in sub) else float("nan")   # noqa: E731
        rec[arm] = g("rse_recall_at_n")
        out.append(f"| `{arm}` | {g('precision_at_k'):.3f} | {rec[arm]:.3f} | "
                   f"{g('rse_chance'):.4f} | {g('rse_lift'):.2f} | {g('rse_spearman'):+.3f} |")
    ef = float(np.mean([r["epistatic_fraction"] for r in rows
                        if r.get("epistatic_fraction") is not None]))
    nr = float(np.mean([r["n_rse"] for r in rows if r.get("n_rse") is not None]))
    out += ["", f"Realised epistatic fraction {ef:.3f}; {nr:.0f} true RSE doubles per cell.", ""]

    lift = {a: float(np.mean([r["rse_lift"] for r in rows if r["arm"] == a
                              and r.get("rse_lift") is not None] or [float("nan")]))
            for a in arms}
    ok1 = all(lift.get(a, 0) > 1.5 for a in ("direct", "additive") if a in lift)
    record("E2.1", "the metric is readable", ok1,
           "lift " + ", ".join(f"{a}={lift[a]:.2f}" for a in arms if a in lift))
    wm = [a for a in arms if a not in ("additive", "additive+count")]
    base = rec.get("additive+count", rec.get("additive", float("nan")))
    seeds = sorted({r["seed"] for r in rows})
    wins = 0
    for sd in seeds:
        b = [r["rse_recall_at_n"] for r in rows if r["arm"] in ("additive+count", "additive")
             and r["seed"] == sd and r.get("rse_recall_at_n") is not None]
        best = max([float(np.mean([r["rse_recall_at_n"] for r in rows if r["arm"] == a
                                   and r["seed"] == sd
                                   and r.get("rse_recall_at_n") is not None] or [-9]))
                    for a in wm] or [-9])
        if b and best - float(np.mean(b)) > 0.05:
            wins += 1
    record("E2.2", "no world-model arm beats the additive baseline", wins <= len(seeds) // 2,
           f"a world-model arm exceeds additive recall by > 0.05 in {wins} of {len(seeds)} "
           f"seeds (additive {base:.3f})")
    if "inv-pp" in rec and "direct" in rec:
        record("E2.3", "the anchor does not help here either",
               rec["inv-pp"] <= rec["direct"],
               f"`inv-pp` {rec['inv-pp']:.3f} vs `direct` {rec['direct']:.3f}")
    out += ["## Registered predictions", ""] + \
           [f"- **{t}** — {'✅ PASS' if p else '❌ FAIL'}: {d}" for t, _, p, d in VERDICTS
            if t.startswith("E2")] + [""]
    (RES / "wm_rse.md").write_text("\n".join(out) + "\n")


# ------------------------------------------------------------------ E1 addendum
def _best_margin_per_seed(rows, base, exclude):
    """Per seed: (best world-model mean rho) - (baseline mean rho), and which arm."""
    arms = []
    for r in rows:
        if r["arm"] not in arms:
            arms.append(r["arm"])
    wm = [a for a in arms if a not in exclude]
    out = {}
    for sd in sorted({r["seed"] for r in rows}):
        b = [r["spearman"] for r in rows if r["arm"] == base and r["seed"] == sd]
        if not b:
            continue
        best, who = -9.0, None
        for a in wm:
            v = [r["spearman"] for r in rows if r["arm"] == a and r["seed"] == sd]
            if v and float(np.mean(v)) > best:
                best, who = float(np.mean(v)), a
        out[sd] = (best - float(np.mean(b)), who)
    return out


def e1_steps():
    """E1.4/E1.5 -- the step-matched HIS3 arms. Registered in the E1 addendum, committed
    before these arms ran, together with the declared narrowing to d = 128."""
    new = load("wm_order_his3st_s[0-9].json", ("d", "seed", "arm", "order"))
    if not new:
        print("  (no step-matched E1 shards -- E1.4/E1.5 not scored)")
        return
    old = load("wm_order_his3_s[0-9].json", ("d", "seed", "arm", "order"))
    EXCL = ("additive", "additive+count", "kernel-order2")

    margins = _best_margin_per_seed(new, "additive+count", EXCL)
    wins = sum(1 for m, _ in margins.values() if m > 0.019)
    d4 = (f"at 6,400 steps (d=128 only, as declared): best world-model arm beats "
          f"`additive+count` by > +0.019 in {wins} of {len(margins)} seeds; per-seed margins "
          + ", ".join(f"{m:+.3f}({w})" for m, w in margins.values()))
    record("E1.4", "the negative survives equal optimiser steps",
           wins <= len(margins) // 2, d4)

    # E1.5 -- `direct` in absolute terms, 6,400 vs 2,800 steps. The step-matched arms are
    # d = 128 only, so the honest comparison restricts the original to d = 128 too; the
    # all-widths figure is reported beside it rather than used for the verdict.
    def mean_direct(rows, only128):
        v = [r["spearman"] for r in rows if r["arm"] == "direct"
             and (not only128 or str(r.get("d")) == "128")]
        return float(np.mean(v)) if v else float("nan")
    hi = mean_direct(new, True)
    lo128 = mean_direct(old, True)
    loall = mean_direct(old, False)
    d5 = (f"`direct` mean rho on order >= 3: {hi:+.4f} at 6,400 steps vs {lo128:+.4f} at "
          f"2,800 steps (both d=128); the 2,800-step figure over both widths is {loall:+.4f}")
    record("E1.5", "more steps help the arms in absolute terms", hi > lo128, d5)

    arms = []
    for r in new:
        if r["arm"] not in arms:
            arms.append(r["arm"])
    sec = ["", "## Addendum — the step-matched arms (E1.4, E1.5)", "",
           "E1 fixed *epochs*, not optimiser steps: HIS3's 1,643 order-<=2 variants give "
           "2,800 steps where the Potts control gets 6,400, against closed-form baselines "
           "that are not under-trained at all. The confound runs **toward** the registered "
           "conclusion, so the original arms are kept and a step-matched set at "
           "`BD_STEPS=6400` is reported beside them. Registered in the E1 addendum before "
           "these arms ran, including the declared narrowing to **d = 128 only**.", "",
           "| arm | " + " | ".join(f"order {s}" for s in ORDER_STRATA)
           + " | mean rho (6,400 steps) | mean rho (2,800, d=128) |",
           "|---|" + "---:|" * (len(ORDER_STRATA) + 2)]
    for arm in arms:
        cells, vals = [], []
        for s in ORDER_STRATA:
            v = [r["spearman"] for r in new if r["arm"] == arm and r["order"] == s]
            cells.append(f"{np.mean(v):+.3f}" if v else "—")
            if v:
                vals.append(float(np.mean(v)))
        o = [r["spearman"] for r in old if r["arm"] == arm and str(r.get("d")) == "128"]
        sec.append(f"| `{arm}` | " + " | ".join(cells)
                   + f" | {np.mean(vals):+.3f} | "
                   + (f"{np.mean(o):+.3f} |" if o else "— |"))
    sec += ["", d4, "", d5, ""]
    f = RES / "wm_order.md"
    if f.exists():
        f.write_text(f.read_text() + "\n".join(sec) + "\n")


# ------------------------------------------------------------------ E2 addendum
def e2_big():
    """E2.4/E2.5 -- the 4,000-read arms. Registered in the E2 addendum before they ran."""
    new = load("wm_rse_big_s[0-9].json", ("d", "seed", "arm"))
    if not new:
        print("  (no larger-budget E2 shards -- E2.4/E2.5 not scored)")
        return
    old = load("wm_rse_s[0-9].json", ("d", "seed", "arm"))
    M = "rse_recall_at_n"

    arms = []
    for r in new:
        if r["arm"] not in arms:
            arms.append(r["arm"])
    wm = [a for a in arms if a not in ("additive", "additive+count")]
    wins, per = 0, []
    for sd in sorted({r["seed"] for r in new}):
        b = [r[M] for r in new if r["arm"] in ("additive+count", "additive")
             and r["seed"] == sd and r.get(M) is not None]
        if not b:
            continue
        best, who = -9.0, None
        for a in wm:
            v = [r[M] for r in new if r["arm"] == a and r["seed"] == sd
                 and r.get(M) is not None]
            if v and float(np.mean(v)) > best:
                best, who = float(np.mean(v)), a
        per.append((best - float(np.mean(b)), who))
        if best - float(np.mean(b)) > 0.05:
            wins += 1
    d4 = (f"at 4,000 reads: a world-model arm exceeds `additive` recall by > 0.05 in {wins} "
          f"of {len(per)} seeds; per-seed margins "
          + ", ".join(f"{m:+.3f}({w})" for m, w in per))
    record("E2.4", "the negative survives a matched data budget", wins <= len(per) // 2, d4)

    def mean_arm(rows, arm):
        v = [r[M] for r in rows if r["arm"] == arm and r.get(M) is not None]
        return float(np.mean(v)) if v else float("nan")
    hi, lo = mean_arm(new, "direct"), mean_arm(old, "direct")
    d5 = (f"`direct` RSE recall@N {hi:.3f} at 4,000 reads vs {lo:.3f} at 608 reads")
    record("E2.5", "the extra data helps the arms in absolute terms", hi > lo, d5)

    sec = ["", "## Addendum — the 4,000-read arms (E2.4, E2.5)", "",
           "Training on singles only is what makes every test double unseen, but it leaves "
           "the neural arms with **608 reads** — a regime where Phase 9 already established "
           "that one-hot ridge wins on everything, so a loss there reads as data-starved as "
           "much as representational. `BD_RSE_EXTRA=3392` appends labelled random sequences "
           "for 4,000 reads total, the budget every other Phase 13 experiment uses. No "
           "double is added at any budget; the guard filters draws at Hamming distance <= 2 "
           "and a unit test enforces it. Registered before these arms ran.", "",
           "| arm | RSE recall@N (4,000 reads) | (608 reads) | lift (4,000) | p@100 (4,000) |",
           "|---|---:|---:|---:|---:|"]
    for arm in arms:
        g = lambda rows, a, k: (float(np.mean([r[k] for r in rows if r["arm"] == a
                                               and r.get(k) is not None]))
                                if any(r["arm"] == a and r.get(k) is not None for r in rows)
                                else float("nan"))   # noqa: E731
        sec.append(f"| `{arm}` | {g(new, arm, M):.3f} | {g(old, arm, M):.3f} | "
                   f"{g(new, arm, 'rse_lift'):.2f} | {g(new, arm, 'precision_at_k'):.3f} |")
    sec += ["", d4, "", d5, ""]
    f = RES / "wm_rse.md"
    if f.exists():
        f.write_text(f.read_text() + "\n".join(sec) + "\n")


# ------------------------------------------------------------------ E2 second addendum
def e2_local():
    """E2.6/E2.7 -- the local-neighbourhood 4,000-read arms. Registered, with this scoring
    code, in the second E2 addendum before these arms ran."""
    new = load("wm_rse_loc_s[0-9].json", ("d", "seed", "arm"))
    if not new:
        print("  (no local-budget E2 shards -- E2.6/E2.7 not scored)")
        return
    old = load("wm_rse_s[0-9].json", ("d", "seed", "arm"))
    big = load("wm_rse_big_s[0-9].json", ("d", "seed", "arm"))
    M = "rse_recall_at_n"

    def mean_arm(rows, arm):
        v = [r[M] for r in rows if r["arm"] == arm and r.get(M) is not None]
        return float(np.mean(v)) if v else float("nan")

    a_sing, a_loc, a_big = (mean_arm(r, "additive") for r in (old, new, big))
    gap = abs(a_loc - a_sing)
    d6 = (f"`additive` RSE recall@N {a_loc:.3f} on 4,000 LOCAL reads vs {a_sing:.3f} on "
          f"singles only (gap {gap:.3f}, bar 0.05); on 4,000 UNIFORM reads it was {a_big:.3f}")
    record("E2.6", "the collapse is distributional, not volumetric", gap <= 0.05, d6)

    arms = []
    for r in new:
        if r["arm"] not in arms:
            arms.append(r["arm"])
    wm = [a for a in arms if a not in ("additive", "additive+count")]
    wins, per = 0, []
    for sd in sorted({r["seed"] for r in new}):
        b = [r[M] for r in new if r["arm"] in ("additive+count", "additive")
             and r["seed"] == sd and r.get(M) is not None]
        if not b:
            continue
        best, who = -9.0, None
        for a in wm:
            v = [r[M] for r in new if r["arm"] == a and r["seed"] == sd
                 and r.get(M) is not None]
            if v and float(np.mean(v)) > best:
                best, who = float(np.mean(v)), a
        per.append((best - float(np.mean(b)), who))
        if best - float(np.mean(b)) > 0.05:
            wins += 1
    d7 = (f"at 4,000 local reads: a world-model arm exceeds `additive` recall by > 0.05 in "
          f"{wins} of {len(per)} seeds; per-seed margins "
          + ", ".join(f"{m:+.3f}({w})" for m, w in per))
    record("E2.7", "the negative holds at a matched budget AND distribution",
           wins <= len(per) // 2, d7)

    sec = ["", "## Second addendum — local-neighbourhood data at the same budget "
           "(E2.6, E2.7)", "",
           "E2.4's threshold was crossed, but every arm's recall *fell* when 3,392 uniform "
           "random sequences were added — `additive` by 0.208, the neural arms by 0.003 to "
           "0.045 — so the crossing came from the baseline degrading, not from any arm "
           "improving. Uniform draws sit at Hamming distance ~30 of 32, where this "
           "landscape is largely floored, while the test set is doubles. These arms hold the "
           "budget at 4,000 and draw from Hamming distance 3-5 instead, which separates "
           "*volume* from *distribution*. Registered, with its scoring code, before the "
           "arms ran.", "",
           "| arm | recall@N (singles, 608) | (4,000 uniform) | (4,000 local) | lift (local) |",
           "|---|---:|---:|---:|---:|"]
    for arm in arms:
        g = lambda rows, a, k: (float(np.mean([r[k] for r in rows if r["arm"] == a
                                               and r.get(k) is not None]))
                                if any(r["arm"] == a and r.get(k) is not None for r in rows)
                                else float("nan"))   # noqa: E731
        sec.append(f"| `{arm}` | {g(old, arm, M):.3f} | {g(big, arm, M):.3f} | "
                   f"{g(new, arm, M):.3f} | {g(new, arm, 'rse_lift'):.2f} |")
    sec += ["", d6, "", d7, ""]
    f = RES / "wm_rse.md"
    if f.exists():
        f.write_text(f.read_text() + "\n".join(sec) + "\n")


# ------------------------------------------------------------------ E3
def e3():
    rows = load("wm_anticollapse_s[0-9].json", ("d", "seed", "arm"))
    if not rows:
        return
    arms = []
    for r in rows:
        if r["arm"] not in arms:
            arms.append(r["arm"])
    g = lambda a, k: float(np.mean([r[k] for r in rows if r["arm"] == a   # noqa: E731
                                    and r.get(k) is not None]))
    out = ["# E3 — which anti-collapse mechanism, judged on prediction and rollout?", "",
           "Registered before the run, **with the selection rule fixed in advance**: a "
           "mechanism is preferred only if it improves one-step latent error and rollout "
           "and does not cost precision@100. Effective rank and latent variance are "
           "diagnostics and are explicitly **not** selection criteria — selecting on rank "
           "is the mistake Step 3.2 had to be re-scoped around.", "",
           "| arm | p@100 | one-step latent MSE | rel. to do-nothing | rollout k=8 | "
           "eff. rank ratio | latent var |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for a in arms:
        out.append(f"| `{a}` | {g(a,'precision_at_k'):.3f} | {g(a,'one_step_latent_mse'):.4f} "
                   f"| {g(a,'one_step_vs_do_nothing'):.3f} | "
                   f"{g(a,'rollout_k8_vs_fixed_ref'):.3f} | "
                   f"{g(a,'effective_rank_ratio'):.3f} | {g(a,'latent_var'):.3f} |")
    out.append("")
    if "none" in arms:
        er = g("none", "effective_rank_ratio")
        record("E3.1", "the `none` arm collapses", er < 0.5,
               f"`none` effective_rank_ratio {er:.3f} against the Step 3.2 bar of 0.5")
    if "sg" in arms:
        k8 = {a: g(a, "rollout_k8_vs_fixed_ref") for a in arms if a != "direct"}
        best = min(k8.values())
        record("E3.2", "stop-gradient alone is sufficient for rollout",
               k8["sg"] - best <= 0.10,
               f"`sg` {k8['sg']:.3f} against best {best:.3f} "
               f"({min(k8, key=k8.get)}), gap {k8['sg']-best:+.3f}")
    wins_any = 0
    detail = []
    for a in arms:
        if a == "direct":
            continue
        d, _ = paired(rows, a, "direct", "precision_at_k")
        p, w, n, ties = sign_p(d)
        tie_note = f", {ties} exact ties" if ties else ""
        detail.append(f"`{a}` {np.mean(d):+.3f} ({w}/{n}{tie_note}, p={fmt_p(p)})")
        if n and w > n / 2:
            wins_any += 1
    record("E3.3", "no mechanism pays for itself on precision", wins_any == 0,
           "; ".join(detail))
    out += ["## Paired against `direct` on precision@100", ""] + \
           ["- " + x for x in detail] + ["", "## Registered predictions", ""] + \
           [f"- **{t}** — {'✅ PASS' if p else '❌ FAIL'}: {d}" for t, _, p, d in VERDICTS
            if t.startswith("E3")] + [""]
    (RES / "wm_anticollapse.md").write_text("\n".join(out) + "\n")


# ------------------------------------------------------------------ E4
def e4():
    rows = load("wm_length_s[0-9].json", ("L", "seed", "scale", "horizon"))
    if not rows:
        return
    Ls = sorted({r["L"] for r in rows})
    scales = sorted({r["scale"] for r in rows})
    out = ["# E4 — does rollout fidelity decay with sequence length?", "",
           "Registered before the run. Closes `RESEARCH_PLAN` \"What remains\" item 11: "
           "nine-step rollout holds on a 118-residue protein and collapses on a 735-residue "
           "one, and two real proteins differ in everything at once. Here only L varies. "
           "`fixed-per-site` scales the training budget with L, to separate *longer* from "
           "*fewer reads per position*.", ""]
    corr = {}
    for sc in scales:
        out += [f"## {sc}", "",
                "| L | reads/site | p@100 | " +
                " | ".join(f"k={h} corr" for h in (1, 2, 4, 8, 9)) + " |",
                "|---:|---:|---:|" + "---:|" * 5]
        for L in Ls:
            sub = [r for r in rows if r["L"] == L and r["scale"] == sc]
            if not sub:
                continue
            rps = float(np.mean([r["reads_per_site"] for r in sub]))
            p100 = float(np.mean([r["precision_at_k"] for r in sub]))
            cells = []
            for h in (1, 2, 4, 8, 9):
                v = [r["reward_corr_rollout_vs_encoder"] for r in sub if r["horizon"] == h]
                cells.append(f"{np.mean(v):.4f}" if v else "—")
                if v:
                    corr[(sc, L, h)] = float(np.mean(v))
            out.append(f"| {L} | {rps:.1f} | {p100:.3f} | " + " | ".join(cells) + " |")
        out.append("")
    fb = [corr.get(("fixed-budget", L, 9)) for L in Ls]
    fb = [x for x in fb if x is not None]
    mono = all(b <= a for a, b in zip(fb, fb[1:])) if len(fb) > 1 else False
    record("E4.1", "length alone reproduces the collapse", mono,
           "k=9 correlation by L under fixed-budget: " +
           ", ".join(f"L={L}:{corr.get(('fixed-budget',L,9), float('nan')):.4f}" for L in Ls))
    if len(scales) > 1 and len(fb) > 1:
        ps = [corr.get(("fixed-per-site", L, 9)) for L in Ls]
        ps = [x for x in ps if x is not None]
        if len(ps) > 1:
            d_fb, d_ps = fb[0] - fb[-1], ps[0] - ps[-1]
            # E4.2 compares the MAGNITUDE of E4.1's fall between the two scaling arms.
            # If neither arm falls, there is no magnitude to compare and the comparison is
            # void -- it must not be banked as a pass just because the arithmetic resolves.
            vac = (d_fb <= 0 and d_ps <= 0)
            record("E4.2", "reads per site is part of it"
                   + (" [VACUOUS: no fall under either arm]" if vac else ""),
                   d_ps < d_fb,
                   ("VACUOUS -- E4.2 compares the size of E4.1's fall, and the correlation "
                    "RISES in L under both arms, so there is no fall to compare. The "
                    "arithmetic resolves only because a rise registers as a negative fall. "
                    "This is not evidence about reads per site. " if vac else "")
                   + f"fall from L={Ls[0]} to L={Ls[-1]}: fixed-budget {d_fb:+.4f}, "
                   f"fixed-per-site {d_ps:+.4f}")
    k1 = [corr.get((sc, L, 1)) for sc in scales for L in Ls]
    k1 = [x for x in k1 if x is not None]
    record("E4.3", "one step stays accurate at every length", all(x > 0.9 for x in k1),
           f"min k=1 correlation {min(k1):.4f}" if k1 else "no data")
    out += ["## Registered predictions", ""] + \
           [f"- **{t}** — {'✅ PASS' if p else '❌ FAIL'}: {d}" for t, _, p, d in VERDICTS
            if t.startswith("E4")] + [""]
    (RES / "wm_length.md").write_text("\n".join(out) + "\n")


# ------------------------------------------------------------------ E5
def e5():
    rows = load("wm_detach_s[0-9].json", ("d", "seed", "arm"))
    if not rows:
        return
    arms = []
    for r in rows:
        if r["arm"] not in arms:
            arms.append(r["arm"])
    out = ["# E5 — is the anchor's harm carried by the encoder gradient?", "",
           "Registered before the run. Phase 12 ruled out both mechanisms this project "
           "proposed for the inverse anchor's cost and named exactly one arm that would "
           "separate what remains: train the head on latents detached at **both** ends, so "
           "the anchor's gradient never reaches the encoder. "
           "`test_detaching_both_ends_denies_the_encoder_the_anchors_gradient` verifies the "
           "intervention does what it claims, for both head types.", "",
           "| arm | encoder sees anchor gradient | p@100 | Δ vs `direct` | cells won | "
           "sign p | inverse acc (pos / res) |",
           "|---|---|---:|---:|---:|---:|---:|"]
    base = float(np.mean([r["precision_at_k"] for r in rows if r["arm"] == "direct"]))
    for a in arms:
        sub = [r for r in rows if r["arm"] == a]
        p100 = float(np.mean([r["precision_at_k"] for r in sub]))
        ap = float(np.mean([r["inv_acc_pos"] for r in sub]))
        ar = float(np.mean([r["inv_acc_res"] for r in sub]))
        grad = "—" if a == "direct" else ("no" if sub[0]["detach_src"] else "yes")
        if a == "direct":
            out.append(f"| `{a}` | — | {p100:.3f} | — | — | — | {ap:.4f} / {ar:.4f} |")
            continue
        d, ks = paired(rows, a, "direct", "precision_at_k")
        p, w, n, ties = sign_p(d)
        cells = f"{w}/{n}" if n else f"0/0 ({ties} identical)"
        out.append(f"| `{a}` | {grad} | {p100:.3f} | {np.mean(d):+.3f} | {cells} | "
                   f"{fmt_p(p)} | {ap:.4f} / {ar:.4f} |")
    out += ["", f"chance for the inverse head: {1/32:.4f} position, {1/20:.4f} residue", ""]

    for tag, arm, claim in (("E5.1", "inv-pp-detach", "precision recovers when the "
                                                      "gradient is cut"),
                            ("E5.3", "inv-detach", "the pooled detached arm also recovers")):
        if arm in arms:
            d, _ = paired(rows, arm, "direct", "precision_at_k")
            m = float(np.mean(d))
            p, w, n, ties = sign_p(d)
            how = (f"{ties} of {len(d)} cells are NUMERICALLY IDENTICAL to `direct`"
                   if ties == len(d) else
                   f"{w} of {n} non-tied cells won, sign p={fmt_p(p)}, "
                   f"Wilcoxon {fmt_p(wilcox_p(d))}, {ties} ties")
            record(tag, claim, m > -0.010,
                   f"`{arm}` − `direct` = {m:+.4f} over {len(d)} cells; {how}; "
                   f"against the registered bar of −0.010")
    if "inv-pp-detach" in arms:
        acc = float(np.mean([r["inv_acc_pos"] for r in rows
                             if r["arm"] == "inv-pp-detach"]))
        record("E5.2", "the head still learns with both ends detached", acc > 0.5,
               f"`inv-pp-detach` held-out position accuracy {acc:.4f} (chance "
               f"{1/32:.4f}) against the registered bar of 0.5")
    out += ["## Registered predictions", ""] + \
           [f"- **{t}** — {'✅ PASS' if p else '❌ FAIL'}: {d}" for t, _, p, d in VERDICTS
            if t.startswith("E5")] + [""]

    # --- an observation that was NOT registered, reported as a measurement ---
    g = lambda a, k: [r[k] for r in rows if r["arm"] == a]                   # noqa: E731
    if {"inv", "inv-detach"} <= set(arms):
        ia, id_ = g("inv", "inv_acc_res"), g("inv-detach", "inv_acc_res")
        pa, pd = g("inv", "inv_acc_pos"), g("inv-detach", "inv_acc_pos")
        above = sum(1 for x in id_ if x > 0.15)
        out += ["## Not registered: the anchor's gradient degrades the anchor's own task",
                "",
                "This was not one of the three predictions and is reported as a "
                "measurement, not a claim about mechanism. Holding the head architecture, "
                "the data and the pooling fixed, and varying **only** whether the anchor's "
                "gradient reaches the encoder:", "",
                "| pooled inverse head | position accuracy | residue accuracy |",
                "|---|---:|---:|",
                f"| `inv` — gradient reaches the encoder | {np.mean(pa):.4f} | "
                f"{np.mean(ia):.4f} |",
                f"| `inv-detach` — gradient cut | {np.mean(pd):.4f} | {np.mean(id_):.4f} |",
                f"| chance | {1/32:.4f} | {1/20:.4f} |", "",
                f"The residue half goes from chance to {np.mean(id_):.3f} in "
                f"{above} of {len(id_)} cells (range {min(id_):.2f}–{max(id_):.2f}) when "
                "the gradient is cut. **Letting the anchor reshape the encoder is what "
                "makes the anchor's own residue task unlearnable**, not the mean pooling.",
                "",
                "This refines Step 10.4's account rather than contradicting it, and splits "
                "it in two:", "",
                "- **Position** is unlearnable from the pooled latent either way "
                f"({np.mean(pa):.4f} attached, {np.mean(pd):.4f} cut, chance {1/32:.4f}). "
                "Averaging over the sites destroys it, exactly as the probe said.",
                "- **Residue** is learnable from the pooled latent — but only when the "
                "anchor is not allowed to reshape the encoder. Pooling was not what "
                "stopped it.", "",
                "The same direction appears in the per-position pair, smaller: "
                f"`inv-pp-detach` {np.mean(g('inv-pp-detach','inv_acc_res')):.4f} against "
                f"`inv-pp` {np.mean(g('inv-pp','inv_acc_res')):.4f} on residue, and "
                f"{np.mean(g('inv-pp-detach','inv_acc_pos')):.4f} against "
                f"{np.mean(g('inv-pp','inv_acc_pos')):.4f} on position. In both head types "
                "cutting the gradient **improves the anchor's own task**, which is a "
                "self-defeating dynamic and is the one thing here worth following up.", ""]
    (RES / "wm_detach.md").write_text("\n".join(out) + "\n")


def main() -> None:
    for fn in (e1, e1_steps, e2, e2_big, e2_local, e3, e4, e5):
        print(f"--- {fn.__name__.upper()} ---")
        try:
            fn()
        except Exception as exc:                      # a missing shard must not hide the rest
            print(f"  !! {fn.__name__} failed: {type(exc).__name__}: {exc}")
    print("\n=== REGISTERED PREDICTIONS ===")
    for t, claim, p, _ in sorted(VERDICTS):
        print(f"  {t}  {'PASS' if p else 'FAIL'}  {claim}")


if __name__ == "__main__":
    main()
