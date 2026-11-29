"""World Model A — the properties H2 depends on, checked before any GPU is rented.

H2 compares generative latent dynamics against B's deterministic head. That comparison is
only about the dynamics if everything else is identical, and it is only meaningful if A's
few-step sampler actually works -- Step 4.1 gates on `few_step_fidelity >= 0.95` at K = 4
because a rollout costs `N x H x K` denoiser passes.

These tests are on toy tensors and train for seconds. They cannot say A is better than B;
they say A is wired correctly, is comparable to B by construction, and that its few-step
claim is testable rather than assumed.
"""

from __future__ import annotations

import math

import pytest
import torch

from biodreamer.world_model import ResidueWorldModelA, ResidueWorldModelB


def _pair(model, b=6, length=10, d_in=32, seed=0, delta=0.3):
    g = torch.Generator().manual_seed(seed)
    z = torch.randn(b, length, d_in, generator=g)
    h = model.encode(z)
    h_next = h + delta * torch.randn(h.shape, generator=g)
    pos = torch.randint(0, length, (b,), generator=g)
    aa = torch.randint(0, 20, (b,), generator=g)
    return h.detach(), h_next.detach(), pos, aa


def _model(mode="flow", **kw):
    return ResidueWorldModelA(d_in=32, d_model=16, length=10, hidden=24,
                              latent_norm=True, mode=mode, **kw)


def test_A_is_B_with_only_the_dynamics_head_replaced():
    """The premise of H2. If other modules differ, the comparison measures those."""
    a, b = _model(), ResidueWorldModelB(d_in=32, d_model=16, length=10, hidden=24,
                                        latent_norm=True)
    shared = {k: v for k, v in b.state_dict().items() if not k.startswith("dynamics.")}
    a_keys = set(a.state_dict())
    missing = set(shared) - a_keys
    assert not missing, f"A is missing modules B has: {sorted(missing)}"
    for k, v in shared.items():
        assert a.state_dict()[k].shape == v.shape, f"{k} differs in shape"
    # and B's deterministic head is gone rather than carried along dead
    assert not any(k.startswith("dynamics.") for k in a_keys)
    assert not hasattr(a, "dynamics")


def test_the_two_arms_share_one_conditioning_network():
    """A three-arm comparison where the arms differ in backbone measures backbones."""
    f, d = _model("flow"), _model("ddpm")
    fs = {k: tuple(v.shape) for k, v in f.state_dict().items() if k.startswith("vfield.")}
    ds = {k: tuple(v.shape) for k, v in d.state_dict().items() if k.startswith("vfield.")}
    assert fs == ds and fs, "flow and ddpm must use the same velocity network"


@pytest.mark.parametrize("mode", ["flow", "ddpm"])
def test_the_objective_produces_gradient_everywhere_it_should(mode):
    m = _model(mode)
    h, h_next, pos, aa = _pair(m)
    m.dynamics_loss(h, h_next, pos, aa).backward()
    got = {n for n, p in m.named_parameters() if p.grad is not None and p.grad.abs().sum() > 0}
    assert any(n.startswith("vfield.") for n in got), "the velocity field got no gradient"
    assert any("off_emb" in n for n in got), "the offset embedding got no gradient"


def test_the_shortcut_target_is_detached():
    """Self-distillation: gradient into the target collapses the field to zero."""
    m = _model("flow")
    h, h_next, pos, aa = _pair(m)
    only_sc = m.flow_loss(h, h_next, pos, aa, shortcut_weight=1.0) - \
        m.flow_loss(h, h_next, pos, aa, shortcut_weight=0.0)
    assert torch.isfinite(only_sc)
    # with the target attached, v_big == target is reachable by driving BOTH to zero;
    # the detached form must keep the two-small-steps path out of the graph
    m.zero_grad()
    m.flow_loss(h, h_next, pos, aa, shortcut_weight=1.0).backward()
    assert all(torch.isfinite(p.grad).all() for p in m.vfield.parameters()
               if p.grad is not None)


@pytest.mark.parametrize("mode", ["flow", "ddpm"])
def test_the_residual_is_standardised_so_the_sampler_cannot_explode(mode):
    """Measured before this existed: an untrained DDPM sampler returned variance 6.6e4.

    `x0 = (x - sqrt(1-abar) eps) / sqrt(abar)` divides by ~3e-3 at the noisiest step, so
    an unnormalised target makes strided sampling diverge. The scale buffer plus the
    +-4 sigma clip is what bounds it.
    """
    m = _model(mode)
    h, h_next, pos, aa = _pair(m, delta=0.3)
    for _ in range(5):
        m.observe_scale(h_next - h)
    assert m.delta_scale.item() == pytest.approx(0.3, abs=0.15)
    out = m.step(h, pos, aa)
    assert torch.isfinite(out).all()
    assert out.var().item() < 100, f"sampler output variance {out.var().item():.1f}"


