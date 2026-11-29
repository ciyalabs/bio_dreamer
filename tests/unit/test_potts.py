"""Step 5.1: the synthetic landscape must be exactly what it claims to be.

Phase 5's whole value is that the ground truth is exact. A Potts landscape that
is subtly not the model it says it is would move every planner result in Phase 5
and nobody would see it, because there is no independent measurement to disagree
with. So these tests check the arithmetic against hand-computed values and the
additive limit against the additive null, rather than checking that the numbers
are finite and plausible — which is the mistake that let a broken DDPM sampler
reach a GPU run earlier in this project.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from biodreamer.eval.baselines import AdditiveNull
from biodreamer.eval.decompose import walsh_variance_by_order
from biodreamer.eval.potts import MAX_ENUMERATED, PottsLandscape, centre_couplings


def _raw_potts(n: int = 5, a: int = 3, seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Uncentred parameters, as a SLIP file or a naive draw would give them."""
    rng = np.random.default_rng(seed)
    h = rng.normal(size=(n, a))
    J = np.zeros((n, n, a, a))
    for i in range(n):
        for j in range(i + 1, n):
            b = rng.normal(size=(a, a))
            J[i, j], J[j, i] = b, b.T
    return h, J


def test_centring_does_not_move_a_single_sequence():
    """It is a reparameterisation. If it changes any fitness it is a bug, not a choice."""
    h, J = _raw_potts()
    alpha = tuple("ACD")
    raw = PottsLandscape("raw", alpha, h, J, "AAAAA")
    ctr = PottsLandscape("ctr", alpha, *centre_couplings(h, J), wild_type="AAAAA")
    seqs = raw.enumerate_sequences()
    assert np.allclose(raw.fitness_many(seqs), ctr.fitness_many(seqs), atol=1e-12)


def test_centring_actually_removes_the_additive_part_of_the_couplings():
    h, J = _raw_potts()
    _, Jc = centre_couplings(h, J)
    for i in range(5):
        for j in range(i + 1, 5):
            assert np.allclose(Jc[i, j].mean(axis=1), 0.0, atol=1e-12), (i, j)
            assert np.allclose(Jc[i, j].mean(axis=0), 0.0, atol=1e-12), (i, j)


def _hand_built() -> PottsLandscape:
    """Two sites, two residues, every parameter chosen so fitness is checkable by hand."""
    field = np.array([[1.0, 2.0], [10.0, 20.0]])
    coupling = np.zeros((2, 2, 2, 2))
    coupling[0, 1] = np.array([[100.0, 200.0], [300.0, 400.0]])
    coupling[1, 0] = coupling[0, 1].T
    return PottsLandscape("hand", ("A", "C"), field, coupling, "AA")


def test_fitness_is_the_potts_sum_and_counts_each_pair_once():
    p = _hand_built()
    # AA: h[0,A]=1 + h[1,A]=10 + J[0,1,A,A]=100
    assert p.fitness("AA") == pytest.approx(111.0)
    # AC: 1 + 20 + J[0,1,A,C]=200
    assert p.fitness("AC") == pytest.approx(221.0)
    # CA: 2 + 10 + J[0,1,C,A]=300
    assert p.fitness("CA") == pytest.approx(312.0)
    # CC: 2 + 20 + J[0,1,C,C]=400
    assert p.fitness("CC") == pytest.approx(422.0)


def test_a_pair_is_not_counted_twice():
    """The symmetric store plus a naive double sum is the obvious way to get 2x."""
    p = _hand_built()
    # If the coupling term were double counted, AA would be 1 + 10 + 200 = 211.
    assert p.fitness("AA") != pytest.approx(211.0)


def test_zero_coupling_is_EXACTLY_additive_which_is_the_control_the_sweep_rests_on():
    """At strength 0 the additive null must be perfect, not merely good.

    Every planning margin in Phase 5 is read against this point. If the
    "additive" end of the ruggedness sweep is not actually additive, a margin
    measured there is not a margin over nothing.
    """
    p = PottsLandscape.random(n_sites=6, n_residues=2, coupling_strength=0.0, seed=3)
    ls = p.to_landscape()
    r2 = AdditiveNull().fit(ls).r2(ls)
    assert r2 == pytest.approx(1.0, abs=1e-9)

    # and the exact decomposition agrees: all variance sits at order 1
    frac = walsh_variance_by_order(ls.fitness, ls.n_sites)
    assert frac[1] == pytest.approx(1.0, abs=1e-9)
    assert sum(v for k, v in frac.items() if k >= 2) == pytest.approx(0.0, abs=1e-9)


