"""Merge the Phase 12.1 shards and score the predictions registered before the run.

Reads `results/wm_perpos_d*s*.json`, writes `results/wm_perpos.md`. The three registered
predictions are evaluated against the thresholds in PREREGISTRATION.md Amendment
2026-12-02 (b) and printed as pass/fail with the reading each outcome was given in advance.
Nothing here chooses a threshold.
"""
from __future__ import annotations

import glob
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "wm_perpos.md"

ARM_ORDER = ["direct", "inv", "inv-pp", "inv-pp0.1", "inv-pp10", "inv-pp-grad",
             "dyn", "dyn-pp", "both", "both-pp", "direct-attn", "inv-pp-attn"]
REPRODUCES = {"direct", "inv", "dyn", "both"}
ABL_NAME = {"both": "dyn+inv"}
# registered thresholds
P1_ACC, P2_FLOOR = 0.10, -0.057


def load() -> list[dict]:
    rows, seen = [], set()
    for f in sorted(glob.glob(str(ROOT / "results" / "wm_perpos_d*s*.json"))):
        for r in json.load(open(f)):
            k = (r["d"], r["seed"], r["arm"])
            if k in seen:           # a shard re-run must not double-count
                continue
            seen.add(k)
            rows.append(r)
    return rows


def ablation_truth() -> dict:
    truth = {}
    for f in glob.glob(str(ROOT / "results" / "wm_thesis*.json")):
        for r in json.load(open(f)):
            truth.setdefault((r["d"], r["seed"], r["arm"]), r["precision_at_k"])
    return truth


def paired(rows, a, b, key="precision_at_k"):
    """(cells where a > b, total cells, mean difference) over shared (d, seed)."""
    by = defaultdict(dict)
    for r in rows:
        by[(r["d"], r["seed"])][r["arm"]] = r[key]
    d = [(c[a] - c[b]) for c in by.values() if a in c and b in c]
    return sum(x > 0 for x in d), len(d), (float(np.mean(d)) if d else float("nan"))


def sign(w, n):
    return binomtest(w, n, 0.5).pvalue if n else float("nan")


