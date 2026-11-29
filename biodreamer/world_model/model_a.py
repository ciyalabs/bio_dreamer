"""World Model A — generative latent dynamics (Phase 4).

H2 asks whether modelling `p(h_next | h, a)` instead of a point estimate earns its cost.
That question is only answerable if **the dynamics head is the only thing that differs**,
so `ResidueWorldModelA` subclasses `ResidueWorldModelB` and replaces exactly one module.
The adapter, the offset bucketing, the inverse/reward/token heads, SIGReg and the latent
LayerNorm are inherited, not reimplemented, and `step(h, pos, aa)` keeps its signature so
`rollout.py` and `eval_wm_b.py` drive A without a line of change.

Three decisions, each of which could have been made otherwise:

**The generative model is over the RESIDUAL**, `Δ = h_next - h`, not over `h_next`.
B predicts `h + dynamics(...)`; putting A on the same quantity keeps the comparison about
deterministic-versus-generative rather than about what is being predicted. It also matters
numerically: `h` is LayerNormed to unit scale while `Δ` is small, and a flow from unit
Gaussian noise to a small target is far better conditioned than one to a unit-norm state.

**The conditioning is identical to B's** — `(h, pos_emb, aa_emb, offset_emb)` — so the
velocity field sees exactly what B's MLP sees, plus the two things a generative model
needs: the current iterate and the flow time.

**Both arms share one conditioning network.** `VelocityField` is used by the flow arm and
the DDPM arm; they differ only in training target and sampler. A three-arm comparison
where each arm also has a different backbone measures the backbones.

Few-step sampling is the feasibility argument for an imagination planner — a rollout costs
`N x H x K` passes — so `flow` also carries the **shortcut objective** (Frans et al. 2024):
the field is conditioned on a step size `d` and trained so that one step of size `2d`
agrees with two steps of size `d`. Step 4.1 gates on `few_step_fidelity >= 0.95` at K = 4,
and without self-consistency a rectified flow needs tens of steps to get there.
"""

from __future__ import annotations

import math

import torch
import torch.nn as nn

from biodreamer.world_model.model import ResidueWorldModelB

# The field is conditioned on a step size through `j = -log2(d)`: j = 0 is one full step,
# j = LOG2_STEPS is the smallest. The flow-matching term trains j = LOG2_STEPS and the
# self-consistency term bootstraps DOWNWARD from it, each j learning to match two steps
# at j + 1. Sampling with K steps uses j = log2(K), so K = 4 -- what Step 4.1 gates on --
# sits in the middle of the chain.
#
# Getting this mapping wrong is not a subtle performance issue. The first version
# anchored the flow term at j = 0 while the bootstrap ran from j = 7 downward, so the
# chain had no grounded base case and regressed the field purely onto its own output:
# training diverged to 1.8e12 and then NaN on a toy. The toy test is what caught it.
LOG2_STEPS = 8

# Conditional flow matching's regression optimum is E[x1 - x0 | x_tau, tau]. When the
# conditional p(h_next | h, a) is a point mass that optimum is (x1 - x_tau) / (1 - tau),
# which diverges as tau -> 1, and a network chasing it produces velocities large enough
# to make sampling overshoot -- measured on a toy with a deterministic residual: pure
# flow matching degraded from 0.18 to 0.48 as capacity grew, and the shortcut term went
# to NaN. This matters here specifically because B reaches 0.07 one-step error, so the
# conditional really is nearly deterministic. SIGMA_MIN keeps a floor of noise at the
# data end (the standard CFM formulation), which bounds the optimum by ~1/SIGMA_MIN.
SIGMA_MIN = 0.02

# Fraction of each batch the self-consistency term is computed on. Self-distillation
# regresses the field onto its own output, so applying it to every row couples the whole
# batch into one feedback loop; the shortcut paper uses a fraction for the same reason.
SHORTCUT_FRACTION = 0.25


def time_embedding(t: torch.Tensor, dim: int) -> torch.Tensor:
    """Sinusoidal embedding of a scalar in [0, 1]. `(B,)` -> `(B, dim)`."""
    half = dim // 2
    freqs = torch.exp(
        -math.log(10000.0) * torch.arange(half, device=t.device, dtype=torch.float32) / half
    )
    ang = t.float().unsqueeze(-1) * freqs.unsqueeze(0) * 1000.0
    emb = torch.cat([torch.sin(ang), torch.cos(ang)], dim=-1)
    if dim % 2:
        emb = torch.cat([emb, torch.zeros_like(emb[:, :1])], dim=-1)
    return emb


