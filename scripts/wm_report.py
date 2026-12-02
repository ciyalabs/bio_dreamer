"""Merge every world-model objective shard into one verdict on the proposal's thesis.

Shards are written by `wm_thesis.py` under different `BD_TAG`s -- an objective ablation
with a SIGReg weight sweep at two widths, and a capacity sweep at four widths -- because
they were run as separate processes on one GPU. This collapses them into the two tables
that answer the question, and reports paired statistics rather than arm means, since every
arm in a cell shares that cell's landscape, split, seed and initialisation.

    python -I scripts/wm_report.py
"""
from __future__ import annotations

import json
import os
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "wm_objectives.md"
METRIC = "precision_at_k"
# "wm" is the first sweep's arm: the proposal's own weighting, picked before the
# ablation existed. It is λ_dyn=1, λ_inv=1, λ_sig=10 -- identical to "all-sig10".
ORDER = ["direct", "dyn", "inv", "dyn+inv", "sig0.1", "sig1", "sig10",
         "all-sig0.1", "all-sig1", "all-sig10", "wm",
         "rec0.1", "rec", "rec10", "dyn+rec", "all+rec"]


LINE = re.compile(r"d=\s*(\d+)\s+seed=(\d+)\s+(\S+)\s+p@\d+=([\d.]+)\s+"
                  r"rho=([-+][\d.]+)\s+params=([\d,]+)")
LAMS = {"direct": (0.0, 0.0, 0.0), "dyn": (1.0, 0.0, 0.0), "inv": (0.0, 1.0, 0.0),
        "dyn+inv": (1.0, 1.0, 0.0), "sig0.1": (0.0, 0.0, 0.1), "sig1": (0.0, 0.0, 1.0),
        "sig10": (0.0, 0.0, 10.0), "all-sig0.1": (1.0, 1.0, 0.1),
        "all-sig1": (1.0, 1.0, 1.0), "all-sig10": (1.0, 1.0, 10.0),
        "wm": (1.0, 1.0, 10.0),
        # the reconstruction arms carry a fourth weight, so the three-tuple here is only
        # the dyn/inv/sig part; lam_rec is read from the JSON row where present
        "rec0.1": (0.0, 0.0, 0.0), "rec": (0.0, 0.0, 0.0),
        "rec10": (0.0, 0.0, 0.0), "dyn+rec": (1.0, 0.0, 0.0),
        "all+rec": (1.0, 1.0, 0.1)}
REC_LAM = {"rec0.1": 0.1, "rec": 1.0, "rec10": 10.0, "dyn+rec": 1.0, "all+rec": 1.0}


def load() -> list[dict]:
    """Every shard's JSON, plus any completed run that exists only in a log.

    `wm_thesis.py` writes its JSON after the last cell, so a shard stopped partway leaves
    nothing behind but stdout. This project has already lost 160 finished campaigns to
    exactly that, so the printed lines are treated as a recoverable record: a run already
    present in a JSON wins, and a log-only run is marked so it can be told apart.
    """
    rows, have = [], set()
    for p in sorted((ROOT / "results").glob("wm_thesis*.json")):
        tag = p.stem.replace("wm_thesis", "").lstrip("_") or "base"
        for r in json.load(p.open()):
            rows.append({**r, "shard": tag, "source": "json"})
            have.add((tag, r["d"], r["seed"], r["arm"]))

    # Guard against a log re-adding runs a JSON already holds under a DIFFERENT shard tag
    # -- `wm_d32.log` against `wm_thesis_d32.json`, which would count the first sweep twice.
    # Keying on (width, seed, arm) alone would be too strong: two shards legitimately ran
    # the same configuration (`abl_d128` and `cap_d128` both did d=128 seed 0 `direct`) and
    # both are real measurements. Including the measured value separates the two cases --
    # a duplicate matches exactly, a repeat almost never does.
    seen_run = {(r["d"], r["seed"], r["arm"], round(r["precision_at_k"], 6))
                for r in rows}

    logs = os.environ.get("BD_LOGS")
    for lp in sorted(Path(logs).glob("*.log")) if logs else []:
        # The log's own stem IS the shard key. Stripping a prefix off it would collide
        # with a JSON shard of the same width -- `cap_d128.log` becoming `d128`, which is
        # the first sweep's tag -- and silently pair an arm from one process against a
        # baseline from another. When the shard later writes its JSON as
        # `wm_thesis_cap_d128.json` the tag matches and the JSON row wins, as intended.
        tag = lp.stem
        for m in LINE.finditer(lp.read_text(errors="replace")):
            d, seed, arm = int(m.group(1)), int(m.group(2)), m.group(3)
            if (tag, d, seed, arm) in have or arm not in LAMS:
                continue
            if (d, seed, arm, round(float(m.group(4)), 6)) in seen_run:
                continue            # identical row already in a JSON shard, any tag
            ld, li, ls = LAMS[arm]
            rows.append({"d": d, "seed": seed, "arm": arm, "lam_dyn": ld, "lam_inv": li,
                         "lam_sig": ls, "n_params": int(m.group(6).replace(",", "")),
                         "precision_at_k": float(m.group(4)),
                         "spearman": float(m.group(5)), "shard": tag, "source": "log"})
            have.add((tag, d, seed, arm))
    return rows


