"""The collector's own failure modes, all three found by the first full-scale Phase 4 run.

None of these are hypothetical: each one is a value the run actually produced, and each
one either killed the collector or silently turned noise into a verdict.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _arm(arch, seed, slope, err, corr_profile, div=1.0, cost=1e-5, fid=None):
    per_k = [{"k": k, "n_chains": n, "latent_vs_identity": err,
              "reward_corr_vs_measured": c} for k, n, c in corr_profile]
    rec = {"arch": arch, "seed": seed, "error_growth_slope": slope,
           "candidate_diversity": div, "sec_per_transition": cost, "per_k": per_k}
    if fid is not None:
        rec["few_step_fidelity"] = fid
    return rec


def _run(tmp_path, records):
    for i, r in enumerate(records):
        (tmp_path / f"h2_{r['arch']}_s{r['seed']}.json").write_text(json.dumps(r))
    out = tmp_path / "summary.json"
    p = subprocess.run(
        [sys.executable, "-I", str(ROOT / "scripts" / "collect_h2.py"),
         "--dir", str(tmp_path), "--out", str(out)],
        capture_output=True, text=True, cwd=ROOT)
    return p, (json.loads(out.read_text()) if out.exists() else None)


# a healthy deterministic baseline, and the chain thinning PHOT really shows
B_PROFILE = [(1, 2000, 0.964), (2, 2000, 0.960), (3, 2000, 0.955), (4, 1014, 0.952),
             (5, 250, 0.950), (6, 49, 0.951), (7, 15, 0.876), (8, 1, 0.0)]


def test_a_DIVERGED_arm_does_not_kill_the_collector(tmp_path):
    """inf/nan reached `statistics.pstdev`, which raised AttributeError and killed the
    whole run -- so the arm that trained FINE never got its verdict either."""
    recs = [_arm("b", s, -0.001, 0.025, B_PROFILE) for s in (0, 1, 2)]
    recs += [_arm("flow", s, float("nan"), float("inf"),
                  [(1, 2000, float("nan"))], fid=float("nan")) for s in (0, 1, 2)]
    p, summary = _run(tmp_path, recs)
    assert p.returncode == 0, p.stderr
    assert summary is not None, "a diverged arm must not suppress the summary"
    assert "Traceback" not in p.stderr


def test_divergence_is_reported_as_divergence_not_as_a_lost_comparison(tmp_path):
    """An arm that blew up is not evidence against generative dynamics. The verdict must
    fail it AND say why, or the write-up claims something the run cannot support."""
    recs = [_arm("b", s, -0.001, 0.025, B_PROFILE) for s in (0, 1, 2)]
    recs += [_arm("flow", s, float("nan"), float("inf"),
                  [(1, 2000, float("nan"))], fid=float("nan")) for s in (0, 1, 2)]
    p, summary = _run(tmp_path, recs)
    v = summary["verdicts"]["flow"]
    assert v["diverged"] is True
    assert v["h2_passes"] is False
    assert "DIVERGED" in p.stdout
    assert "NOT evidence" in p.stdout


def test_the_co_primary_is_NOT_read_off_a_single_chain(tmp_path):
    """`per_k[-1]` on PHOT holds ONE chain, where a correlation is 0.0 by construction.

    The original code reported that 0.0 as the co-primary the verdict rests on.
    """
    recs = [_arm("b", s, -0.001, 0.025, B_PROFILE) for s in (0, 1, 2)]
    recs += [_arm("ddpm", s, 0.056, 1.36,
                  [(1, 2000, 0.905), (5, 226, 0.754), (8, 2, 1.0)],
                  fid=0.9, cost=5.7e-4) for s in (0, 1, 2)]
    _, summary = _run(tmp_path, recs)
    assert summary["per_arm"]["b"]["reward_corr_depth"] == pytest.approx(0.950)
    assert summary["per_arm"]["b"]["reward_corr_depth_k"] == 5
    # n=2 would have handed the DDPM arm a perfect +1.0 co-primary
    assert summary["per_arm"]["ddpm"]["reward_corr_depth"] == pytest.approx(0.754)


def test_a_two_chain_correlation_cannot_hand_an_arm_a_PERFECT_score(tmp_path):
    """Over two points a correlation is +-1 whatever the model did. The run produced
    exactly +1.0000 for the DDPM arm this way."""
    recs = [_arm("b", s, -0.001, 0.025, B_PROFILE) for s in (0, 1, 2)]
    recs += [_arm("flow", s, -0.002, 0.020,
                  [(1, 2000, 0.10), (2, 1500, 0.09), (8, 2, 1.0)],
                  div=2.0, fid=0.99, cost=1.1e-5) for s in (0, 1, 2)]
    _, summary = _run(tmp_path, recs)
    v = summary["verdicts"]["flow"]
    assert v["reward_corr_depth_A"] == pytest.approx(0.09)
    assert v["reward_corr_depth_B"] == pytest.approx(0.950)
    assert v["reward_corr_depth_A"] < v["reward_corr_depth_B"]


def test_the_full_k_profile_is_printed_so_the_depth_choice_is_checkable(tmp_path):
    """The chain-count threshold was chosen after seeing the data. That is defensible only
    if a reader can see every k and check that no threshold changes the verdict."""
    recs = [_arm("b", s, -0.001, 0.025, B_PROFILE) for s in (0, 1, 2)]
    recs += [_arm("ddpm", s, 0.056, 1.36, [(1, 2000, 0.905), (5, 226, 0.754)],
                  fid=0.9, cost=5.7e-4) for s in (0, 1, 2)]
    p, _ = _run(tmp_path, recs)
    assert "k1:+0.964(n2000)" in p.stdout
    assert "k8:+0.000(n1)" in p.stdout


def test_a_finite_losing_arm_still_fails_on_the_registered_thresholds(tmp_path):
    """The divergence handling must not become a catch-all that stops measuring."""
    recs = [_arm("b", s, -0.001, 0.025, B_PROFILE) for s in (0, 1, 2)]
    recs += [_arm("ddpm", s, 0.056, 1.36, [(1, 2000, 0.905), (5, 226, 0.754)],
                  fid=0.9, cost=5.7e-4) for s in (0, 1, 2)]
    _, summary = _run(tmp_path, recs)
    v = summary["verdicts"]["ddpm"]
    assert v["diverged"] is False
    assert v["step_4_1_passes"] is False          # 0.9 < 0.95
    assert v["slope_condition"].startswith("NOT APPLICABLE")
    assert v["cost_override"] is True
    assert v["h2_passes"] is False


def test_an_underpowered_diversity_threshold_is_flagged_but_still_decides(tmp_path):
    """B's own seed spread on `candidate_diversity` is ~20% of its mean, against a
    threshold asking A to beat B by 10%. The condition cannot resolve the effect it tests.

    This must be REPORTED and must NOT become a way to wave away a failure: the registered
    threshold still decides.
    """
    recs = [_arm("b", s, -0.001, 0.025, B_PROFILE, div=d)
            for s, d in zip((0, 1, 2), (1.2577, 0.7735, 1.0003))]
    recs += [_arm("ddpm", s, 0.056, 1.36, [(1, 2000, 0.905), (5, 226, 0.754)],
                  div=1.009, fid=0.9, cost=5.7e-4) for s in (0, 1, 2)]
    p, summary = _run(tmp_path, recs)
    v = summary["verdicts"]["ddpm"]
    assert v["diversity_seed_noise_ratio"] == pytest.approx(0.1957, abs=5e-3)
    assert v["diversity_underpowered"] is True
    assert "UNDERPOWERED" in p.stdout
    assert v["diversity_passes"] is False      # 0.999 < 1.10, decided as registered
    assert v["h2_passes"] is False


def test_a_well_powered_threshold_is_not_flagged(tmp_path):
    recs = [_arm("b", s, -0.001, 0.025, B_PROFILE, div=1.0) for s in (0, 1, 2)]
    recs += [_arm("flow", s, -0.002, 0.020, [(1, 2000, 0.96), (5, 226, 0.95)],
                  div=1.5, fid=0.99, cost=1.1e-5) for s in (0, 1, 2)]
    _, summary = _run(tmp_path, recs)
    v = summary["verdicts"]["flow"]
    assert v["diversity_underpowered"] is False
    assert v["diversity_passes"] is True