def test_raising_the_knob_raises_MEASURED_epistasis_not_just_the_knob():
    """The knob is an input; the x-axis of every result is this measurement."""
    seen = []
    for k in (0.0, 0.5, 1.0, 2.0, 4.0):
        p = PottsLandscape.random(n_sites=6, n_residues=2, coupling_strength=k, seed=7)
        frac = walsh_variance_by_order(p.to_landscape().fitness, 6)
        seen.append(sum(v for o, v in frac.items() if o >= 2))
    assert seen[0] == pytest.approx(0.0, abs=1e-9)
    assert all(b > a for a, b in zip(seen, seen[1:])), seen
    # a Potts model has only pair terms, so order >= 3 variance must be zero
    frac = walsh_variance_by_order(
        PottsLandscape.random(n_sites=6, n_residues=2, coupling_strength=4.0, seed=7)
        .to_landscape()
        .fitness,
        6,
    )
    assert sum(v for o, v in frac.items() if o >= 3) == pytest.approx(0.0, abs=1e-9)


def test_the_coupling_radius_really_limits_which_pairs_interact():
    """The registered 'tunable epistatic horizon'. r=1 must leave distant pairs free."""
    p = PottsLandscape.random(n_sites=8, n_residues=2, coupling_strength=2.0, coupling_radius=1, seed=1)
    for i in range(8):
        for j in range(8):
            if abs(i - j) > 1:
                assert np.allclose(p.coupling[i, j], 0.0), (i, j)
    near = p.coupling[0, 1]
    assert not np.allclose(near, 0.0)


def test_coupling_is_symmetric_so_site_order_cannot_matter():
    p = PottsLandscape.random(n_sites=5, n_residues=3, coupling_strength=1.5, seed=11)
    for i in range(5):
        assert np.allclose(p.coupling[i, i], 0.0)
        for j in range(5):
            assert np.allclose(p.coupling[i, j], p.coupling[j, i].T), (i, j)


def test_enumeration_order_matches_the_hypercube_corner_convention():
    """walsh_variance_by_order documents a bit order; to_landscape must emit it.

    Getting this wrong permutes the landscape, which leaves the variance
    decomposition finite and wrong rather than raising.
    """
    p = PottsLandscape.random(n_sites=3, n_residues=2, coupling_strength=1.0, seed=0)
    ls = p.to_landscape()
    a0, a1 = p.alphabet
    for k, seq in enumerate(ls.sequences()):
        for i in range(3):
            bit = (k >> (3 - 1 - i)) & 1
            assert seq[i] == (a1 if bit else a0), (k, seq, i)


def test_the_table_and_the_function_agree_everywhere():
    p = PottsLandscape.random(n_sites=4, n_residues=3, coupling_strength=1.0, seed=5)
    ls = p.to_landscape()
    assert np.allclose(ls.fitness, [p.fitness(s) for s in ls.sequences()])
    seq, val = p.global_optimum()
    assert val == pytest.approx(ls.fitness.max())
    assert p.fitness(seq) == pytest.approx(val)


def test_enumeration_refuses_rather_than_exhausting_memory():
    p = PottsLandscape.random(n_sites=10, n_residues=20, coupling_strength=1.0, seed=0)
    assert p.n_residues**p.n_sites > MAX_ENUMERATED
    with pytest.raises(ValueError, match="MAX_ENUMERATED"):
        p.enumerate_sequences()
    # but the function form still answers, which is the point of having both
    assert np.isfinite(p.fitness("A" * 10))


def test_the_same_seed_gives_the_same_landscape():
    a = PottsLandscape.random(n_sites=5, n_residues=2, coupling_strength=1.0, seed=42)
    b = PottsLandscape.random(n_sites=5, n_residues=2, coupling_strength=1.0, seed=42)
    c = PottsLandscape.random(n_sites=5, n_residues=2, coupling_strength=1.0, seed=43)
    assert np.allclose(a.field, b.field) and np.allclose(a.coupling, b.coupling)
    assert not np.allclose(a.field, c.field)


