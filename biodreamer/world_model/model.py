"""World Model B — deterministic latent dynamics over a frozen encoder.

Step 3.1. The pieces the plan fixes, and what each is for:

  adapter          trainable map from the frozen encoder state into the latent the
                   dynamics live in. The encoder stays frozen; this is the only thing
                   that shapes the representation.
  dynamics         deterministic predictor h_{t+1} = f(h_t, a). No EMA target -- the
                   target is `adapter(z_{t+1})` under stop-gradient, following the
                   LeWorldModel design where SIGReg replaces teacher-student machinery.
  inverse head     factorised cross-entropy over position and amino acid, recovering the
                   action from (h_t, h_{t+1}). The action space factorises as L x 20, so
                   two softmaxes are both simpler and stronger than a batch-contrastive
                   objective here.
  SIGReg           pushes the latent distribution towards an isotropic Gaussian. This is
                   the anti-collapse mechanism, and with no EMA it is the ONLY one.

**A warning the plan already carries.** Step 1.4 measured inverse-dynamics recovery at
99.9% top-1 for position and residue from these latents. The anchor task is nearly free,
so its gradient is nearly zero, and it should not be expected to hold the representation
up on its own. That is why collapse is instrumented in `collapse.py` rather than assumed
away, and why the remedy ladder is written down in RESEARCH_PLAN.md before it is needed.
"""

from __future__ import annotations

import torch
from torch import nn


class SIGReg(nn.Module):
    """Sketched isotropic-Gaussian regularisation via random 1-D projections.

    The latent batch is projected onto `n_proj` random unit directions and each
    projection is compared against a standard normal with the Epps-Pulley statistic --
    the squared L2 distance between empirical and target characteristic functions,
    integrated against a Gaussian weight. It is the cheap sketch of "is this
    distribution isotropic Gaussian", which is what makes the full test tractable at
    batch size: a collapsed latent concentrates its projections and the statistic rises
    on every direction at once.

    Reported as well as optimised: `collapse.py` logs it over training, because a
    regulariser that is being satisfied while the rank falls is the failure mode worth
    catching.
    """

    def __init__(self, n_proj: int = 64, n_freq: int = 16, seed: int = 0) -> None:
        super().__init__()
        self.n_proj = n_proj
        g = torch.Generator().manual_seed(seed)
        # frequencies on a fixed grid; the Gaussian weight is folded into the mean
        self.register_buffer("t", torch.linspace(0.1, 3.0, n_freq))
        self.register_buffer("_g_seed", torch.tensor(seed))
        self._gen = g

    def forward(self, h: torch.Tensor) -> torch.Tensor:
        n, d = h.shape
        # drawn on CPU from the seeded generator and then moved: a CUDA generator would
        # make the directions depend on the device, so the same run on CPU and GPU would
        # report different SIGReg values for the same latent
        w = torch.randn(d, self.n_proj, generator=self._gen, dtype=h.dtype).to(h.device)
        w = w / w.norm(dim=0, keepdim=True).clamp(min=1e-12)
        # centre globally and divide by ONE shared scale, never per direction.
        # Standardising each projection to unit variance is the obvious thing and it
        # silently destroys the test: a latent whose variance lives in a single
        # direction projects to a scaled Gaussian on every direction, and once each is
        # rescaled to unit variance it is indistinguishable from isotropic. The
        # statistic then reads ~0 for total collapse. A unit test pins this.
        # For isotropic h with per-element variance s^2 and unit w, w^T h has variance
        # s^2, so the shared scale is exactly what makes the target N(0, 1).
        hc = h - h.mean(0, keepdim=True)
        p = (hc @ w) / (hc.std() + 1e-6)
        # empirical characteristic function at each frequency, against exp(-t^2/2)
        tp = self.t.view(1, 1, -1) * p.unsqueeze(-1)  # (n, n_proj, n_freq)
        re = tp.cos().mean(0) - torch.exp(-0.5 * self.t.pow(2)).view(1, -1)
        im = tp.sin().mean(0)
        weight = torch.exp(-0.5 * self.t.pow(2)).view(1, -1)
        return ((re.pow(2) + im.pow(2)) * weight).sum(-1).mean()