def main() -> None:
    rows = load()
    if not rows:
        raise SystemExit("no shards found")
    dims = sorted({r["d"] for r in rows})
    seeds = sorted({r["seed"] for r in rows})
    arms = [a for a in ARM_ORDER if any(r["arm"] == a for r in rows)]

    def cell(arm, d, key):
        v = [r[key] for r in rows if r["arm"] == arm and r["d"] == d]
        return float(np.mean(v)) if v else float("nan")

    def allm(arm, key):
        v = [r[key] for r in rows if r["arm"] == arm]
        return float(np.mean(v)) if v else float("nan")

    L = ["# Phase 12.1 — do per-position auxiliary heads rescue the inverse anchor?", "",
         "Registered in `PREREGISTRATION.md` Amendment 2026-12-02 (b) **before the run**; "
         "the predictions are in commit `dacf0d6`, which contains no results. "
         f"Potts L=32, 20 residues, {len(seeds)} seeds × d ∈ "
         f"{{{', '.join(str(d) for d in dims)}}} = {len(seeds) * len(dims)} independent "
         "cells per arm. The reward head's mean pooling, the encoder, the parameter "
         "budget, the data, the optimiser and the epochs are held fixed; only where the "
         "auxiliary heads read changes.", ""]

    # ---- harness check -------------------------------------------------------
    truth, hb, hn = ablation_truth(), 0, 0
    hl = []
    for r in sorted(rows, key=lambda r: (r["d"], r["seed"], r["arm"])):
        if r["arm"] not in REPRODUCES:
            continue
        k = (r["d"], r["seed"], ABL_NAME.get(r["arm"], r["arm"]))
        if k not in truth:
            continue
        hn += 1
        ok = abs(truth[k] - r["precision_at_k"]) < 1e-9
        hb += not ok
        if not ok:
            hl.append(f"{k[2]} d={k[0]} seed={k[1]}: {truth[k]:.3f} vs {r['precision_at_k']:.3f}")
    L += ["## Harness check, pre-committed", "",
          f"Four arms build no per-position module, so `manual_seed(seed)` then `System(d)` "
          f"consumes the same RNG stream as `wm_thesis.System(d)` and they must reproduce "
          f"the committed ablation to the digit. **{hn - hb} of {hn} cells reproduce "
          f"exactly.**" + ("" if not hb else "  Mismatches: " + "; ".join(hl)), ""]
    if hb:
        L += ["> ⚠️ The harness differs from the one that produced the result this "
              "experiment argues with. No conclusion below may be drawn.", ""]

    # ---- main table ----------------------------------------------------------
    L += ["## Precision@100, and whether the anchor's own task is learnable", "",
          "| arm | " + " | ".join(f"d={d}" for d in dims) +
          " | mean Δ vs `direct` | inverse acc (pos) | inverse acc (res) | position probe |",
          "|---|" + "---:|" * (len(dims) + 4)]
    for a in arms:
        w, n, dm = paired(rows, a, "direct")
        cells = " | ".join(f"{cell(a, d, 'precision_at_k'):.3f}" for d in dims)
        dcol = "—" if a == "direct" else f"{dm:+.3f}"
        if a != "direct" and dm > 0:
            dcol = f"**{dcol}**"
        L.append(f"| `{a}` | {cells} | {dcol} | {allm(a, 'inv_acc_pos'):.4f} | "
                 f"{allm(a, 'inv_acc_res'):.4f} | {allm(a, 'position_probe'):.4f} |")
    ch_p = rows[0]["chance_pos"]
    ch_r = rows[0]["chance_res"]
    L += [f"| chance | — | " + " | ".join("—" for _ in dims) +
          f" | — | {ch_p:.4f} | {ch_r:.4f} | {ch_p:.4f} |", "",
          "`inv_acc` is **held-out** accuracy of whichever inverse head the arm trained, on "
          "single-substitution transitions built from test sequences, exactly as "
          "`wm_inv_probe.py` builds them. For arms with no anchor it reads the untrained "
          "pooled head and so is the chance-level control. `position_probe` is multinomial "
          "logistic regression from the **pooled** latent — what the reward head sees — to "
          "the mutated position.", ""]

    # ---- registered predictions ---------------------------------------------
    acc = [r["inv_acc_pos"] for r in rows if r["arm"] == "inv-pp"]
    p1_w, p1_n = sum(a > P1_ACC for a in acc), len(acc)
    p1 = p1_w > p1_n / 2
    w3, n3, dm3 = paired(rows, "inv-pp", "direct")
    p3 = w3 > n3 / 2
    p2 = dm3 > P2_FLOOR
    _, _, dm_inv = paired(rows, "inv", "direct")

    L += ["## The three registered predictions", "",
          "| # | registered claim | threshold | measured | verdict |",
          "|---|---|---|---|---|",
          f"| **P1** | the per-position inverse head learns its own task | held-out "
          f"position accuracy > {P1_ACC:.2f} (chance {ch_p:.3f}) in a majority of "
          f"{p1_n} cells | **{np.mean(acc):.3f}** mean, {p1_w}/{p1_n} cells above | "
          f"**{'PASS' if p1 else 'FAIL'}** |",
          f"| **P2** | the harm is reduced | mean Δprecision@100 > {P2_FLOOR:+.3f} | "
          f"**{dm3:+.3f}** (`inv` − `direct` here: {dm_inv:+.3f}) | "
          f"**{'PASS' if p2 else 'FAIL'}** |",
          f"| **P3** | the anchor becomes useful | `inv-pp` > `direct` in a majority of "
          f"{n3} cells | **{w3}/{n3}** cells, p = {sign(w3, n3):.3f} | "
          f"**{'PASS' if p3 else 'FAIL'}** |", ""]

    if not p1:
        v = ("**P1 fails.** Per-position latents do not make the anchor's task learnable "
             "either. Phase 10's negative stands and strengthens: the objective is the "
             "problem, not the plumbing.")
    elif not p3:
        v = ("**P1 holds, P3 fails — the registered reading is that this is the strongest "
             "available form of the negative.** The anchor's own task goes from chance to "
             f"{np.mean(acc):.3f} held-out accuracy, so the head can now express exactly "
             "what the proposal asked of it, and precision@100 still does not improve "
             f"({dm3:+.3f} over {n3} cells). The fix this project's own diagnostic named "
             "has been applied and measured. Phase 10's conclusion stands; its mechanism "
             "is corrected from 'the anchor makes the encoder record the substitution' to "
             "'the anchor does not help even when its head can read the substitution'.")
    else:
        v = ("**P3 holds.** Phase 10's negative was an artifact of the auxiliary plumbing, "
             "not evidence against the proposal's objective. §11.1 must be relabelled and "
             "the headline 'the inverse anchor hurts' withdrawn, replaced with 'the "
             "inverse anchor hurts when its head reads a mean-pooled latent'.")
    L += [v, ""]

    # ---- secondary ----------------------------------------------------------
    L += ["## Registered secondary comparisons", "",
          "| comparison | asks | cells won | mean Δ | p |", "|---|---|---:|---:|---:|"]
    for a, b, q in [("inv-pp", "inv", "does moving the inverse head off the pooled latent help?"),
                    ("dyn-pp", "dyn", "the dynamics head has the same defect — its delta is "
                                      "broadcast to every position"),
                    ("inv-pp-grad", "inv-pp", "is the detached target latent a second culprit?"),
                    ("both-pp", "both", "both fixes together"),
                    ("direct-attn", "direct", "does attention pooling in the REWARD head help?"),
                    ("inv-pp-attn", "direct-attn", "can a per-position anchor pay once the "
                                                   "reward head can read positions?")]:
        w, n, dm = paired(rows, a, b)
        if not n:
            continue
        L.append(f"| `{a}` vs `{b}` | {q} | {w}/{n} | {dm:+.3f} | {sign(w, n):.3f} |")
    L += ["", f"{len(rows)} fits, {len(arms)} arms, "
          f"{sum(r['secs'] for r in rows) / 3600:.1f} GPU-hours.", ""]

    OUT.write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"\nwrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