def test_bad_shapes_are_rejected_at_construction():
    field = np.zeros((3, 2))
    good = np.zeros((3, 3, 2, 2))
    with pytest.raises(ValueError, match="alphabet"):
        PottsLandscape("x", ("A",), field, good, "AAA")
    with pytest.raises(ValueError, match="coupling must be"):
        PottsLandscape("x", ("A", "C"), field, np.zeros((3, 3, 2, 3)), "AAA")
    with pytest.raises(ValueError, match="wild type has"):
        PottsLandscape("x", ("A", "C"), field, good, "AA")
    with pytest.raises(ValueError, match="outside the alphabet"):
        PottsLandscape("x", ("A", "C"), field, good, "AAZ")


def _epistatic_fraction(d: int, k: float, seed: int) -> float:
    p = PottsLandscape.random(n_sites=d, n_residues=2, coupling_strength=k, seed=seed)
    frac = walsh_variance_by_order(p.to_landscape().fitness, d)
    return sum(v for o, v in frac.items() if o >= 2)


def test_normalisation_keeps_the_knob_comparable_across_dimensions_IN_EXPECTATION():
    """Without it the horizon sweep would confound ruggedness with dimension.

    Averaged over seeds, not on one draw: see the next test for why.
    """
    eps = {d: float(np.mean([_epistatic_fraction(d, 2.0, s) for s in range(24)])) for d in (4, 6, 8, 10)}
    spread = max(eps.values()) - min(eps.values())
    assert spread < 0.12, eps


def test_ONE_DRAW_is_a_bad_measure_of_ruggedness_AT_EVERY_DIMENSION():
    """`coupling_strength` does not control ruggedness tightly enough to plot against.

    Measured: at a fixed knob of 2.0 the realised epistatic fraction has sd
    0.11-0.14 across 24 seeds at d = 4, 6, 8 and 10 alike -- so two draws at the
    same knob can differ in ruggedness by more than three knob settings apart.
    My first guess was that this was the small number of coupling blocks at
    d = 4; it is not, the spread is just as wide at d = 10, so it is the
    normalisation and not the pair count.

    This is why `calibrated_to` exists and why no Phase 5 result plots against
    the knob. Pinned because the tempting shortcut -- one landscape per knob
    setting, knob on the x-axis -- produces a scatter that looks like a finding
    and is mostly draw noise.
    """
    for d in (4, 6, 8, 10):
        spread = float(np.std([_epistatic_fraction(d, 2.0, s) for s in range(24)]))
        assert spread > 0.08, (d, spread)


def test_calibration_hits_the_requested_ruggedness_exactly():
    """The knob is nominal; this is the one that is actually the x-axis."""
    for target in (0.0, 0.05, 0.2, 0.5, 0.8):
        for seed in (0, 1, 2):
            p = PottsLandscape.random(n_sites=8, n_residues=2, coupling_strength=1.0, seed=seed)
            q = p.calibrated_to(target)
            frac = walsh_variance_by_order(q.to_landscape().fitness, 8)
            got = sum(v for o, v in frac.items() if o >= 2)
            assert got == pytest.approx(target, abs=1e-9), (target, seed, got)


def test_calibration_changes_only_the_couplings():
    p = PottsLandscape.random(n_sites=6, n_residues=2, coupling_strength=1.0, seed=4)
    q = p.calibrated_to(0.3)
    assert np.allclose(p.field, q.field)
    assert q.wild_type == p.wild_type
    # still a valid symmetric Potts model, not just a rescaled table
    for i in range(6):
        for j in range(6):
            assert np.allclose(q.coupling[i, j], q.coupling[j, i].T)


def test_calibration_refuses_what_it_cannot_do_exactly():
    b = PottsLandscape.random(n_sites=4, n_residues=2, coupling_strength=1.0, seed=0)
    with pytest.raises(ValueError, match="must be in"):
        b.calibrated_to(1.0)


def test_the_variance_split_agrees_with_the_exact_walsh_decomposition():
    """`variance_split` generalises calibration past binary; on binary it must
    reproduce the Walsh answer exactly, or the generalisation is a new bug."""
    for seed in (0, 1, 2):
        p = PottsLandscape.random(n_sites=8, n_residues=2, coupling_strength=1.5, seed=seed)
        v1, v2 = p.variance_split()
        frac = walsh_variance_by_order(p.to_landscape().fitness, 8)
        assert v2 / (v1 + v2) == pytest.approx(
            sum(v for o, v in frac.items() if o >= 2), abs=1e-9
        ), seed