class WorldModelB(nn.Module):
    """Frozen encoder state -> latent -> deterministic one-step dynamics."""

    def __init__(self, d_in: int = 1280, d_model: int = 256, length: int = 256,
                 n_aa: int = 20, d_action: int = 64, hidden: int = 512,
                 seed: int = 0) -> None:
        super().__init__()
        self.d_model = d_model
        self.adapter = nn.Sequential(
            nn.Linear(d_in, hidden), nn.GELU(), nn.Linear(hidden, d_model)
        )
        self.pos_emb = nn.Embedding(length, d_action)
        self.aa_emb = nn.Embedding(n_aa, d_action)
        self.dynamics = nn.Sequential(
            nn.Linear(d_model + 2 * d_action, hidden), nn.GELU(),
            nn.Linear(hidden, hidden), nn.GELU(), nn.Linear(hidden, d_model),
        )
        # inverse dynamics reads the PAIR, so the difference is available to it directly
        self.inverse = nn.Sequential(
            nn.Linear(2 * d_model, hidden), nn.GELU()
        )
        self.inv_pos = nn.Linear(hidden, length)
        self.inv_aa = nn.Linear(hidden, n_aa)
        # reward is read off the latent, so the warm-up has something to shape it with
        self.reward = nn.Sequential(
            nn.Linear(d_model, hidden), nn.GELU(), nn.Linear(hidden, 1)
        )
        self.sigreg = SIGReg(seed=seed)

    def encode(self, z: torch.Tensor) -> torch.Tensor:
        return self.adapter(z)

    def step(self, h: torch.Tensor, pos: torch.Tensor, aa: torch.Tensor) -> torch.Tensor:
        """One deterministic transition in latent space. Residual: the action EDITS."""
        a = torch.cat([self.pos_emb(pos), self.aa_emb(aa)], dim=-1)
        return h + self.dynamics(torch.cat([h, a], dim=-1))

    def inverse_logits(self, h_t: torch.Tensor, h_next: torch.Tensor):
        g = self.inverse(torch.cat([h_t, h_next - h_t], dim=-1))
        return self.inv_pos(g), self.inv_aa(g)

    def predict_reward(self, h: torch.Tensor) -> torch.Tensor:
        return self.reward(h).squeeze(-1)


def dynamics_weight(epoch: int, warmup: int, ramp: int) -> float:
    """Warm-up schedule: reward + inverse only, then ramp the dynamics loss in.

    The proposal's limitations name the moving-target interaction: the dynamics loss is
    computed against a target produced by the same adapter it is training, so letting it
    dominate from step zero lets the model satisfy it by making the target boring. The
    ramp gives the inverse head and the reward head a chance to put structure into the
    latent first.
    """
    if epoch < warmup:
        return 0.0
    if epoch >= warmup + ramp:
        return 1.0
    return (epoch - warmup + 1) / (ramp + 1)


