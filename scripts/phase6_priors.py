"""Every Phase 6 landscape's zero-shot prior, over its whole library, genotype-keyed.

`f0` was fixed on 2026-11-28 as the MSA Transformer ensemble, read from ProteinGym's
published archive. That archive covers ProteinGym assays only, so the registered
prior does not exist for TEV or TrpB4 at all and covers ParD3's library only in
part. PREREGISTRATION.md's Phase 6 addendum registers the substitution -- the
masked-marginal prior this project can compute -- and requires its cost to be
measured on GB1, where both exist.

Everything here rests on one measured fact: **these priors are sums of one
per-substitution term.** On GB1's 149,360 variants a 76-term additive model
reproduces the published scores to machine precision:

    MSA_Transformer_ensemble  1.1e-13      EVE_ensemble    1.6e+00
    GEMME                     1.3e-13      TranceptEVE_L   6.3e-03
    ESM2_650M                 1.1e-13
    masked-marginal esm2      1.2e-13
    masked-marginal saprot    1.3e-13

Two consequences. First, a prior can be *recovered* wherever enough variants are
scored -- GB1's 1,867 uncached scores come out of a least-squares solve rather than
a GPU pass, and the residual verifies the scoring rule instead of assuming it.
Second, and this is the part that matters for H4: whatever the surrogate's
prediction takes from `f0` **cannot express epistasis**, and H4 carries
`correlation_with_additive <= 0.95` aimed at exactly that. EVE and TranceptEVE are
the two that are not additive, and neither is the registered prior.

A prior is written only when every substitution in the library is covered. A prior
missing 17 of 57 terms is not a weaker prior, it is a different function on part of
the space, and a GP mean function built from one would be silently wrong.

Run:  .venv/bin/python -I scripts/phase6_priors.py
Out:  data/processed/phase6_priors.npz   (<landscape>/genotype, <landscape>/<prior>)
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zeroshot_baseline import AA, matrix_path  # noqa: E402

from biodreamer.eval.campaign import SOURCES, _mutant_string, _resolve_parent  # noqa: E402
from biodreamer.reward.data import h1_split, load_assay  # noqa: E402

OUT = Path("data/processed/phase6_priors.npz")
PGYM = Path("data/processed/pgym_priors.npz")
CACHED_SCORES = {
    "esm2": Path("data/processed/zeroshot_esm2_masked_marginals.npz"),
    "saprot": Path("data/processed/zeroshot_saprot_masked_marginals.npz"),
}
PUBLISHED = ["MSA_Transformer_ensemble", "GEMME", "EVE_ensemble", "TranceptEVE_L",
             "ESM2_650M"]
# A sum of a few dozen free terms reproducing 10^5 scores either closes to machine
# precision or the rule is not a sum over substitutions. No middle case is useful.
MAX_RESIDUAL = 1e-6


def _design(mutant: np.ndarray) -> tuple[sparse.csr_matrix, list[str]]:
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
        (np.ones(len(rows)), (rows, cols)), shape=(len(mutant), max(len(vocab), 1))
    )
    return D, [k for k, _ in sorted(vocab.items(), key=lambda kv: kv[1])]


def _terms_from_scores(mutant: np.ndarray, score: np.ndarray) -> tuple[dict, float]:
    """Per-substitution terms by least squares, with the residual that licenses it."""
    D, vocab = _design(mutant)
    A = D.toarray()
    coef, *_ = np.linalg.lstsq(A, score, rcond=None)
    resid = float(np.abs(A @ coef - score).max()) if len(score) else float("inf")
    return dict(zip(vocab, coef)), resid


def _terms_from_matrix(mat: np.ndarray, parent: str) -> dict:
    """Per-substitution terms straight out of a masked-marginal (L, 20) matrix."""
    idx = {a: i for i, a in enumerate(AA)}
    out = {}
    for p in range(1, len(parent) + 1):
        ref = parent[p - 1]
        if ref not in idx:
            continue
        for alt in AA:
            if alt == ref:
                continue
            out[f"{ref}{p}{alt}"] = float(mat[p - 1][idx[alt]] - mat[p - 1][idx[ref]])
    return out


def _score(mutant: np.ndarray, terms: dict) -> tuple[np.ndarray, int]:
    """Sum the terms per variant; count variants with a substitution not covered."""
    out = np.zeros(len(mutant))
    missing = 0
    for k, m in enumerate(mutant):
        tot, ok = 0.0, True
        for tok in str(m).split(":"):
            tok = tok.strip()
            if not tok:
                continue
            if tok not in terms:
                ok = False
                break
            tot += terms[tok]
        if ok:
            out[k] = tot
        else:
            missing += 1
            out[k] = np.nan
    return out, missing


def main() -> int:
    saved: dict[str, np.ndarray] = {}
    for name, src in sorted(SOURCES.items()):
        print(f"\n=== {name} ===")
        try:
            parent, sites, ls, _ = _resolve_parent(name, src)
        except Exception as e:                       # noqa: BLE001
            print(f"  cannot resolve the parent: {e}")
            continue
        geno = np.array(ls.sequences())
        mutant = np.array([_mutant_string(g, parent, sites) for g in geno])
        need = {t for m in mutant for t in str(m).split(":") if t}
        print(f"  {ls.n:,} variants, parent L={len(parent)}, {len(need)} substitutions")
        saved[f"{name}/genotype"] = geno

        sources: dict[str, tuple[dict, float, str]] = {}

        # 1. masked-marginal matrices, where a GPU pass has produced one
        for bk in CACHED_SCORES:
            mp = matrix_path(bk)
            if not mp.exists():
                continue
            with np.load(mp) as z:
                key = name if name in z.files else src.mpnn if src.mpnn in z.files else None
                if key is None:
                    continue
                mat = z[key]
            if mat.shape[0] != len(parent):
                print(f"  {bk}: matrix is L={mat.shape[0]} for a {len(parent)}-mer, skipped")
                continue
            sources[bk] = (_terms_from_matrix(mat, parent), 0.0, f"matrix {mp.name}")

        # 2. recovered from a ProteinGym assay's cached per-variant scores
        if src.verify_against:
            assay = src.verify_against
            try:
                a = load_assay(assay)
            except Exception as e:                   # noqa: BLE001
                print(f"  cannot load {assay}: {e}")
                a = None
            if a is not None:
                tr, te = h1_split(a.order, seed=0)
                known = np.concatenate([tr, te])
                for bk, path in CACHED_SCORES.items():
                    if bk in sources or not path.exists():
                        continue
                    with np.load(path, allow_pickle=True) as z:
                        if f"{assay}/tr" not in z.files:
                            continue
                        y = np.concatenate([z[f"{assay}/tr"], z[f"{assay}/te"]])
                    terms, resid = _terms_from_scores(a.mutant[known], y)
                    sources[bk] = (terms, resid, f"lstsq on {assay} ({len(known):,})")
                if PGYM.exists():
                    with np.load(PGYM, allow_pickle=True) as z:
                        for col in PUBLISHED:
                            if f"{assay}/{col}" not in z.files:
                                continue
                            terms, resid = _terms_from_scores(
                                a.mutant, z[f"{assay}/{col}"]
                            )
                            sources[col] = (terms, resid, f"lstsq on {assay}")

        for prior, (terms, resid, how) in sorted(sources.items()):
            cover = len(need & set(terms))
            if resid > MAX_RESIDUAL:
                print(f"  {prior:26s} NOT additive (resid {resid:.2e}) -- skipped, "
                      "extending it this way would compute a different function")
                continue
            if cover < len(need):
                print(f"  {prior:26s} covers {cover}/{len(need)} substitutions "
                      f"-- skipped, a partial prior is a different function, not a "
                      f"weaker one")
                saved[f"{name}/{prior}_coverage"] = np.array([cover, len(need)])
                continue
            vals, missing = _score(mutant, terms)
            assert missing == 0, missing
            r = float(spearmanr(vals, ls.fitness).statistic)
            saved[f"{name}/{prior}"] = vals
            saved[f"{name}/{prior}_residual"] = np.float64(resid)
            print(f"  {prior:26s} complete; rho vs fitness {r:+.3f}   [{how}]")

    if not saved:
        raise RuntimeError("no priors written")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT, **saved)
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