def test_calibration_works_on_a_twenty_letter_alphabet():
    """The real assays are 4 sites x 20 residues, and matching their measured
    ruggedness is the whole reason this is not restricted to binary."""
    for target in (0.3, 0.5, 0.75, 0.95):
        p = PottsLandscape.random(n_sites=4, n_residues=20, coupling_strength=1.0, seed=0)
        q = p.calibrated_to(target)
        v1, v2 = q.variance_split()
        assert v2 / (v1 + v2) == pytest.approx(target, abs=1e-9), target
        # and it matches what an additive fit actually sees
        ls = q.to_landscape()
        add_r2 = AdditiveNull().fit(ls).r2(ls)
        assert add_r2 == pytest.approx(1.0 - target, abs=0.02), (target, add_r2)


# --------------------------------------------------------------------------- #
# The SLIP loader. Its conventions are not the obvious ones and an earlier
# version of it guessed them wrong, so it is checked against SLIP's own code.
# --------------------------------------------------------------------------- #

SLIP_FIXTURE = Path("data/raw/slip/repo/test_data/fakepdb_model_state_dict.npz")


@pytest.mark.skipif(not SLIP_FIXTURE.exists(), reason="SLIP repo not cloned")
def test_the_slip_loader_reproduces_slips_own_energy():
    """Cross-checked against `potts_model._potts_energy`, reimplemented here.

    SLIP negates both arrays (Mogwai stores logits) and stores `weight` as
    (i, a, j, b) rather than (i, j, a, b). Getting either wrong yields a
    landscape that is finite, plausible and silently not the model in the file.
    """
    with np.load(SLIP_FIXTURE) as d:
        bias = -1.0 * np.asarray(d["bias"], float)
        w = -1.0 * np.asarray(d["weight"], float)
    H = np.moveaxis(w, [0, 1, 2, 3], [0, 2, 1, 3])  # load_from_mogwai_npz
    L, A = bias.shape

    p = PottsLandscape.from_slip_npz(SLIP_FIXTURE)
    assert p.n_sites == L and p.n_residues == A

    # SLIP: linear = field . x ; quadratic = 0.5 * x' H x   (scales both 1.0)
    def slip_energy(idx: np.ndarray) -> float:
        onehot = np.zeros((L, A))
        onehot[np.arange(L), idx] = 1.0
        lin = np.einsum("ij,ij->", bias, onehot)
        quad = 0.5 * np.einsum("ijkl,ik,jl->", H, onehot, onehot)
        return float(lin + quad)

    # the loader reindexes residues so index 0 is the wild type at each site
    with np.load(SLIP_FIXTURE) as d:
        wt_full = np.asarray(d["query_seq"], int)
    sel = np.array([[wt_full[i]] + [r for r in range(A) if r != wt_full[i]] for i in range(L)])

    for seq in p.enumerate_sequences():
        local = [p.alphabet.index(c) for c in seq]
        idx = np.array([sel[i][local[i]] for i in range(L)])
        assert p.fitness(seq) == pytest.approx(slip_energy(idx), abs=1e-9), seq


@pytest.mark.skipif(not SLIP_FIXTURE.exists(), reason="SLIP repo not cloned")
def test_the_slip_wild_type_is_residue_zero_everywhere():
    p = PottsLandscape.from_slip_npz(SLIP_FIXTURE)
    assert p.wild_type == p.alphabet[0] * p.n_sites


@pytest.mark.skipif(not SLIP_FIXTURE.exists(), reason="SLIP repo not cloned")
def test_freezing_a_site_is_exact_not_a_truncation():
    """A frozen partner contributes a FIELD on the mutable sites, not a constant.

    Dropping it would change which sequence is optimal, which is the whole point
    of the sub-landscape.
    """
    full = PottsLandscape.from_slip_npz(SLIP_FIXTURE)
    sub = PottsLandscape.from_slip_npz(SLIP_FIXTURE, sites=[0, 1])
    # every sequence of the sub-landscape, with site 2 held at its wild type
    for seq in sub.enumerate_sequences():
        same = full.fitness(seq + full.wild_type[2])
        assert sub.fitness(seq) == pytest.approx(same, abs=1e-9), seq


@pytest.mark.skipif(not SLIP_FIXTURE.exists(), reason="SLIP repo not cloned")
def test_the_loader_rejects_a_file_in_the_wrong_format():
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        bad = Path(td) / "bad.npz"
        np.savez(bad, h=np.zeros((3, 2)), J=np.zeros((3, 3, 2, 2)))
        with pytest.raises(KeyError, match="missing"):
            PottsLandscape.from_slip_npz(bad)