class VelocityField(nn.Module):
    """`(x_tau, tau, d, h, a, o) -> (B, L, d_model)`.

    Deliberately the same shape as B's dynamics MLP -- two hidden layers of `hidden` with
    GELU -- so the arms differ in objective rather than in capacity. The extra inputs are
    the current iterate `x_tau`, the flow time and the shortcut step size.
    """

    def __init__(self, d_model: int, d_action: int, hidden: int, d_time: int = 64) -> None:
        super().__init__()
        self.d_time = d_time
        d_cond = d_model + d_model + 3 * d_action + 2 * d_time
        self.net = nn.Sequential(
            nn.Linear(d_cond, hidden), nn.GELU(),
            nn.Linear(hidden, hidden), nn.GELU(),
            nn.Linear(hidden, d_model),
        )

    def forward(self, x: torch.Tensor, tau: torch.Tensor, log2d: torch.Tensor,
                h: torch.Tensor, a: torch.Tensor, o: torch.Tensor) -> torch.Tensor:
        b, length, _ = x.shape
        t_emb = time_embedding(tau, self.d_time).unsqueeze(1).expand(b, length, self.d_time)
        d_emb = time_embedding(log2d / LOG2_STEPS, self.d_time)
        d_emb = d_emb.unsqueeze(1).expand(b, length, self.d_time)
        return self.net(torch.cat([x, h, a, o, t_emb, d_emb], dim=-1))


