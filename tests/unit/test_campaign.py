"""Phase 6's feature join — the failures that would otherwise be silent.

A wrong parent or a wrong site list does not crash. It returns a dense,
healthy-looking array of the wrong genotypes' embeddings, and every Phase 6 number
computed from it is void while looking fine. These tests pin each check that stands
between that and a published result.

Tests that read the real caches skip when they are absent, so the suite still runs
on a machine without the 4.4 GB of embeddings.
"""

from __future__ import annotations

import numpy as np
import pytest

from biodreamer.eval import campaign as C

SSMULA_PRESENT = C.SSMULA.exists()
pytestmark = pytest.mark.skipif(not SSMULA_PRESENT, reason="SSMuLA data not downloaded")


def _cache_for(name: str):
    return C.POOLED / f"{C.EMBED_BACKBONE}__{C.SOURCES[name].group}.npz"


def test_pard2_is_permanently_absent_and_the_message_says_why():
    """ParD2 is the one landscape no amount of GPU time recovers.

    Its variable positions are unknown and no ProteinGym assay contains it, so the
    join that resolved ParD3 has nothing to run against. That is a different
    situation from "not encoded yet" and the error has to distinguish them.
    """
    assert "ParD2" not in C.SOURCES
    with pytest.raises(KeyError) as e:
        C.load_campaign("ParD2")
    assert "no ProteinGym assay contains it" in str(e.value)


def test_mutant_strings_name_the_parent_residue_and_skip_unchanged_sites():
    parent = "ACDEFGH"
    sites = (2, 4, 6)
    assert C._mutant_string("CEG", parent, sites) == ""          # the wild type
    assert C._mutant_string("WEG", parent, sites) == "C2W"
    assert C._mutant_string("WYG", parent, sites) == "C2W:E4Y"


@pytest.mark.parametrize("name", sorted(C.SOURCES))
def test_every_registered_parent_spells_its_registered_wild_type(name):
    """The check that would have caught ParD3's wrong site list, run on all four.

    35 increasing triples of the ParD3 parent spell DKE, so this is necessary and
    nowhere near sufficient -- but a site list that fails it is wrong outright, and
    the committed (52, 64, 80) would have passed while being the wrong library.
    """
    from biodreamer.eval.landscape import KNOWN_WILD_TYPES

    parent, sites, ls, full = C._resolve_parent(name, C.SOURCES[name])
    assert "".join(parent[p - 1] for p in sites) == KNOWN_WILD_TYPES[name][0]
    assert ls.wild_type == KNOWN_WILD_TYPES[name][0]
    assert len(full) == ls.n
    assert all(len(s) == len(parent) for s in full[:20])


def test_tev_positions_are_checked_against_its_own_genotype_column():
    """TEV is the only landscape that states its own answer, so it is checked.

    Its FASTA is 236 residues and its `Complete Sequence` column is 233, so splicing
    into the FASTA would be wrong and the positions had to be derived from the
    column. The column also carries a `Sequences` genotype, which makes the
    derivation falsifiable: reading the four positions out of every complete
    sequence has to reproduce it for all 159,132 rows.
    """
    src = C.SOURCES["TEV"]
    parent, sites, ls, full = C._resolve_parent("TEV", src)
    assert sites == (143, 145, 164, 167)
    assert len(parent) == 233
    wrong = C.Source(csv=src.csv, parent="column", positions=(143, 145, 164, 168),
                     mpnn=src.mpnn, group=src.group)
    with pytest.raises(ValueError, match="disagree with the genotype column"):
        C._resolve_parent("TEV", wrong)


@pytest.mark.parametrize("name", sorted(C.SOURCES))
def test_a_landscape_without_features_says_which_script_builds_them(name):
    if _cache_for(name).exists():
        pytest.skip(f"{name} is encoded")
    with pytest.raises((FileNotFoundError, ValueError)) as e:
        C.load_campaign(name)
    assert "phase6" in str(e.value)


@pytest.mark.skipif(not _cache_for("GB1").exists(), reason="GB1 not encoded")
def test_the_gb1_join_is_exact_and_the_features_line_up_with_the_fitness():
    camp = C.load_campaign("GB1")
    ls = camp.landscape
    # the firewall recorded identity 1.000 from a homology search; this is the same
    # claim checked against the measurements, which is the only version of it that
    # could have caught a wrong parent
    assert camp.join_rho is not None and camp.join_rho >= C.MIN_JOIN_RHO
    assert camp.sites == (265, 266, 267, 280)
    assert len(camp.parent) == 448
    assert ls.wild_type == "VDGV"

    assert len(camp.emb) == len(camp.feat_rows) == len(camp.mutant)
    assert all(len(v) == len(camp.feat_rows) for v in camp.priors.values())
    fi = camp.feature_index()
    wt_row = int(np.flatnonzero(np.array(ls.sequences()) == ls.wild_type)[0])
    assert fi[wt_row] == -1, "the wild type must not acquire a fabricated feature row"
    assert (fi[camp.feat_rows] == np.arange(len(camp.feat_rows))).all()

    # a feature row's mutant string must rebuild its own genotype
    rng = np.random.default_rng(0)
    geno = np.array(ls.sequences())
    for k in rng.choice(len(camp.feat_rows), 50, replace=False):
        chars = list(camp.parent)
        for tok in str(camp.mutant[k]).split(":"):
            if tok:
                chars[int(tok[1:-1]) - 1] = tok[-1]
        assert "".join(chars[p - 1] for p in camp.sites) == geno[camp.feat_rows[k]]


@pytest.mark.skipif(not _cache_for("GB1").exists(), reason="GB1 not encoded")
def test_the_training_set_is_the_SCAN_and_excludes_the_wild_type():
    """The registered allocation: the complete single-mutant scan, nothing else.

    This is also the test that catches an under-encoded cache. Before the 2026-11-30
    top-up only 13 of GB1's 76 singles had embeddings, because the cache was built
    for H1's split -- 300 sampled order<=2 variants plus all of order>=3 -- and Phase
    6 trains on precisely the part H1 did not need.
    """
    camp = C.load_campaign("GB1")
    tr = camp.training_rows()
    order = camp.landscape.order()[camp.feat_rows]
    assert (order[tr] == 1).all()
    assert len(tr) == 19 * camp.landscape.n_sites, (
        f"only {len(tr)} of the {19 * camp.landscape.n_sites} single mutants are "
        "encoded -- run scripts/encode_corpus.py --workload phase6-features --pooled"
    )


@pytest.mark.skipif(not C.PRIORS.exists(), reason="priors not built")
def test_a_partial_prior_is_never_written():
    """ParD3's registered prior covers 21 of 57 substitutions, so it must be absent.

    A prior missing two thirds of its terms is not a weaker prior; it is a different
    function on part of the space. Written as a GP mean function it would be silently
    wrong, so `phase6_priors.py` records the coverage and writes nothing.
    """
    with np.load(C.PRIORS, allow_pickle=True) as z:
        keys = set(z.files)
        for k in keys:
            if k.endswith("_coverage"):
                have, want = z[k]
                assert have < want
                assert k[: -len("_coverage")] not in keys