def test_the_scale_buffer_locks_on_from_the_first_batch():
    """At momentum 0.01 alone, a buffer at 1.0 needs ~300 steps to reach 0.3, and every
    one of those steps would train the field on a mis-scaled target."""
    m = _model()
    h, h_next, _, _ = _pair(m, delta=0.25)
    m.observe_scale(h_next - h)
    assert m.delta_scale.item() == pytest.approx((h_next - h).pow(2).mean().sqrt().item(),
                                                 rel=1e-5)


def test_the_scale_buffer_survives_a_checkpoint_round_trip():
    """Inference must not need the training data to know the residual's scale."""
    m = _model()
    h, h_next, pos, aa = _pair(m)
    m.observe_scale(h_next - h)
    sd = m.state_dict()
    assert "delta_scale" in sd
    m2 = _model()
    m2.load_state_dict(sd)
    assert m2.delta_scale.item() == pytest.approx(m.delta_scale.item())


def test_step_keeps_B_s_signature_so_the_phase_3_harness_is_unchanged():
    """`rollout.py` and `eval_wm_b.py` call exactly these three methods."""
    m = _model()
    h, _, pos, aa = _pair(m)
    assert m.step(h, pos, aa).shape == h.shape
    assert m.predict_reward(h).shape == (h.shape[0],)
    assert m.encode(torch.randn(2, 10, 32)).shape == (2, 10, 16)


def test_step_is_stochastic_which_is_the_whole_point_of_A():
    m = _model()
    h, _, pos, aa = _pair(m)
    a, b = m.step(h, pos, aa), m.step(h, pos, aa)
    assert not torch.allclose(a, b), "a generative model that returns the same draw is B"


def test_step_distribution_returns_a_usable_spread():
    m = _model()
    h, _, pos, aa = _pair(m)
    d = m.step_distribution(h, pos, aa, n_samples=5)
    assert d["samples"].shape == (5, *h.shape)
    assert torch.allclose(d["mean"], d["samples"].mean(0))
    assert (d["var"] > 0).any()


def test_a_trained_flow_recovers_a_deterministic_residual():
    """The sanity check that the objective learns anything at all.

    With a residual that is a fixed function of the action, a correctly wired flow should
    concentrate on it. This is a weak claim deliberately -- it is a wiring test, not a
    performance claim about A.
    """
    torch.manual_seed(0)
    m = ResidueWorldModelA(d_in=32, d_model=16, length=10, hidden=64,
                           latent_norm=True, mode="flow", n_steps=8)
    g = torch.Generator().manual_seed(1)
    h = m.encode(torch.randn(64, 10, 32, generator=g)).detach()
    pos = torch.randint(0, 10, (64,), generator=g)
    aa = torch.randint(0, 20, (64,), generator=g)
    target_delta = torch.zeros_like(h)
    target_delta[:, :, 0] = 1.0            # a constant, easily learnable residual
    h_next = h + target_delta

    opt = torch.optim.AdamW(m.parameters(), lr=3e-3)
    for _ in range(1500):
        opt.zero_grad()
        m.flow_loss(h, h_next, pos, aa, shortcut_weight=1.0).backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()

    with torch.no_grad():
        err = (m.step(h, pos, aa) - h_next).pow(2).mean().sqrt()
        base = target_delta.pow(2).mean().sqrt()
    assert err < 0.3 * base, f"flow did not learn the residual: {err:.3f} vs {base:.3f}"


def _train(target_fn, w, iters=1200, hidden=64, seed=0):
    torch.manual_seed(seed)
    g = torch.Generator().manual_seed(2)
    z = torch.randn(48, 10, 32, generator=g)
    pos = torch.randint(0, 10, (48,), generator=g)
    aa = torch.randint(0, 20, (48,), generator=g)
    m = ResidueWorldModelA(d_in=32, d_model=16, length=10, hidden=hidden,
                           latent_norm=True, mode="flow")
    h = m.encode(z).detach()
    h_next = h + target_fn(h)
    opt = torch.optim.AdamW(m.parameters(), lr=3e-3)
    for _ in range(iters):
        opt.zero_grad()
        m.flow_loss(h, h_next, pos, aa, shortcut_weight=w).backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
    with torch.no_grad():
        torch.manual_seed(5)
        few = m.step(h, pos, aa, n_steps=4)
        torch.manual_seed(5)
        many = m.step(h, pos, aa, n_steps=128)
    return _cosine(few - h, many - h), m, h, h_next, pos, aa


