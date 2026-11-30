"""Phase 6's feature join — the pieces that would be silent if they were wrong.

A wrong join does not crash. It returns a dense, healthy-looking array of the wrong
genotypes' embeddings and every Phase 6 number computed from it is void while
looking fine. These tests pin the four ways that can happen.

The two tests that read the real cache are skipped when it is absent, so the suite
still runs on a machine without the 4.4 GB of embeddings.
"""

from __future__ import annotations

import numpy as np
import pytest

from biodreamer.eval import campaign as C


def test_the_wild_type_is_read_from_the_mutant_strings_not_from_a_wild_type_row():
    """ProteinGym stores only mutants, so the wild type must be inferred.

    `_wt_residue` exists because the 2026-11-30 join attempt failed on exactly this:
    the first version demanded a wild-type row in the assay, and GB1's assay has
    none -- its order histogram starts at 1.
    """
    mutant = np.array(["D266A", "D266W", "G267A", "V280L"])
    order = np.array([1, 1, 1, 1])
    assert C._wt_residue(mutant, order, 266) == "D"
    assert C._wt_residue(mutant, order, 267) == "G"
    assert C._wt_residue(mutant, order, 280) == "V"


def test_disagreeing_single_mutants_are_an_error_not_a_majority_vote():
    mutant = np.array(["D266A", "E266W"])
    order = np.array([1, 1])
    with pytest.raises(ValueError, match="disagree on the wild-type residue"):
        C._wt_residue(mutant, order, 266)


def test_reverting_checks_the_sequence_instead_of_trusting_the_mutant_string():
    # "A1C" says position 1 is A in the wild type and C in this variant, so a
    # sequence that does not read C there is not the variant the string describes.
    assert C._revert("CDG", "A1C:A2D") == "AAG"
    with pytest.raises(ValueError, match="disagree"):
        C._revert("AAG", "A1C")


def test_variable_sites_need_single_mutants():
    with pytest.raises(ValueError, match="no single mutants"):
        C._variable_sites(np.array(["A1C:A2D"]), np.array([2]))


def test_an_unjoinable_landscape_names_WHY_rather_than_returning_nothing():
    """ParD3 and TEV fail for different reasons and the message has to say which."""
    with pytest.raises(KeyError) as e:
        C.load_campaign("TEV")
    msg = str(e.value)
    assert "never been encoded" in msg
    assert "ParD2" in msg  # the third, distinct reason


def test_pard3_is_absent_because_proteingym_has_the_protein_not_the_library():
    """The firewall bans F7YBW8 at identity 1.000, which makes ParD3 look available.

    It is not: neither F7YBW8 assay is SSMuLA's three-site combinatorial library.
    Holding out the right protein is not the same as having encoded the right
    library, and only the second makes a landscape scoreable.
    """
    assert "ParD3" not in C.SOURCES
    assert "ParD2" not in C.SOURCES


@pytest.mark.skipif(
    not (C.POOLED / f"{C.EMBED_BACKBONE}__SPG1_STRSG_Wu_2016.npz").exists(),
    reason="pooled embedding cache not present",
)
def test_the_gb1_join_is_exact_and_the_features_line_up_with_the_fitness():
    camp = C.load_campaign("GB1")
    ls = camp.landscape
    # the firewall recorded identity 1.000 from a homology search; this is the
    # same claim checked against the measurements
    assert camp.join_rho >= C.MIN_JOIN_RHO
    assert camp.sites == (265, 266, 267, 280)
    assert ls.wild_type == "VDGV"
    assert "".join(camp.wt_sequence[p - 1] for p in camp.sites) == "VDGV"

    # features are addressed through feat_rows, and the wild type has none
    assert len(camp.emb) == len(camp.feat_rows) == len(camp.f0) == len(camp.mutant)
    fi = camp.feature_index()
    wt_row = int(np.flatnonzero(np.array(ls.sequences()) == ls.wild_type)[0])
    assert fi[wt_row] == -1, "the wild type must not acquire a fabricated feature row"
    assert (fi[camp.feat_rows] == np.arange(len(camp.feat_rows))).all()

    # every feature row's genotype is reproducible from its own mutant string
    rng = np.random.default_rng(0)
    for k in rng.choice(len(camp.feat_rows), 50, replace=False):
        geno = "".join(ls.variants[camp.feat_rows[k]])
        full = list(camp.wt_sequence)
        for tok in str(camp.mutant[k]).split(":"):
            full[int(tok[1:-1]) - 1] = tok[-1]
        assert "".join(full[p - 1] for p in camp.sites) == geno


@pytest.mark.skipif(
    not (C.POOLED / f"{C.EMBED_BACKBONE}__SPG1_STRSG_Wu_2016.npz").exists(),
    reason="pooled embedding cache not present",
)
def test_the_training_set_is_the_SCAN_and_excludes_the_wild_type():
    """The registered allocation: the complete single-mutant scan, nothing else.

    This is also the test that catches an under-encoded cache. Before the
    2026-11-30 top-up only 13 of GB1's 76 singles had embeddings, because the cache
    was built for H1's split -- 300 sampled order<=2 variants plus all of order>=3 --
    and Phase 6 trains on precisely the part H1 did not need.
    """
    camp = C.load_campaign("GB1")
    tr = camp.training_rows()
    order = camp.landscape.order()[camp.feat_rows]
    assert (order[tr] == 1).all()
    assert len(tr) == 19 * camp.landscape.n_sites, (
        f"only {len(tr)} of the 76 single mutants are encoded -- run "
        "scripts/encode_corpus.py --workload phase6-features --pooled"
    )