class ResidueWorldModelA(ResidueWorldModelB):
    """B with the deterministic dynamics head replaced by a generative one.

    `mode="flow"`  rectified conditional flow matching with the shortcut objective.
    `mode="ddpm"`  cosine-schedule DDPM over the same residual, same conditioning network.

    Everything else is inherited. `step()` SAMPLES, so it is stochastic; `rollout.py`
    feeds its own output forward and therefore sees the compounding behaviour H2 is about.
    """

    def __init__(self, *args, mode: str = "flow", n_steps: int = 4,
                 ddpm_steps: int = 100, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        if mode not in {"flow", "ddpm"}:
            raise ValueError(f"mode must be flow|ddpm, got {mode!r}")
        self.mode = mode
        self.n_steps = n_steps
        self.ddpm_steps = ddpm_steps
        # B's deterministic MLP is removed rather than left unused, so a state_dict from A
        # cannot silently carry a dead head and `load_state_dict` stays strict-able.
        d_action = self.pos_emb.embedding_dim
        hidden = self.dynamics[0].out_features
        del self.dynamics
        self.vfield = VelocityField(self.d_model, d_action, hidden)
        if mode == "ddpm":
            self.register_buffer("_abar", _cosine_alpha_bar(ddpm_steps), persistent=False)
        # The residual's scale is a property of the data, not of the model, and both
        # generative processes assume their target is O(1): a flow runs from a unit
        # Gaussian, and DDPM's x0 estimate divides by sqrt(abar), which is ~3e-3 at the
        # noisiest step. Un-normalised, that division turned an untrained sampler's
        # output variance into 6.6e4 in the first smoke test. So the residual is
        # standardised by a running estimate of its own scale, the way a latent diffusion
        # model carries a fixed scaling factor. It is a buffer, so it travels with the
        # checkpoint and inference needs no access to the training data.
        self.register_buffer("delta_scale", torch.ones(()))
        self.register_buffer("_scale_steps", torch.zeros((), dtype=torch.long))

    # ---- conditioning, shared by training and sampling -------------------------------

    @torch.no_grad()
    def observe_scale(self, delta: torch.Tensor, momentum: float = 0.01) -> None:
        """EMA of the residual's RMS, updated on training batches only.

        Early batches use a running mean rather than the EMA: at momentum 0.01 a buffer
        initialised to 1.0 needs ~300 steps to reach a residual scale of 0.3, and every
        one of those steps would train the field on a mis-scaled target.
        """
        rms = delta.detach().float().pow(2).mean().sqrt().clamp(min=1e-6)
        self._scale_steps += 1
        m = max(momentum, 1.0 / float(self._scale_steps.item()))
        self.delta_scale.mul_(1 - m).add_(m * rms)

    def _cond(self, h: torch.Tensor, pos: torch.Tensor, aa: torch.Tensor):
        """The same `(a, o)` B's `step` builds, so the two heads see identical context."""
        b, length, _ = h.shape
        a = torch.cat([self.pos_emb(pos), self.aa_emb(aa)], dim=-1)
        a = a.unsqueeze(1).expand(b, length, a.shape[-1])
        o = self.off_emb(self._offset_bucket(length, pos))
        return a, o

    # ---- training --------------------------------------------------------------------

    def flow_loss(self, h: torch.Tensor, h_next: torch.Tensor, pos: torch.Tensor,
                  aa: torch.Tensor, shortcut_weight: float = 1.0) -> torch.Tensor:
        """Conditional flow matching on the residual, plus the self-consistency term.

        The flow term is the ordinary rectified-flow regression: interpolate between a
        Gaussian draw and the true residual, regress the constant velocity `x1 - x0`.
        It is trained at `d = 0`, i.e. the infinitesimal-step field.

        The shortcut term is what makes K = 4 usable. For a sampled step size `d`, two
        steps of size `d` are taken with the CURRENT field under `no_grad`, and the field
        at step size `2d` is regressed onto their average. The target is detached: this is
        self-distillation, and letting gradient flow into it collapses the field to zero.
        """
        a, o = self._cond(h, pos, aa)
        self.observe_scale(h_next - h)
        x1 = (h_next - h) / self.delta_scale
        x0 = torch.randn_like(x1)
        b = x1.shape[0]

        tau = torch.rand(b, device=x1.device)
        tb = tau.view(-1, 1, 1)
        x_tau = (1 - (1 - SIGMA_MIN) * tb) * x0 + tb * x1
        base = torch.full((b,), float(LOG2_STEPS), device=x1.device)
        v = self.vfield(x_tau, tau, base, h, a, o)
        l_flow = (v - (x1 - (1 - SIGMA_MIN) * x0)).pow(2).mean()

        if shortcut_weight <= 0 or self.mode != "flow":
            return l_flow

        # dyadic step sizes; 2d must still fit inside [0, 1], so d <= 1/2
        nsc = max(1, int(SHORTCUT_FRACTION * b))
        sel = torch.randperm(b, device=x1.device)[:nsc]
        h, a, o = h[sel], a[sel], o[sel]
        x0, x1 = x0[sel], x1[sel]
        k = torch.randint(1, LOG2_STEPS + 1, (nsc,), device=x1.device)  # 1..LOG2_STEPS
        d = torch.pow(2.0, -k.float())
        # start the two small steps from a point on the path, at a time that leaves room
        n_max = (1.0 / d - 2).clamp(min=0)
        tau0 = (torch.rand(nsc, device=x1.device) * (n_max + 1)).floor() * d
        t0b = tau0.view(-1, 1, 1)
        xs = (1 - (1 - SIGMA_MIN) * t0b) * x0 + t0b * x1
        with torch.no_grad():
            v1 = self.vfield(xs, tau0, k.float(), h, a, o)
            x_mid = xs + d.view(-1, 1, 1) * v1
            v2 = self.vfield(x_mid, tau0 + d, k.float(), h, a, o)
            target = 0.5 * (v1 + v2)
        v_big = self.vfield(xs, tau0, (k - 1).float(), h, a, o)
        l_sc = (v_big - target).pow(2).mean()
        return l_flow + shortcut_weight * l_sc

    def ddpm_loss(self, h: torch.Tensor, h_next: torch.Tensor, pos: torch.Tensor,
                  aa: torch.Tensor) -> torch.Tensor:
        """Noise-prediction loss on the same residual, same conditioning network."""
        a, o = self._cond(h, pos, aa)
        self.observe_scale(h_next - h)
        x0 = (h_next - h) / self.delta_scale
        b = x0.shape[0]
        t = torch.randint(0, self.ddpm_steps, (b,), device=x0.device)  # noqa: F841
        abar = self._abar.to(x0.device)[t].view(-1, 1, 1)
        noise = torch.randn_like(x0)
        x_t = abar.sqrt() * x0 + (1 - abar).sqrt() * noise
        tau = t.float() / self.ddpm_steps
        base = torch.full((b,), float(LOG2_STEPS), device=x0.device)
        pred = self.vfield(x_t, tau, base, h, a, o)
        return (pred - noise).pow(2).mean()

    def dynamics_loss(self, h, h_next, pos, aa, shortcut_weight: float = 1.0):
        """Whichever objective this arm uses, under one name the trainer can call."""
        if self.mode == "ddpm":
            return self.ddpm_loss(h, h_next, pos, aa)
        return self.flow_loss(h, h_next, pos, aa, shortcut_weight)

    # ---- sampling --------------------------------------------------------------------

    def step(self, h: torch.Tensor, pos: torch.Tensor, aa: torch.Tensor,
             n_steps: int | None = None) -> torch.Tensor:
        """One SAMPLED transition. Same signature as B's, so the harness is unchanged."""
        delta = self.sample_residual(h, pos, aa, n_steps)
        return h + delta

    def sample_residual(self, h: torch.Tensor, pos: torch.Tensor, aa: torch.Tensor,
                        n_steps: int | None = None) -> torch.Tensor:
        a, o = self._cond(h, pos, aa)
        k = n_steps or self.n_steps
        x = torch.randn_like(h)
        b = h.shape[0]
        if self.mode == "ddpm":
            return self._ddpm_sample(x, h, a, o, k) * self.delta_scale
        if k & (k - 1) or k > 2 ** LOG2_STEPS:
            raise ValueError(
                f"n_steps must be a power of two <= {2 ** LOG2_STEPS}; the shortcut "
                f"objective is only trained at dyadic step sizes, got {k}")
        d = 1.0 / k
        log2d = torch.full((b,), math.log2(k), device=h.device)
        tau = torch.zeros(b, device=h.device)
        for _ in range(k):
            x = x + d * self.vfield(x, tau, log2d, h, a, o)
            tau = tau + d
        return x * self.delta_scale

    def _ddpm_sample(self, x, h, a, o, k: int):
        """Strided DETERMINISTIC sampling, so the DDPM arm is costed at the same K.

        No noise is drawn per step: the only randomness is the initial `x`. That is a
        DDIM-style traversal, not ancestral DDPM, and it is what makes the same-noise
        `few_step_fidelity` test well defined -- with per-step draws, two step counts
        consume the generator differently and the comparison measures the RNG.
        `ddpm_steps` is the ladder length; k > ddpm_steps repeats indices.
        """
        abar = self._abar.to(x.device)
        idx = torch.linspace(self.ddpm_steps - 1, 0, k, device=x.device).long()
        b = x.shape[0]
        base = torch.full((b,), float(LOG2_STEPS), device=x.device)
        for i, t in enumerate(idx):
            ab = abar[t]
            eps = self.vfield(x, torch.full((b,), t.item() / self.ddpm_steps,
                                            device=x.device), base, h, a, o)
            x0 = (x - (1 - ab).sqrt() * eps) / ab.sqrt().clamp(min=1e-8)
            # x0 is ill-conditioned at high noise -- abar is clamped to 1e-5, so this
            # divides by ~3e-3 at the top of the ladder and WITHOUT the clip below the
            # sampler reaches 3.6e8 x the target. In a standardised space +-4 sigma is a
            # principled clip.
            x0 = x0.clamp(-4.0, 4.0)
            if i == len(idx) - 1:
                return x0
            # The DDIM update below assumes x = sqrt(ab)*x0 + sqrt(1-ab)*eps for the PAIR
            # it is given. Clipping x0 breaks that identity, so eps must be restored from
            # the clipped x0 or every step injects an inconsistency -- which accumulates,
            # making MORE steps WORSE. Measured on a deterministic toy residual, error
            # relative to the target: 0.863 (K=4), 0.267 (K=16), 2.198 (K=100) with raw
            # eps, against 0.963 / 0.335 / 0.300 -- monotone -- once it is recomputed.
            # The legacy `DiffusionDynamics` is immune by construction: its ancestral
            # update is the posterior mean coef1*x0 + coef2*xt, which never touches eps.
            eps = (x - ab.sqrt() * x0) / (1 - ab).clamp(min=1e-8).sqrt()
            ab_prev = abar[idx[i + 1]]
            x = ab_prev.sqrt() * x0 + (1 - ab_prev).sqrt() * eps
        return x

    @torch.no_grad()
    def step_distribution(self, h: torch.Tensor, pos: torch.Tensor, aa: torch.Tensor,
                          n_samples: int = 8) -> dict[str, torch.Tensor]:
        """`n_samples` independent transitions -> mean, variance, and the samples.

        The variance is what H2 compares against ensemble disagreement, and the samples
        are what `candidate_diversity_ratio` is measured on.
        """
        s = torch.stack([self.step(h, pos, aa) for _ in range(n_samples)], dim=0)
        return {"mean": s.mean(0), "var": s.var(0, correction=0), "samples": s}


def _cosine_alpha_bar(steps: int) -> torch.Tensor:
    """Nichol & Dhariwal cosine schedule."""
    t = torch.linspace(0, 1, steps + 1)
    f = torch.cos((t + 0.008) / 1.008 * math.pi / 2) ** 2
    return (f[1:] / f[0]).clamp(1e-5, 1.0)