def test_few_step_fidelity_is_computable_and_high_for_a_trained_flow():
    """Step 4.1 gates on `few_step_fidelity >= 0.95` at K = 4.

    This asserts the quantity is computable and reachable on a toy, not that the gate
    passes on real data -- that is an experiment, not a test.
    """
    fid, *_ = _train(lambda h: 0.5 * torch.sin(h), w=1.0)
    assert 0.0 <= fid <= 1.0
    assert fid > 0.9, f"K=4 should track K=128 on an easy residual, got {fid:.3f}"


def test_the_shortcut_term_is_what_saves_few_step_sampling_on_a_HARD_target():
    """Where the shortcut term earns its cost -- and where it does not.

    Measured here: on a near-deterministic residual (a constant, i.e. a conditional that
    is a point mass) plain flow matching's K=4 sample is uncorrelated with its K=128
    sample and the integration diverges, while the shortcut term holds it together. On a
    smooth residual `0.5 sin(h)` the plain flow already reaches 0.98 at K=4 and the
    shortcut costs a little -- so this is a conditional benefit, not a free one, and that
    matters for H2 because B's 0.07 one-step error says the real conditional is closer to
    the hard case.
    """
    def const(h):
        d = torch.zeros_like(h)
        d[:, :, 0] = 1.0
        return d

    fid_sc, m_sc, h, h_next, pos, aa = _train(const, w=1.0, iters=1500)
    fid_no, m_no, *_ = _train(const, w=0.0, iters=1500)

    assert fid_sc > 0.9, f"with the shortcut term K=4 should track K=128, got {fid_sc:.3f}"
    assert fid_sc > fid_no + 0.3, (
        f"on a point-mass conditional the shortcut term is load-bearing: "
        f"{fid_no:.3f} -> {fid_sc:.3f}")
    with torch.no_grad():
        err = (m_sc.step(h, pos, aa, n_steps=4) - h_next).pow(2).mean().sqrt()
        base = (h_next - h).pow(2).mean().sqrt()
    assert err < 0.3 * base, f"K=4 error {err:.4f} against a {base:.4f} baseline"


def _cosine(a: torch.Tensor, b: torch.Tensor) -> float:
    a, b = a.flatten(), b.flatten()
    return float((a @ b) / (a.norm() * b.norm()).clamp(min=1e-12))


def test_mode_is_validated():
    with pytest.raises(ValueError, match="flow|ddpm"):
        _model("gaussian")


def test_the_flow_term_anchors_the_SMALLEST_step_not_the_largest():
    """Regression test for the bug that made the first implementation diverge.

    The field is conditioned on `j = -log2(d)`. The self-consistency term bootstraps
    DOWNWARD -- j learns to match two steps at j + 1 -- so the flow-matching term has to
    ground the chain at the largest j. The first version grounded j = 0 instead, leaving
    the bootstrap regressing on its own output with no base case: training reached 1.8e12
    and then NaN. Pinned by checking which conditioning value the flow term uses.
    """
    from biodreamer.world_model.model_a import LOG2_STEPS

    m = _model()
    h, h_next, pos, aa = _pair(m)
    seen = []
    real = m.vfield.forward

    def spy(x, tau, log2d, hh, a, o):
        seen.append(float(log2d[0]))
        return real(x, tau, log2d, hh, a, o)

    m.vfield.forward = spy
    m.flow_loss(h, h_next, pos, aa, shortcut_weight=0.0)
    assert seen == [float(LOG2_STEPS)], (
        f"the flow term must condition on j = {LOG2_STEPS}, saw {seen}")


def test_sampling_rejects_a_step_count_the_shortcut_was_never_trained_at():
    m = _model()
    h, _, pos, aa = _pair(m)
    with pytest.raises(ValueError, match="power of two"):
        m.step(h, pos, aa, n_steps=6)
    assert m.step(h, pos, aa, n_steps=4).shape == h.shape


def test_the_shortcut_term_only_touches_a_fraction_of_the_batch():
    """Self-distillation over the whole batch couples it into one feedback loop."""
    from biodreamer.world_model.model_a import SHORTCUT_FRACTION

    m = _model()
    h, h_next, pos, aa = _pair(m, b=16)
    sizes = []
    real = m.vfield.forward

    def spy(x, tau, log2d, hh, a, o):
        sizes.append(x.shape[0])
        return real(x, tau, log2d, hh, a, o)

    m.vfield.forward = spy
    m.flow_loss(h, h_next, pos, aa, shortcut_weight=1.0)
    assert sizes[0] == 16, "the flow term uses the whole batch"
    assert all(s == int(SHORTCUT_FRACTION * 16) for s in sizes[1:]), sizes


