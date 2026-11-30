"""Phase 6's join: a held-out landscape beside the features a surrogate can read.

A `Landscape` carries genotypes and measured fitness. A surrogate needs protein
sequences, a frozen embedding, and a zero-shot prior. Nothing in the project
connected the two, because Phase 1 only ever needed the fitness column and Phase 2
only ever needed ProteinGym.

The connection is not free of risk, which is why it lives here with a test rather
than inline in a script. Three of the five held-out landscapes appear in ProteinGym
under names that do not resemble them -- GB1 is `SPG1_STRSG_Wu_2016`, ParD2 and
ParD3 are both `F7YBW8_MESOW_*` -- and the firewall registry records those pairings
from an mmseqs identity search, not from the measurements. `load_campaign` checks
the pairing against the fitness columns themselves and refuses to return features
if they disagree, because a silently wrong join would make every Phase 6 number on
that landscape void while looking perfectly healthy.

Two landscapes are deliberately absent:

  TEV, TrpB4   no cached embedding exists; they are not in ProteinGym at all and
               have never been encoded. Blocked on an encode, not on this module.
  ParD2        its variable positions are unknown (see `VARIABLE_POSITIONS`), so
               its variants cannot be spliced into a protein and cannot be encoded
               even with a GPU.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from biodreamer.eval.landscape import Landscape

SSMULA = Path("data/raw/ssmula/extracted/data")
POOLED = Path("data/processed/pooled_cache")
PRIORS = Path("data/processed/pgym_priors.npz")

# The registered prior mean (PREREGISTRATION.md, 2026-11-28 amendment): the
# alignment-based MSA Transformer ensemble, read from ProteinGym's own archive.
PRIOR_COLUMN = "MSA_Transformer_ensemble"
# The embedding backbone Kermut specifies and the one H1 was read on.
EMBED_BACKBONE = "facebook_esm2_t33_650M_UR50D"

# landscape -> (SSMuLA csv, ProteinGym assay holding the same experiment)
#
# ParD3 is NOT here, and the reason is worth stating because the firewall's identity
# search makes it look available. Both F7YBW8_MESOW assays are the ParD3 protein at
# identity 1.000, so they are correctly banned from training -- but neither is the
# three-site combinatorial library SSMuLA ships. `Ding_2023` varies 10 positions and
# runs to order 10; `Aakre_2015` varies 4 and is sparse at every order. SSMuLA's
# ParD3 is a near-complete 20^3 over three sites, and no ProteinGym assay contains
# it. Holding out the right protein is not the same as having encoded the right
# library, and only the second one makes a landscape scoreable.
SOURCES = {
    "GB1": ("GB1/fitness_landscape/GB1.csv", "SPG1_STRSG_Wu_2016"),
}

# A join whose two fitness columns measure the same thing must agree essentially
# perfectly; they are the same published experiment. 0.999 leaves room for a
# rounding difference in the shipped files and nothing else.
MIN_JOIN_RHO = 0.999


@dataclass(frozen=True)
class Campaign:
    """One held-out landscape with everything a Phase 6 surrogate needs to score it.

    Every array is aligned to `landscape.variants`, so a model fitted on row
    indices can be read straight back onto genotypes and fitness.
    """

    name: str
    assay: str
    landscape: Landscape
    # Features are indexed by POSITION WITHIN `feat_rows`, not by landscape row.
    # `emb[k]` describes `landscape.variants[feat_rows[k]]`. The indirection exists
    # because ProteinGym stores only mutants: the wild type is in the landscape, is
    # needed as the reference point for every gain and margin, and has no cached
    # embedding. Padding its row with zeros would put a fabricated feature vector
    # three substitutions from everything the planner looks at, so there is no row
    # for it at all and callers cannot read one by accident.
    feat_rows: np.ndarray  # (m,) landscape row per feature row, m <= landscape.n
    emb: np.ndarray        # (m, 1280) frozen mean-pooled embedding
    f0: np.ndarray         # (m,) zero-shot prior, the registered PRIOR_COLUMN
    mutant: np.ndarray     # (m,) ProteinGym substitution strings, for k_struct
    assay_rows: np.ndarray # (m,) row in the ProteinGym assay, for any per-variant table
    wt_sequence: str       # the ProteinGym construct's wild-type protein
    sites: tuple[int, ...]   # 1-based variable positions in the ProteinGym construct
    join_rho: float        # Spearman between the two independent fitness columns
    dropped: int           # landscape variants with no cached embedding

    def __len__(self) -> int:
        return self.landscape.n

    def feature_index(self) -> np.ndarray:
        """Landscape row -> feature row, or -1 where there is none."""
        out = np.full(self.landscape.n, -1, dtype=np.int64)
        out[self.feat_rows] = np.arange(len(self.feat_rows))
        return out

    def training_rows(self) -> np.ndarray:
        """Feature rows of the complete single-mutant scan.

        This is the training set the Phase 6 allocation fixes. The wild type is
        bought with one oracle read and used as the reference point rather than as
        a training example, because it has no feature row -- so a campaign at
        budget B spends `1 + len(training_rows())` reads before it proposes
        anything, and every baseline in the H4 comparison pays the same.
        """
        order = self.landscape.order()[self.feat_rows]
        return np.flatnonzero(order == 1)


def _variable_sites(mutant: np.ndarray, order: np.ndarray) -> tuple[int, ...]:
    """The construct positions the library varies, read off its single mutants."""
    singles = mutant[order == 1]
    if len(singles) == 0:
        raise ValueError("assay has no single mutants; cannot locate the sites")
    return tuple(sorted({int(str(m)[1:-1]) for m in singles}))


def _revert(sequence: str, mutant: str) -> str:
    """Undo one variant's substitutions, recovering the construct's wild type.

    "D266A" says residue 266 is D in the wild type and A here, so reverting is a
    character write. Checked against a second variant by the caller, because a
    single variant with a malformed string would yield a plausible wrong protein.
    """
    chars = list(sequence)
    for tok in str(mutant).split(":"):
        tok = tok.strip()
        if not tok:
            continue
        pos = int(tok[1:-1]) - 1
        if chars[pos] != tok[-1]:
            raise ValueError(
                f"{tok}: sequence has {chars[pos]!r} at position {pos + 1}, not "
                f"{tok[-1]!r} -- the mutant string and the sequence disagree"
            )
        chars[pos] = tok[0]
    return "".join(chars)


def _wt_residue(mutant: np.ndarray, order: np.ndarray, pos: int) -> str:
    """The wild-type residue at `pos`, read off the single mutants that target it."""
    at = {
        str(m)[0] for m in mutant[order == 1] if int(str(m)[1:-1]) == pos
    }
    if len(at) != 1:
        raise ValueError(
            f"single mutants at position {pos} disagree on the wild-type residue: {at}"
        )
    return at.pop()


def load_campaign(name: str) -> Campaign:
    """Join a held-out landscape to its cached features, or refuse to.

    Raises rather than warning on every failure mode. A missing cache, a site list
    that does not spell the wild type, or two fitness columns that disagree are all
    reasons to have no result instead of a wrong one.
    """
    if name not in SOURCES:
        raise KeyError(
            f"no feature join for {name!r}; available: {sorted(SOURCES)}. "
            "TEV and TrpB4 have never been encoded; ParD2's variable positions are "
            "unknown, so it cannot be encoded at all."
        )
    # imported here: biodreamer must not require the ProteinGym zip to be present
    from biodreamer.protein_dreamer.cache import sequence_hash
    from biodreamer.reward.data import load_assay

    csv, assay = SOURCES[name]
    ls = Landscape.from_csv(SSMULA / csv, name=name)
    a = load_assay(assay)

    wt_candidates = {
        _revert(a.sequence[i], a.mutant[i])
        for i in range(0, len(a), max(1, len(a) // 60))
    }
    if len(wt_candidates) != 1:
        raise ValueError(
            f"{assay}: reverting spaced-out variants gave {len(wt_candidates)} "
            "distinct wild types"
        )
    wt_sequence = wt_candidates.pop()

    sites = _variable_sites(a.mutant, a.order)
    if len(sites) != ls.n_sites:
        raise ValueError(
            f"{name}: {assay} varies {len(sites)} positions {sites} but the "
            f"landscape has {ls.n_sites} sites"
        )
    at = [p - 1 for p in sites]
    geno = np.array(["".join(s[i] for i in at) for s in a.sequence])

    cache = POOLED / f"{EMBED_BACKBONE}__{assay}.npz"
    if not cache.exists():
        raise FileNotFoundError(f"{cache} missing -- run scripts/encode_corpus.py")
    with np.load(cache, allow_pickle=True) as z:
        row = {k: i for i, k in enumerate(z["keys"])}
        emb_all = z["emb"]
    with np.load(PRIORS, allow_pickle=True) as z:
        key = f"{assay}/{PRIOR_COLUMN}"
        if key not in z.files:
            raise KeyError(f"{PRIORS} has no {key}")
        f0_all = z[key].astype(np.float64)
    if len(f0_all) != len(a):
        raise ValueError(
            f"{assay}: prior has {len(f0_all)} rows for {len(a)} assay variants"
        )

    # assay row per landscape genotype, keeping only variants whose embedding is cached
    assay_row: dict[str, int] = {}
    for i, g in enumerate(geno):
        h = sequence_hash(a.sequence[i])
        if h in row:
            assay_row.setdefault(g, i)
    seqs = np.array(ls.sequences())
    is_wt = seqs == ls.wild_type
    if not is_wt.any():
        raise ValueError(f"{name}: the wild type {ls.wild_type!r} is not in the landscape")
    featured = np.array([g in assay_row for g in seqs], dtype=bool)
    if not featured.any():
        raise ValueError(f"{name}: no landscape genotype matched {assay}")
    # The site list is checked against the wild type rather than assumed: a wrong
    # list still produces a dense, healthy-looking join of the wrong genotypes. A
    # substitution string "D266A" names the wild-type residue at 266 in its first
    # character, so the assay states the wild type and does not have to contain it.
    wt_spelled = "".join(_wt_residue(a.mutant, a.order, p) for p in sites)
    if wt_spelled != ls.wild_type:
        raise ValueError(
            f"{name}: {assay}'s single mutants spell a wild type of {wt_spelled!r} at "
            f"positions {sites}, but the landscape's is {ls.wild_type!r} -- the site "
            "list and the landscape disagree"
        )

    keep = featured | is_wt
    dropped = int((~keep).sum())
    sub = ls.subset(keep, suffix="encoded") if dropped else ls
    sub = Landscape(name, sub.variants, sub.fitness, ls.wild_type)

    sub_seqs = np.array(sub.sequences())
    feat_rows = np.flatnonzero(np.array([g in assay_row for g in sub_seqs]))
    idx = np.array([assay_row[g] for g in sub_seqs[feat_rows]])
    rho = float(spearmanr(sub.fitness[feat_rows], a.score[idx]).statistic)
    if not np.isfinite(rho) or rho < MIN_JOIN_RHO:
        raise ValueError(
            f"{name}: SSMuLA fitness and {assay} DMS_score agree at only "
            f"rho={rho:.4f} (< {MIN_JOIN_RHO}). The two files are supposed to be the "
            "same experiment, so the join is wrong and no Phase 6 number may be "
            "computed from it."
        )
    return Campaign(
        name=name,
        assay=assay,
        landscape=sub,
        feat_rows=feat_rows,
        emb=emb_all[[row[sequence_hash(a.sequence[i])] for i in idx]],
        f0=f0_all[idx],
        mutant=a.mutant[idx],
        assay_rows=idx,
        wt_sequence=wt_sequence,
        sites=sites,
        join_rho=rho,
        dropped=dropped,
    )