def paired(rows, arm) -> list[float]:
    """Δ against `direct` within each (shard, d, seed) cell."""
    base = {(r["shard"], r["d"], r["seed"]): r[METRIC]
            for r in rows if r["arm"] == "direct"}
    return [r[METRIC] - base[(r["shard"], r["d"], r["seed"])]
            for r in rows if r["arm"] == arm
            and (r["shard"], r["d"], r["seed"]) in base]


def main() -> None:
    rows = load()
    shards = sorted({r["shard"] for r in rows})
    dims = sorted({r["d"] for r in rows})
    nlog = sum(1 for r in rows if r.get("source") == "log")
    print(f"  {len(rows)} runs ({nlog} recovered from logs), shards={shards}, dims={dims}")

    arms = [a for a in ORDER if any(r["arm"] == a for r in rows)]
    L = ["# Do the proposal's world-model objectives earn their place?", "",
         "The proposal trains the encoder with three auxiliary objectives on top of the "
         "supervised reward loss: latent-dynamics prediction, an inverse-dynamics anchor "
         "and SIGReg. Nothing in the project had tested whether they help, because every "
         "earlier experiment used a frozen encoder or none. These runs vary the objective "
         "and hold the architecture, parameter budget, data budget, optimiser and seed "
         "fixed.", "",
         "The encoder is a transformer by necessity. With a per-residue lookup table the "
         "next latent is the current one with a single row swapped, so dynamics "
         "prediction is trivial and the anchor has nothing to learn; the test would pass "
         "vacuously.", "",
         "Scored on precision@100 -- what a planner reads, and what Phase 9 showed ranks "
         "model classes correctly where global Spearman ranks them backwards.", "",
         "## Which objective is responsible?", "",
         "Δ is paired within each (shard, width, seed) cell, so every number compares two "
         "runs that differ only in the loss.", "",
         "| arm | λ_dyn | λ_inv | λ_sig | λ_rec | mean Δ p@100 | cells > 0 | Wilcoxon p |",
         "|---|---:|---:|---:|---:|---:|---:|---:|"]
    # the first sweep's JSON predates the lambda columns, so fall back to the table
    lam = {}
    for r in rows:
        v = (r.get("lam_dyn"), r.get("lam_inv"), r.get("lam_sig"))
        lam[r["arm"]] = v if None not in v else LAMS.get(r["arm"], (0.0, 0.0, 0.0))
    for a in arms:
        if a == "direct":
            n = len([r for r in rows if r["arm"] == "direct"])
            L.append(f"| direct (baseline) | 0 | 0 | 0 | 0 | — | — | n={n} |")
            continue
        d = paired(rows, a)
        if not d:
            continue
        p = wilcoxon(d).pvalue if len(d) >= 6 and any(x != 0 for x in d) else float("nan")
        ld, li, ls = lam[a]
        flag = "**" if np.mean(d) > 0 else ""
        lr = REC_LAM.get(a, 0.0)
        L.append(f"| {a} | {ld:g} | {li:g} | {ls:g} | {lr:g} | "
                 f"{flag}{np.mean(d):+.4f}{flag} | "
                 f"{sum(x > 0 for x in d)}/{len(d)} | "
                 f"{p:.3f}" + (" |" if p == p else " (n/a) |"))

    L += ["", "**How tightly paired each arm is.** `sigreg` draws its random projection "
          "directions from the same generator as the epoch's `randperm`, so a SIGReg arm's "
          "batch ordering diverges from `direct`'s after its first batch. The `dyn`, "
          "`inv` and reconstruction arms consume no randomness at all (dropout is 0), so "
          "they share `direct`'s batch ordering exactly and differ only in the loss. The "
          "harmful finding rests on `inv` and `dyn+inv`, which are the strictly paired "
          "ones; `all-sig*` carries the extra ordering difference, and is corroborated by "
          "`dyn+inv`, which does not.", "",
          "## Does capacity change the verdict?", "",
          "The proposal fixed d=128 from one measurement on a frozen encoder. If the "
          "auxiliary objectives are a regulariser that a small encoder needs and a large "
          "one does not, the penalty should shrink with width.", "",
          "| arm | " + " | ".join(f"d={d}" for d in dims) + " |",
          "|---|" + "---:|" * len(dims)]
    base_d = {}
    for d in dims:
        v = [r[METRIC] for r in rows if r["d"] == d and r["arm"] == "direct"]
        base_d[d] = float(np.mean(v)) if v else float("nan")
    L.append("| direct (absolute) | " + " | ".join(
        f"{base_d[d]:.3f}" if base_d[d] == base_d[d] else "—" for d in dims) + " |")
    for a in arms:
        if a == "direct":
            continue
        cells = []
        for d in dims:
            sub = [r for r in rows if r["d"] == d]
            dd = paired(sub, a)
            cells.append(f"{np.mean(dd):+.3f}" if dd else "—")
        if all(c == "—" for c in cells):
            continue
        L.append(f"| {a} (Δ) | " + " | ".join(cells) + " |")

    nseed = defaultdict(set)
    for r in rows:
        nseed[r["d"]].add((r["shard"], r["seed"]))
    if nlog:
        L += ["", f"{nlog} of the {len(rows):,} runs were recovered from shard stdout "
              "rather than a results file, because `wm_thesis.py` writes its JSON only "
              "after its last cell and those shards were stopped early. The printed line "
              "carries the same numbers.", ""]
    L += ["", "Cells per width: " + ", ".join(f"d={d}: {len(nseed[d])}" for d in dims)
          + f". Total runs: {len(rows):,}.", ""]
    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