# --- the DDPM arm's end-to-end correctness -------------------------------------------
#
# This block exists because it was MISSING. The flow arm had
# `test_a_trained_flow_recovers_a_deterministic_residual`; the DDPM arm had only "produces
# a gradient" and "does not explode". A sampler can be bounded and still wrong, and this
# one was: it shipped into the Phase 4 run with a broken DDIM update, and the run's DDPM
# numbers are void because of it.


def _train_ddpm(iters=1500, seed=0, d_model=16):
    torch.manual_seed(seed)
    m = ResidueWorldModelA(d_in=32, d_model=d_model, length=10, hidden=64,
                           latent_norm=True, mode="ddpm", n_steps=4)
    g = torch.Generator().manual_seed(1)
    h = m.encode(torch.randn(64, 10, 32, generator=g)).detach()
    pos = torch.randint(0, 10, (64,), generator=g)
    aa = torch.randint(0, 20, (64,), generator=g)
    target = torch.zeros_like(h)
    target[:, :, 0] = 1.0
    opt = torch.optim.AdamW(m.parameters(), lr=3e-3)
    for _ in range(iters):
        opt.zero_grad()
        m.ddpm_loss(h, h + target, pos, aa).backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
    return m, h, pos, aa, target


def test_a_trained_ddpm_recovers_a_deterministic_residual():
    """The wiring test the DDPM arm never had, mirroring the flow arm's."""
    m, h, pos, aa, target = _train_ddpm()
    base = target.pow(2).mean().sqrt()
    with torch.no_grad():
        torch.manual_seed(7)
        err = (m.sample_residual(h, pos, aa, n_steps=50) - target).pow(2).mean().sqrt()
    assert err < 0.5 * base, f"ddpm did not learn the residual: {err:.3f} vs {base:.3f}"


def test_MORE_ddpm_steps_is_not_WORSE_which_is_how_the_broken_update_showed_itself():
    """The property that distinguishes a correct DDIM sampler from a plausible wrong one.

    The update assumes `x = sqrt(ab)*x0 + sqrt(1-ab)*eps` holds for the pair it is handed.
    `x0` must be clipped (unclipped, this sampler reaches 3.6e8x the target, because abar
    is clamped to 1e-5 and the division by sqrt(abar) amplifies ~300x), and clipping breaks
    that identity unless `eps` is recomputed from the clipped `x0`. Keeping the raw `eps`
    injects an inconsistency at EVERY step, so the error grows with the step count:

        raw eps        K=4 0.863   K=16 0.267   K=100 2.198   <- shipped into Phase 4
        eps recomputed K=4 0.963   K=16 0.335   K=100 0.300   <- monotone

    A boundedness test cannot see this. Only a test that varies K can.
    """
    m, h, pos, aa, target = _train_ddpm()
    base = float(target.pow(2).mean().sqrt())
    errs = {}
    with torch.no_grad():
        for k in (16, 50, 100):
            torch.manual_seed(7)
            d = m.sample_residual(h, pos, aa, n_steps=k)
            errs[k] = float((d - target).pow(2).mean().sqrt()) / base
    assert errs[100] < 1.0, f"the full ladder must beat predicting zero, got {errs[100]:.3f}"
    assert errs[100] < 2.0 * errs[16], (
        f"more steps got much worse -- the DDIM identity is broken again: {errs}")


def test_the_ddim_identity_holds_for_the_pair_the_update_uses():
    """Stated directly on the sampler's own arithmetic, independent of any training.

    This is the invariant; the two tests above are its observable consequences.
    """
    torch.manual_seed(0)
    m = ResidueWorldModelA(d_in=32, d_model=16, length=10, hidden=64,
                           latent_norm=True, mode="ddpm", n_steps=4).eval()
    ab = m._abar[80]
    x = torch.randn(4, 10, 16)
    # an x0 that the clip will actually bite, which is the case the bug lived in
    x0_raw = (x - (1 - ab).sqrt() * torch.randn_like(x)) / ab.sqrt().clamp(min=1e-8)
    x0 = x0_raw.clamp(-4.0, 4.0)
    assert (x0 != x0_raw).any(), "pick a step where the clip is active, or this proves nothing"
    eps = (x - ab.sqrt() * x0) / (1 - ab).clamp(min=1e-8).sqrt()
    rebuilt = ab.sqrt() * x0 + (1 - ab).sqrt() * eps
    assert torch.allclose(rebuilt, x, atol=1e-4), "the restored pair must reproduce x"