class ResidueWorldModelB(nn.Module):
    """World Model B on the PER-RESIDUE state Step 3.1 registers.

    `WorldModelB` above operates on the mean-pooled state. That was a pipeline validation
    and is kept because its results are published in `results/world_model_B.md`, but
    pooling is the wrong state for this model for a measured reason: the frozen encoder's
    pooled states have effective rank 6-37 of 1280, against 26-70 for its per-residue rows
    (`scripts/state_rank_ceiling.py`). Pooling discards about two thirds of the directions
    the dynamics could use.

    The differences from the pooled model are all forced by the state's shape:

    adapter      applied per row, so a state is `(L, d_model)` rather than `(d_model,)`.
    dynamics     an action is one substitution at one position, so the per-row update is
                 conditioned on that row's OFFSET from the mutated site as well as on the
                 action itself. The offset is bucketed and clamped rather than exact: the
                 propagation measurement found a substitution's effect is a diffuse
                 chain-wide shift (on 735-residue CAPSD a radius-16 window captures 37.6%
                 of it), so distant rows do move, and they move similarly.
    inverse      position is read off per row -- one scalar logit per residue -- which is
                 what the per-residue state makes available and the pooled state cannot.
                 The amino acid is a global property of the edit, so it is read from the
                 mean-pooled difference.
    SIGReg       applied to ROWS, treating `(B * L, d_model)` as the sample. This matches
                 how `rank_preserved_vs_input` is measured for the gate, so the
                 regulariser and the diagnostic are reading the same object.
    """

    def __init__(self, d_in: int = 1280, d_model: int = 256, length: int = 1024,
                 n_aa: int = 20, d_action: int = 64, hidden: int = 512,
                 max_offset: int = 64, latent_norm: bool = False,
                 adapter_mode: str = "free", recon: bool = False,
                 seed: int = 0) -> None:
        super().__init__()
        self.d_model = d_model
        self.length = length
        self.max_offset = max_offset
        # `latent_norm` closes a degenerate direction in the registered objective, and it
        # is OFF by default because the registered architecture does not have it.
        #
        # The inverse head and the token head are cross-entropies on logits read linearly
        # off the latent, so scaling the latent up scales the logits up, sharpens the
        # softmax and lowers both losses -- without the model learning anything. SIGReg
        # cannot oppose that: it divides by `hc.std()` before its normality test, so it is
        # scale-INVARIANT by construction. Nothing else in the registered design bounds
        # the latent's norm.
        #
        # Measured on D7PM05 without it: the dynamics loss runs 8.8 -> 23 -> 65 -> 197
        # over epochs 0-11 while one-step error against the identity baseline degrades
        # from 0.030 to 0.995, i.e. the trained model ends up no better than predicting
        # that nothing changed. A LayerNorm removes the scale direction and leaves the
        # distributional shape, which is the part SIGReg is meant to govern.
        # `adapter_mode` targets the MEASURED cause of the Step 3.2 failure. Pushing
        # real per-residue rows through the trained adapters stage by stage
        # (scripts/where_rank_dies.py) shows the rank is destroyed inside the Linear
        # layers -- D7PM05 goes 68.5 -> 29.0 at the first one -- while GELU RESTORES rank
        # (29.0 -> 46.2). The same architecture at random initialisation preserves
        # 0.71-0.79 of the input rank on all four assays measured, i.e. it clears the 0.7
        # gate BEFORE training and fails it after. The collapse is in the optimisation of
        # those matrices, not in the architecture's capacity.
        #
        #   free    the registered architecture: Linear -> GELU -> Linear, unconstrained.
        #   orth    ONE Linear carrying an orthogonal parametrisation, no hidden layer.
        #           A semi-orthogonal linear map cannot lower the effective rank of its
        #           input's covariance at all -- W Cov(z) W^T has the same spectrum
        #           restricted to W's row space, and the bias shifts the mean without
        #           touching the covariance. So this is a GUARANTEE, not a pressure, and
        #           there is no weight to tune: an anti-collapse term that can be turned
        #           up until the gate passes is not evidence that the gate was met.
        #           The hidden layer and GELU are dropped deliberately. Keeping them with
        #           orthogonal Linears is NOT enough: under a rank-1 target the optimiser
        #           routes around the constraint by saturating the GELU and collapses to
        #           0.29 anyway (`test_orth_resists_a_collapse_pressure...` measures both).
        #           All the nonlinear capacity stays in the dynamics, inverse and reward
        #           heads, which are untouched.
        #   frozen  the registered adapter held at initialisation. A CONTROL, not a
        #           candidate: it bounds preservation and shows how much the adapter's
        #           own learning was contributing in the first place.
        if adapter_mode not in {"free", "orth", "frozen"}:
            raise ValueError(f"adapter_mode must be free|orth|frozen, got {adapter_mode!r}")
        self.adapter_mode = adapter_mode
        ln = [nn.LayerNorm(d_model)] if latent_norm else []
        if adapter_mode == "orth":
            from torch.nn.utils.parametrizations import orthogonal  # noqa: PLC0415
            self.adapter = nn.Sequential(nn.Linear(d_in, d_model), *ln)
            orthogonal(self.adapter[0])
        else:
            self.adapter = nn.Sequential(
                nn.Linear(d_in, hidden), nn.GELU(), nn.Linear(hidden, d_model), *ln,
            )
            if adapter_mode == "frozen":
                for q in self.adapter.parameters():
                    q.requires_grad_(False)
        # An input-reconstruction head. The registered objective never asks the latent to
        # retain the input's directions: inverse-position is solved at 1.000 in one epoch,
        # reward is one-dimensional, and the token head is shared across rows so it costs
        # ~20 directions. Linear reconstruction of the 1280-d row from the 256-d latent is
        # the one term whose optimum IS the input's principal subspace, so it asks for
        # exactly what the gate measures. Off by default -- the registered design has no
        # decoder.
        self.decode = nn.Linear(d_model, d_in) if recon else None
        self.pos_emb = nn.Embedding(length, d_action)
        self.aa_emb = nn.Embedding(n_aa, d_action)
        # 2 * max_offset + 1 signed buckets, plus one shared bucket for "further than
        # max_offset in either direction"
        self.off_emb = nn.Embedding(2 * max_offset + 2, d_action)
        self.dynamics = nn.Sequential(
            nn.Linear(d_model + 3 * d_action, hidden), nn.GELU(),
            nn.Linear(hidden, hidden), nn.GELU(), nn.Linear(hidden, d_model),
        )
        self.inverse = nn.Sequential(
            nn.Linear(2 * d_model, hidden), nn.GELU(), nn.Linear(hidden, 1)
        )
        self.inv_aa = nn.Sequential(
            nn.Linear(2 * d_model, hidden), nn.GELU(), nn.Linear(hidden, n_aa)
        )
        self.reward = nn.Sequential(
            nn.Linear(d_model, hidden), nn.GELU(), nn.Linear(hidden, 1)
        )
        # Remedy 1 on Step 3.2's ladder: an explicit masked-token readout. Without it
        # the objective needs very few directions -- inverse-position is solved at 1.000
        # within one epoch and reward is one-dimensional -- so nothing asks the latent to
        # span its input. Reconstructing the residue identity at every position asks for
        # L x 20 bits and cannot be satisfied by a low-rank latent.
        self.token = nn.Linear(d_model, n_aa)
        self.sigreg = SIGReg(seed=seed)

    def token_logits(self, h: torch.Tensor) -> torch.Tensor:
        """`(B, L, d_model)` -> `(B, L, n_aa)`, one residue prediction per row."""
        return self.token(h)

    def encode(self, z: torch.Tensor) -> torch.Tensor:
        """`(B, L, d_in)` -> `(B, L, d_model)`."""
        if z.ndim != 3:
            raise ValueError(f"expected (B, L, d_in), got {tuple(z.shape)}")
        return self.adapter(z)

    def _offset_bucket(self, length: int, pos: torch.Tensor) -> torch.Tensor:
        """Signed, clamped row offset from the mutated site -> embedding index."""
        rows = torch.arange(length, device=pos.device).view(1, -1)
        off = rows - pos.view(-1, 1)
        far = off.abs() > self.max_offset
        idx = off.clamp(-self.max_offset, self.max_offset) + self.max_offset
        return idx.masked_fill(far, 2 * self.max_offset + 1)

    def step(self, h: torch.Tensor, pos: torch.Tensor, aa: torch.Tensor) -> torch.Tensor:
        """One deterministic transition. Residual, per row: the action EDITS the state."""
        b, length, _ = h.shape
        a = torch.cat([self.pos_emb(pos), self.aa_emb(aa)], dim=-1)  # (B, 2*d_action)
        a = a.unsqueeze(1).expand(b, length, a.shape[-1])
        o = self.off_emb(self._offset_bucket(length, pos))           # (B, L, d_action)
        return h + self.dynamics(torch.cat([h, a, o], dim=-1))

    def inverse_logits(self, h_t: torch.Tensor, h_next: torch.Tensor):
        pair = torch.cat([h_t, h_next - h_t], dim=-1)        # (B, L, 2*d_model)
        pos_logits = self.inverse(pair).squeeze(-1)          # (B, L) -- one per residue
        aa_logits = self.inv_aa(pair.mean(1))                # (B, n_aa)
        return pos_logits, aa_logits

    def predict_reward(self, h: torch.Tensor) -> torch.Tensor:
        return self.reward(h.mean(1)).squeeze(-1)

    def reconstruct(self, h: torch.Tensor) -> torch.Tensor:
        """`(B, L, d_model)` -> `(B, L, d_in)`. Raises if the decoder is off."""
        if self.decode is None:
            raise ValueError("model was built without recon=True")
        return self.decode(h)

    def rows(self, h: torch.Tensor) -> torch.Tensor:
        """`(B, L, d)` -> `(B * L, d)`, the sample SIGReg and the rank gate both use."""
        return h.reshape(-1, h.shape[-1])

    def contrastive(self, h_t: torch.Tensor, h_next: torch.Tensor,
                    pos: torch.Tensor, aa: torch.Tensor,
                    temperature: float = 0.1) -> torch.Tensor:
        """Remedy 3 on Step 3.2's ladder: the action-contrastive (AC-MTM) objective.

        Remedies 1 and 2 were measured to fail, and remedy 1's failure has a reason that
        rules out a whole class: every *reconstruction* target is already linearly present
        in the frozen encoder's rows, so the model solves it immediately and the term
        stops producing gradient. The way out is a task that is **discriminative over
        actions** rather than reconstructive.

        Each row of the batch predicts its own next state under its OWN action, and must
        match it better than the predictions made under every OTHER action in the batch.
        Formally an InfoNCE over the batch's actions, with the true action as positive:

            logits[i, j] = -|| step(h_t[i], a_j) - h_next[i] ||^2 / temperature

        and the target is the diagonal. This cannot be satisfied by a collapsed latent:
        if different actions produce nearly the same prediction, every logit in a row is
        nearly equal and the loss stays at log(B). Telling B actions apart needs enough
        directions to separate them, which is exactly the pressure the rank gate measures
        and the one thing the other rungs never applied.

        Cost is B times the dynamics head per batch, so it is computed on a subsample of
        the batch (`n_neg`) rather than the whole of it.
        """
        b = h_t.shape[0]
        n = min(b, 32)
        idx = torch.randperm(b, device=h_t.device)[:n]
        ht, hn = h_t[idx], h_next[idx]
        # predictions of every one of the n states under every one of the n actions
        preds = torch.stack([
            self.step(ht, pos[idx][j].expand(n), aa[idx][j].expand(n))
            for j in range(n)
        ], dim=1)                                        # (n, n_actions, L, d)
        d2 = (preds - hn.unsqueeze(1)).pow(2).flatten(2).sum(-1)   # (n, n_actions)
        logits = -d2 / max(temperature, 1e-6)
        target = torch.arange(n, device=h_t.device)
        return nn.functional.cross_entropy(logits, target)
