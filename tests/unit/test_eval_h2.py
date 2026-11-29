"""Step 4.1's gate has to be measured against a reference the sampler can actually reach.

`few_step_fidelity` asks whether K=4 lands where a much finer traversal lands. For flow
matching that is a continuous ODE and any reference is finer. The DDPM arm walks a fixed
ladder of `ddpm_steps` levels, and `torch.linspace(99, 0, 128).long()` on a 100-level
ladder repeats indices -- so the "accurate" reference re-noises at levels it already left
and is not a gold standard at all. The first full-scale run reported the DDPM arm's gate
as -0.0065 against exactly that reference.
"""

from __future__ import annotations

import torch

from biodreamer.world_model import ResidueWorldModelA
from scripts.eval_h2 import FIDELITY_K_REF, few_step_fidelity, reference_steps


def _model(mode, **kw):
    return ResidueWorldModelA(d_in=16, d_model=32, length=6, seed=0, mode=mode, **kw)


def test_the_ddpm_reference_is_capped_at_its_own_ladder():
    m = _model("ddpm")
    assert m.ddpm_steps == 100
    assert FIDELITY_K_REF == 128, "the cap only matters while the default exceeds 100"
    assert reference_steps(m) == 100


def test_a_shorter_ladder_caps_the_reference_further():
    assert reference_steps(_model("ddpm", ddpm_steps=25)) == 25


def test_flow_keeps_the_full_reference_because_it_integrates_an_ODE():
    assert reference_steps(_model("flow")) == FIDELITY_K_REF


def test_the_reference_never_exceeds_the_requested_one():
    m = _model("ddpm", ddpm_steps=1000)
    assert reference_steps(m) == FIDELITY_K_REF


def test_strided_indices_really_do_repeat_past_the_ladder_length():
    """The reason for the cap, stated as a fact about the sampler rather than a worry."""
    ladder = 100
    over = torch.linspace(ladder - 1, 0, 128).long()
    at = torch.linspace(ladder - 1, 0, ladder).long()
    assert len(torch.unique(over)) < len(over)
    assert len(torch.unique(at)) == len(at)


def test_fidelity_against_the_capped_reference_is_a_real_number():
    """An untrained model need not score well, but the measurement must be well formed."""
    torch.manual_seed(0)
    m = _model("ddpm").eval()
    h = torch.randn(4, 6, 32)
    pos = torch.randint(0, 6, (4,))
    aa = torch.randint(0, 20, (4,))
    v = few_step_fidelity(m, h, pos, aa)
    assert -1.0 <= v <= 1.0 and v == v


def test_the_same_noise_draw_gives_fidelity_one_at_equal_step_counts():
    """If this fails the test is measuring the generator, not the integrator."""
    torch.manual_seed(0)
    m = _model("ddpm").eval()
    h = torch.randn(4, 6, 32)
    pos = torch.randint(0, 6, (4,))
    aa = torch.randint(0, 20, (4,))
    assert few_step_fidelity(m, h, pos, aa, k=8, k_ref=8) > 0.9999
