"""The single-sequence zero-shot prior over a WHOLE Phase 6 landscape, for free.

Why this is needed. `f0` was fixed on 2026-11-28 as the MSA Transformer ensemble,
read from ProteinGym's published archive. That archive covers ProteinGym assays only,
and TEV and TrpB4 are not ProteinGym assays, so the registered prior cannot be
computed for the primary landscape at all. PREREGISTRATION.md's Phase 6 addendum
registers the substitution -- the masked-marginal prior this project can compute --
and requires its cost to be *measured* on GB1, where both priors exist.

Why it costs nothing. The masked-marginal score is a sum of one log-odds term per
substitution:

    f0(x) = sum over mutated sites i of [ log p(x_i | masked) - log p(wt_i | masked) ]

so the score is EXACTLY additive in the 19 * n_sites possible substitutions, and the
cache already holds 147,493 of GB1's variants at order >= 3. Solving a least-squares
system for the per-substitution terms recovers all 76 of them from those scores and
then prices every variant, including the 1,867 the cache never held.

The additivity is not assumed. The residual of that fit is the whole check: if the
scoring rule were anything other than a sum over substitutions the system would not
close, and the script refuses to write a prior whose residual is not at machine
precision. That makes this a *verification* of the cached scores as much as an
extension of them.

Run:  .venv/bin/python -I scripts/phase6_priors.py
Out:  data/processed/phase6_priors.npz   (<assay>/<backbone> over every variant)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.stats import spearmanr

from biodreamer.eval.campaign import SOURCES
from biodreamer.reward.data import h1_split, load_assay

OUT = Path("data/processed/phase6_priors.npz")
PGYM = Path("data/processed/pgym_priors.npz")
BACKBONES = {
    "esm2": Path("data/processed/zeroshot_esm2_masked_marginals.npz"),
    "saprot": Path("data/processed/zeroshot_saprot_masked_marginals.npz"),
}
# The published priors, which cover the whole assay already and so need no
# extension -- but are run through the same additivity check, because that check is
# what licenses extending ANY of them to a library ProteinGym only partly scores.
# Three of the five pass it at machine precision and two do not:
#
#     MSA_Transformer_ensemble  1.1e-13     EVE_ensemble    1.6e+00
#     GEMME                     1.3e-13     TranceptEVE_L   6.3e-03
#     ESM2_650M                 1.1e-13
#
# So the REGISTERED prior mean is itself an additive model over substitutions. That
# is worth stating plainly rather than leaving implicit: whatever part of the
# surrogate's prediction comes from f0 cannot express epistasis at all, and H4
# carries a falsification clause (`correlation_with_additive <= 0.95`) aimed at
# exactly that.
PUBLISHED = ["MSA_Transformer_ensemble", "GEMME", "EVE_ensemble", "TranceptEVE_L",
             "ESM2_650M"]
# A sum of 76 free terms reproducing 147k scores either closes to machine precision
# or the rule is not what the formula above says. There is no middle case worth
# accepting, so the tolerance is tight on purpose.
MAX_RESIDUAL = 1e-6


def _design(mutant: np.ndarray) -> tuple[sparse.csr_matrix, list[str]]:
    """Sparse one-hot of substitutions, with its vocabulary."""
    vocab: dict[str, int] = {}
    rows, cols = [], []
    for r, m in enumerate(mutant):
        for tok in str(m).split(":"):
            tok = tok.strip()
            if not tok:
                continue
            j = vocab.setdefault(tok, len(vocab))
            rows.append(r)
            cols.append(j)
    D = sparse.csr_matrix(
        (np.ones(len(rows)), (rows, cols)), shape=(len(mutant), len(vocab))
    )
    return D, [k for k, _ in sorted(vocab.items(), key=lambda kv: kv[1])]


def main() -> int:
    saved: dict[str, np.ndarray] = {}
    for name, (_, assay) in sorted(SOURCES.items()):
        a = load_assay(assay)
        tr, te = h1_split(a.order, seed=0)
        print(f"\n=== {name} / {assay} ===")
        print(f"  {len(a):,} variants; cached split is {len(tr)} + {len(te):,}")
        D, vocab = _design(a.mutant)
        print(f"  {len(vocab)} distinct substitutions across the library")

        for bk, path in BACKBONES.items():
            if not path.exists():
                print(f"  {bk}: {path} missing, skipped")
                continue
            with np.load(path, allow_pickle=True) as z:
                if f"{assay}/tr" not in z.files:
                    print(f"  {bk}: no scores for {assay}, skipped")
                    continue
                s_tr, s_te = z[f"{assay}/tr"], z[f"{assay}/te"]
            known = np.concatenate([tr, te])
            y = np.concatenate([s_tr, s_te])
            # per-substitution terms, from the variants whose score is cached
            coef, *_ = np.linalg.lstsq(D[known].toarray(), y, rcond=None)
            fit = D[known] @ coef
            resid = float(np.abs(fit - y).max())
            full = np.asarray(D @ coef).ravel()
            print(f"  {bk:7s} max |residual| {resid:.2e} over {len(known):,} cached "
                  f"scores; rho vs fitness {spearmanr(full, a.score).statistic:+.3f}")
            if resid > MAX_RESIDUAL:
                raise ValueError(
                    f"{assay}/{bk}: the cached masked-marginal scores are NOT an "
                    f"additive sum over substitutions (max residual {resid:.3e} > "
                    f"{MAX_RESIDUAL:.0e}). Extending them this way would be wrong, so "
                    "nothing is written. Recompute the prior with "
                    "scripts/zeroshot_baseline.py instead."
                )
            saved[f"{assay}/{bk}"] = full.astype(np.float64)
            saved[f"{assay}/{bk}_residual"] = np.float64(resid)

        # the published priors: already complete here, but additivity-checked so the
        # same route can price a library ProteinGym only partly covers
        if PGYM.exists():
            with np.load(PGYM, allow_pickle=True) as z:
                A = D.toarray()
                for col in PUBLISHED:
                    key = f"{assay}/{col}"
                    if key not in z.files:
                        continue
                    y = z[key]
                    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
                    r = float(np.abs(A @ coef - y).max())
                    ok = r <= MAX_RESIDUAL
                    print(f"  {col:26s} additive: {'YES' if ok else 'no '} "
                          f"(max |resid| {r:.2e}, sd {y.std():.2f})")
                    saved[f"{assay}/{col}"] = y.astype(np.float64)
                    saved[f"{assay}/{col}_residual"] = np.float64(r)
        saved[f"{assay}/vocab"] = np.array(vocab)

    if not saved:
        raise RuntimeError("no priors written")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT, **saved)
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
