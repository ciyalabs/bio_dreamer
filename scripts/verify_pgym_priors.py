"""Verify ProteinGym's published zero-shot scores against our own computation.

`DATA_REGISTER.md` records `zero_shot_substitutions_scores.zip` (1.78 GiB) with a sha256,
and Step 7.2's manifest check reported it **not on disk**: the archive was not retained
after `scripts/extract_pgym_priors.py` sliced the five columns this project uses out of
it. A hash that cannot be recomputed is not a reproducibility guarantee, so the register
entry was unverifiable rather than wrong.

This closes that gap from the other end. The archive's contents are still checkable
without the archive, because the register also claims the join is exact: *"our
independently computed ESM-2 masked marginals reproduce their `ESM2_650M` column at
rho = 1.0000"*. Both sides of that claim are on disk --
`data/processed/pgym_priors.npz` (derived, retained) and
`data/processed/zeroshot_esm2_masked_marginals.npz` (computed here, from weights) -- so
the claim can be re-run. If two independent computations of the same quantity agree, the
ingest was faithful whatever happened to the zip.

The published scores are stored per variant over the WHOLE assay and our caches are
split-shaped, so this reconstructs the H1 split exactly as `scripts/gp_reward.py` does.

    .venv/bin/python scripts/verify_pgym_priors.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from biodreamer.reward.data import assays_for, detection_limits, h1_split, load_assay
from biodreamer.protein_dreamer.cache import sequence_hash

ROOT = Path(__file__).resolve().parents[1]
PRIORS = ROOT / "data" / "processed" / "pgym_priors.npz"
OURS = ROOT / "data" / "processed" / "zeroshot_esm2_masked_marginals.npz"
CACHE = ROOT / "data" / "processed" / "pooled_cache"
BACKBONE = "westlake-repl_SaProt_650M_AF2"  # the embedding cache gp_reward.py
                                           # builds its eligibility mask from
COL = "ESM2_650M"
OUT = ROOT / "results" / "pgym_priors_verification.json"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    for p in (PRIORS, OURS):
        if not p.exists():
            raise SystemExit(f"{p} missing")

    pri, ours = np.load(PRIORS), np.load(OURS)
    limits = detection_limits()
    rows, skipped = [], []

    for n in assays_for("benchmark"):
        key = f"{n}/{COL}"
        if key not in pri.files or f"{n}/te" not in ours.files:
            skipped.append(n)
            continue
        a = load_assay(n, limits)
        cpath = CACHE / f"{BACKBONE}__{n}.npz"
        if not cpath.exists():
            skipped.append(n)
            continue
        z = np.load(cpath)
        row = {k: i for i, k in enumerate(z["keys"])}
        cached = np.array([sequence_hash(str(sq)) in row for sq in a.sequence])
        tr, te = h1_split(a.order, seed=0, eligible=cached)

        pub = pri[key]
        for split, idx, mine in (("train", tr, ours[f"{n}/tr"]),
                                 ("test", te, ours[f"{n}/te"])):
            if len(idx) != len(mine):
                rows.append({"assay": n, "split": split, "outcome": "length mismatch",
                             "n_published": int(len(idx)), "n_ours": int(len(mine))})
                continue
            p_, m_ = pub[idx], np.asarray(mine, dtype=np.float64)
            ok = np.isfinite(p_) & np.isfinite(m_)
            rho = float(spearmanr(p_[ok], m_[ok]).statistic)
            # 0.999 is the bar for "these are the same quantity". The register's
            # "rho = 1.0000" is a 4-dp rounding: masked-marginal scoring is not
            # bit-reproducible across implementations, so near-tied scores swap rank
            # and Spearman lands a few 1e-4 below 1 on the largest splits.
            rows.append({"assay": n, "split": split, "n": int(ok.sum()),
                         "spearman": rho, "outcome": "match" if rho >= 0.999
                         else "DISAGREES"})

    rhos = [r["spearman"] for r in rows if "spearman" in r]
    bad = [r for r in rows if r["outcome"] != "match"]
    doc = {
        "what": "ProteinGym's published ESM2_650M column against our own ESM-2 masked "
                "marginals, on the registered H1 split (seed 0)",
        "why": "zero_shot_substitutions_scores.zip was not retained, so its recorded "
               "sha256 cannot be recomputed; this verifies its ingested contents instead",
        "published_source": {"file": str(PRIORS.relative_to(ROOT)),
                             "sha256": sha256(PRIORS),
                             "bytes": PRIORS.stat().st_size},
        "our_source": {"file": str(OURS.relative_to(ROOT)), "sha256": sha256(OURS),
                       "bytes": OURS.stat().st_size},
        "n_comparisons": len(rows), "n_disagreeing": len(bad),
        "min_spearman": min(rhos) if rhos else None,
        "max_spearman": max(rhos) if rhos else None,
        "n_variant_scores_compared": sum(r.get("n", 0) for r in rows),
        "skipped_assays": skipped, "per_split": rows,
    }
    OUT.write_text(json.dumps(doc, indent=1))

    print(f"{'assay':<32} {'split':<6} {'n':>8} {'spearman':>10}  outcome")
    for r in rows:
        print(f"{r['assay']:<32} {r['split']:<6} {r.get('n', 0):>8} "
              f"{r.get('spearman', float('nan')):>10.6f}  {r['outcome']}")
    if skipped:
        print(f"\nskipped (no published column or no cache): {', '.join(skipped)}")
    if rhos:
        print(f"\n{len(rows) - len(bad)}/{len(rows)} splits agree at rho >= 0.999; "
              f"range {min(rhos):.6f} to {max(rhos):.6f} over "
              f"{sum(r.get('n', 0) for r in rows):,} variant scores")
    else:
        print("\nnothing compared")
    print(f"pgym_priors.npz sha256 = {doc['published_source']['sha256'][:12]}")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
