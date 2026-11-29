"""The collapse probe has to distinguish two things effective rank cannot.

`rank_preserved_vs_input` reads the FLATNESS of the latent's eigenspectrum. Two very
different maps both lower it:

    sharpening   an INVERTIBLE map that rescales directions unevenly. Nothing is lost;
                 a linear decoder undoes it exactly.
    truncation   a map that drops directions. Information is gone and no linear decoder
                 recovers it.

`scripts/collapse_probe.py` exists to tell those apart on real checkpoints. These tests
build both cases synthetically, where the answer is known by construction, and check that
the probe reports them differently. If it cannot separate them here it cannot be trusted
on the checkpoints, and the Step 3.2 argument that rests on it does not stand.
"""

from __future__ import annotations

import numpy as np
import pytest

from biodreamer.world_model.collapse import effective_rank
from scripts.collapse_probe import decodability


def _signal(n: int = 4000, d: int = 64, k: int = 40, seed: int = 0) -> np.ndarray:
    """Rows with a genuinely `k`-dimensional, reasonably flat spectrum."""
    rng = np.random.default_rng(seed)
    basis = np.linalg.qr(rng.standard_normal((d, d)))[0][:, :k]
    return (rng.standard_normal((n, k)) @ basis.T).astype(np.float32)


def test_an_invertible_rescaling_destroys_effective_rank_but_not_the_information():
    """The mechanism the probe exists to detect: low rank, full information."""
    z = _signal()
    rng = np.random.default_rng(1)
    q = np.linalg.qr(rng.standard_normal((z.shape[1], z.shape[1])))[0]
    # singular values spanning three decades: invertible, but the spectrum is very peaked
    scale = np.logspace(0, -3, z.shape[1])
    h = (z @ (q * scale)).astype(np.float32)

    preserved = effective_rank(h) / effective_rank(z)
    r2, recov, prof = decodability(h, z, n_pcs=40)

    assert preserved < 0.5, f"the rescaling should look like collapse, got {preserved:.3f}"
    assert r2 > 0.99, f"an invertible map loses nothing, got R2={r2:.4f}"
    assert recov == 1.0, f"every PC should come back, got {recov:.3f}"
    assert min(prof) > 0.95, f"the profile should be flat, worst PC {min(prof):.3f}"


def test_dropping_directions_destroys_the_information_and_the_probe_says_so():
    """The other mechanism: the probe must NOT call this recoverable."""
    z = _signal()
    rng = np.random.default_rng(2)
    keep = 5
    p = np.linalg.qr(rng.standard_normal((z.shape[1], z.shape[1])))[0][:, :keep]
    h = (z @ p).astype(np.float32)

    r2, recov, prof = decodability(h, z, n_pcs=40)

    assert r2 < 0.3, f"only {keep} of 40 directions survive, R2 should be low, got {r2:.3f}"
    assert recov < 0.3, f"most PCs should be unrecoverable, got {recov:.3f}"
    assert sum(v >= 0.5 for v in prof) <= keep + 2, "cannot recover more PCs than kept"


def test_the_two_cases_are_separated_by_the_registered_threshold():
    """0.80 has to actually sit between them, or the threshold is decorative."""
    z = _signal()
    rng = np.random.default_rng(3)
    q = np.linalg.qr(rng.standard_normal((z.shape[1], z.shape[1])))[0]
    sharpened = (z @ (q * np.logspace(0, -3, z.shape[1]))).astype(np.float32)
    truncated = (z @ np.linalg.qr(rng.standard_normal((z.shape[1], z.shape[1])))[0][:, :5])

    r2_sharp, _, _ = decodability(sharpened, z, n_pcs=40)
    r2_trunc, _, _ = decodability(truncated.astype(np.float32), z, n_pcs=40)
    assert r2_trunc < 0.80 <= r2_sharp, f"{r2_trunc:.3f} / {r2_sharp:.3f} straddle 0.80"


def test_a_constant_latent_is_not_rescued_by_the_ridge():
    """A fully collapsed latent must stay undecodable -- the ridge conditions, not saves."""
    z = _signal()
    h = np.full((len(z), 8), 0.7, dtype=np.float32)
    r2, recov, _ = decodability(h, z, n_pcs=40)
    assert r2 < 0.05, f"a constant latent carries nothing, got R2={r2:.4f}"
    assert recov == 0.0


def test_the_held_out_split_is_what_makes_the_number_mean_anything():
    """Fitted on noise with more latent dims than rows, TRAIN R2 would be 1.0."""
    rng = np.random.default_rng(4)
    z = rng.standard_normal((300, 64)).astype(np.float32)
    h = rng.standard_normal((300, 256)).astype(np.float32)  # unrelated, and overcomplete
    r2, _, _ = decodability(h, z, n_pcs=20)
    assert r2 < 0.2, f"held-out R2 on unrelated latents must be ~0, got {r2:.3f}"


def test_why_the_probe_was_DISCARDED_decodability_is_blind_to_variance_collapse():
    """The negative result this probe was retired for, pinned so it is not repeated.

    Measured on the registered baselines (2026-11-29): `Q8WTC7` has a latent of effective
    rank **1.47** against an input rank of 55.1 -- a run whose reward head trained to a
    constant -- and a linear decoder still recovers the 1280-d input row at R^2 0.892 with
    every leading PC above 0.5. The probe passed three of the four runs already known to
    have failed, so it was discarded under its registered admissibility condition.

    The reason is structural, not a tuning problem. Least squares is scale-blind: a
    direction holding 1e-6 of the variance is recovered exactly as well as one holding
    half, because the decoder simply multiplies by a large number. Effective rank weights
    directions BY variance, which is what a downstream head trained on finite data
    actually experiences. So the registered metric is the better instrument, and that
    conclusion runs against the replacement this probe was written to justify.
    """
    z = _signal()
    rng = np.random.default_rng(7)
    q = np.linalg.qr(rng.standard_normal((z.shape[1], z.shape[1])))[0]
    # one dominant direction, the rest alive but vanishingly small: effective rank ~1
    scale = np.full(z.shape[1], 1e-4)
    scale[0] = 1.0
    h = (z @ (q * scale)).astype(np.float32)

    preserved = effective_rank(h) / effective_rank(z)
    r2, recov, _ = decodability(h, z, n_pcs=40)

    assert preserved < 0.05, f"effective rank must call this collapsed, got {preserved:.3f}"
    assert r2 > 0.99, (
        f"and decodability must NOT -- that is the blindness, got R2={r2:.3f}")
    assert recov == 1.0, f"it even recovers every PC, got {recov:.3f}"

    # The blindness is bounded only by float32, not by anything the gate could rely on:
    # push the surviving directions to 1e-5 and R^2 finally drops (0.78 at this size),
    # because the latent is STORED in float32 and 1e-5 is near its relative precision.
    # A detector whose sensitivity is set by the storage format is not a detector.
    scale[1:] = 1e-5
    r2_tiny, _, _ = decodability((z @ (q * scale)).astype(np.float32), z, n_pcs=40)
    assert r2_tiny < r2


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_the_separation_does_not_depend_on_the_draw(seed: int):
    z = _signal(seed=seed)
    rng = np.random.default_rng(100 + seed)
    q = np.linalg.qr(rng.standard_normal((z.shape[1], z.shape[1])))[0]
    h = (z @ (q * np.logspace(0, -3, z.shape[1]))).astype(np.float32)
    r2, _, _ = decodability(h, z, n_pcs=40)
    assert r2 > 0.99
