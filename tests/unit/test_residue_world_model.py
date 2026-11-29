"""Step 3.1's per-residue model and the amended Step 3.2 gate's metric."""

import numpy as np
import pytest
import torch
import torch.nn as nn

from biodreamer.world_model import ResidueWorldModelB, residue_diagnostics
from biodreamer.world_model.collapse import effective_rank

B, L, D_IN, D_MODEL = 6, 24, 32, 16


def make(seed=0, **kw):
    torch.manual_seed(seed)
    return ResidueWorldModelB(d_in=D_IN, d_model=D_MODEL, length=L, hidden=32,
                              d_action=8, max_offset=4, seed=seed, **kw)


def batch(seed=0):
    g = torch.Generator().manual_seed(seed)
    z_src = torch.randn(B, L, D_IN, generator=g)
    z_dst = torch.randn(B, L, D_IN, generator=g)
    pos = torch.randint(0, L, (B,), generator=g)
    aa = torch.randint(0, 20, (B,), generator=g)
    return z_src, z_dst, pos, aa


def test_encode_keeps_the_residue_axis():
    """The whole point of Step 3.1: the state must stay (L, d), not collapse to (d,)."""
    m = make()
    h = m.encode(torch.randn(B, L, D_IN))
    assert h.shape == (B, L, D_MODEL)


def test_encode_rejects_a_pooled_state():
    """A (B, d) state would broadcast silently through the adapter and produce garbage
    with the right dtype, so it is refused loudly."""
    m = make()
    with pytest.raises(ValueError, match=r"expected \(B, L, d_in\)"):
        m.encode(torch.randn(B, D_IN))


def test_step_is_residual_so_a_zero_update_is_the_identity():
    m = make()
    for p in m.dynamics[-1].parameters():
        torch.nn.init.zeros_(p)
    h = m.encode(torch.randn(B, L, D_IN))
    _, _, pos, aa = batch()
    assert torch.allclose(m.step(h, pos, aa), h, atol=1e-6)


def test_the_action_changes_the_prediction():
    """If the dynamics head ignored the action, one-step prediction would be the
    identity baseline and `one_step_vs_identity` could not fall below 1."""
    m = make()
    h = m.encode(torch.randn(B, L, D_IN))
    _, _, pos, aa = batch()
    other = (aa + 1) % 20
    assert not torch.allclose(m.step(h, pos, aa), m.step(h, pos, other), atol=1e-5)


def test_position_logits_are_one_per_residue():
    """The per-residue state makes position a per-row readout; the pooled model had to
    predict it from a single vector."""
    m = make()
    z_src, z_dst, _, _ = batch()
    lp, la = m.inverse_logits(m.encode(z_src), m.encode(z_dst))
    assert lp.shape == (B, L)
    assert la.shape == (B, 20)


def test_offset_buckets_are_signed_and_share_one_bucket_beyond_the_clamp():
    """Upstream rows must not be confused with downstream ones -- a substitution's
    effect is not symmetric -- while everything past max_offset is one bucket, because
    distant rows were measured to move similarly."""
    m = make()
    idx = m._offset_bucket(L, torch.tensor([10]))[0]
    assert idx[10].item() == m.max_offset            # offset 0 -> centre
    assert idx[9].item() != idx[11].item()           # -1 and +1 differ
    far = 2 * m.max_offset + 1
    assert idx[0].item() == far and idx[L - 1].item() == far
    assert idx[10 - m.max_offset].item() != far      # exactly at the clamp is kept


def test_offset_buckets_stay_inside_the_embedding():
    m = make()
    for p in (0, 1, L - 1):
        idx = m._offset_bucket(L, torch.tensor([p]))
        assert idx.min() >= 0
        assert idx.max() < m.off_emb.num_embeddings


def test_rank_is_measured_on_rows_not_on_a_repooled_state():
    """The amended gate reads `rank_preserved_vs_input` on (B*L, d). Pooling over L
    before the SVD would reintroduce exactly the rank loss the per-residue state exists
    to avoid, and would silently report a much lower input rank."""
    m = make()
    z_src, z_dst, pos, aa = batch()
    d = residue_diagnostics(m, z_src, z_dst, pos, aa)
    rows = z_dst.reshape(-1, D_IN).numpy()
    pooled = z_dst.mean(1).numpy()

    from biodreamer.world_model import effective_rank
    assert d["input_effective_rank"] == pytest.approx(effective_rank(rows), rel=1e-5)
    assert d["input_effective_rank"] > effective_rank(pooled)


def test_preserved_ratio_is_one_when_the_adapter_is_an_isometry():
    """Sanity anchor for the gate's units. An adapter that loses nothing must score 1.

    The input is built INSIDE the projection's range: a projection is an isometry only
    on vectors it does not truncate, and on a random subspace it distorts the relative
    variances enough to move the effective rank a few percent.
    """
    m = make()
    torch.manual_seed(0)
    q = torch.linalg.qr(torch.randn(D_IN, D_IN))[0][:, :D_MODEL]   # (d_in, d_model)
    m.adapter = type("P", (torch.nn.Module,), {
        "forward": lambda self, x: x @ q})()
    coeff = torch.randn(B * L, 4) @ torch.randn(4, D_MODEL)
    z = (coeff @ q.T).reshape(B, L, D_IN)          # lies in q's column span
    _, _, pos, aa = batch()
    d = residue_diagnostics(m, z, z, pos, aa)
    assert d["rank_preserved_vs_input"] == pytest.approx(1.0, abs=1e-3)


def test_collapsed_adapter_is_caught_by_the_preserved_ratio():
    """The failure the gate exists to detect: an adapter mapping everything to one
    direction must score near zero, not near one."""
    m = make()
    m.adapter = type("C", (torch.nn.Module,), {
        "forward": lambda self, x: torch.cat(
            [x[..., :1], torch.zeros_like(x[..., : D_MODEL - 1])], dim=-1)})()
    z_src, z_dst, pos, aa = batch()
    d = residue_diagnostics(m, z_src, z_dst, pos, aa)
    assert d["rank_preserved_vs_input"] < 0.1


def test_token_head_reads_one_residue_prediction_per_row():
    """Remedy 1 on Step 3.2's ladder. The head must be per-residue: a single prediction
    for the whole state would carry no more information than the reward term and would
    not ask the latent for any extra directions."""
    m = make()
    h = m.encode(torch.randn(B, L, D_IN))
    assert m.token_logits(h).shape == (B, L, 20)


def test_token_head_can_separate_rows_a_low_rank_latent_cannot():
    """The mechanism the remedy relies on: reconstructing L residue identities needs
    many directions, so a latent collapsed to one direction cannot fit it. If a rank-1
    latent could satisfy the token loss, the remedy would be decorative."""
    torch.manual_seed(0)
    m = make()
    # collapse the adapter to a single direction and check the token head cannot
    # distinguish rows that differ only in the directions that were thrown away
    m.adapter = type("C", (torch.nn.Module,), {
        "forward": lambda self, x: torch.cat(
            [x[..., :1], torch.zeros_like(x[..., : D_MODEL - 1])], dim=-1)})()
    z = torch.randn(B, L, D_IN)
    z2 = z.clone()
    z2[..., 1:] = torch.randn_like(z2[..., 1:])     # differs only outside direction 0
    with torch.no_grad():
        a = m.token_logits(m.encode(z))
        b = m.token_logits(m.encode(z2))
    assert torch.allclose(a, b, atol=1e-6)


def test_ema_target_trails_the_online_adapter_and_takes_no_gradient():
    """Remedy 2's mechanism. The target must (a) carry no gradient, or the degenerate
    'flatten the target' solution is still reachable, and (b) actually move toward the
    online weights, or it is a frozen random encoder rather than a trailing teacher."""
    import copy

    m = make()
    target = copy.deepcopy(m.adapter)
    for q in target.parameters():
        q.requires_grad_(False)
    assert all(not q.requires_grad for q in target.parameters())

    first = next(m.adapter.parameters())
    with torch.no_grad():
        first.add_(torch.ones_like(first))        # move the online weights
    decay = 0.9
    before = next(target.parameters()).clone()
    with torch.no_grad():
        for q, o in zip(target.parameters(), m.adapter.parameters()):
            q.mul_(decay).add_(o, alpha=1 - decay)
    after = next(target.parameters())
    online = next(m.adapter.parameters())
    # moved toward the online weights, but not all the way
    assert torch.allclose(after, decay * before + (1 - decay) * online, atol=1e-6)
    assert not torch.allclose(after, online, atol=1e-3)
    assert not torch.allclose(after, before, atol=1e-6)


def test_contrastive_is_near_log_b_when_actions_are_indistinguishable():
    """Remedy 3's whole point. If the dynamics head produces the same prediction
    whatever the action, every logit in a row is equal and the loss sits at log(n) --
    so a collapsed model cannot drive this term down. Contrast with the token loss,
    which a collapsed model reaches 0.0000 on by epoch 1."""
    import math

    m = make()
    for p in m.dynamics[-1].parameters():          # step() becomes the identity
        torch.nn.init.zeros_(p)
    z_src, z_dst, pos, aa = batch()
    h_t, h_next = m.encode(z_src), m.encode(z_dst)
    loss = float(m.contrastive(h_t, h_next, pos, aa))
    assert loss == pytest.approx(math.log(B), rel=1e-4)


def test_contrastive_orders_correct_below_chance_below_wrong():
    """The term has to be informative in both directions, which is what distinguishes it
    from the reconstruction rungs that saturate at zero and stop producing gradient.

    Measured on this fixture at temperature 0.1: a correct target scores 0.24, an
    indistinguishable-action batch scores exactly log(n) = 1.79, and a wrong target
    scores 9.72. It is NOT asserted that a correct target scores ~0 -- the dynamics head
    is residual, so at initialisation `step(h, a)` is close to `h` for every action and
    the off-diagonals are nearly as good as the diagonal.
    """
    import math

    m = make()
    z_src, z_dst, pos, aa = batch()
    with torch.no_grad():
        h_t, h_next = m.encode(z_src), m.encode(z_dst)
        perfect = torch.cat([
            m.step(h_t[i : i + 1], pos[i : i + 1], aa[i : i + 1]) for i in range(B)
        ])
        correct = float(m.contrastive(h_t, perfect, pos, aa, temperature=0.1))
        wrong = float(m.contrastive(h_t, h_next, pos, aa, temperature=0.1))
    chance = math.log(B)
    assert correct < chance < wrong, f"{correct=} {chance=} {wrong=}"


def test_contrastive_target_is_the_diagonal_not_an_arbitrary_pairing():
    """Each state must be matched to ITS OWN action. With every action truly identical
    -- same position AND same residue -- no column can be told from another and the loss
    returns to log(n); that pins the pairing rather than the formula."""
    import math

    m = make()
    z_src, z_dst, _, _ = batch()
    with torch.no_grad():
        h_t, h_next = m.encode(z_src), m.encode(z_dst)
        same_pos = torch.zeros(B, dtype=torch.long)
        same_aa = torch.zeros(B, dtype=torch.long)
        loss = float(m.contrastive(h_t, h_next, same_pos, same_aa))
    assert loss == pytest.approx(math.log(B), rel=1e-4)


# ---------------------------------------------------------------------------
# Step 3.2 fix: the adapter is where the rank dies
# ---------------------------------------------------------------------------

def _adamw(model, lr=0.02):
    """AdamW with weight decay kept OFF the orthogonal parametrisation's coordinates.

    This mirrors `scripts/train_wm_b.py`. Decaying Householder reflectors cannot shrink
    the weight they generate -- its singular values are all 1 -- but it does corrupt
    them: with weight decay on, the adapter weight drops to exactly zero on the first
    step. `test_weight_decay_on_parametrisation_coords_destroys_the_weight` pins that.
    """
    decay, no_decay = [], []
    for n_, q in model.named_parameters():
        if q.requires_grad:
            (no_decay if "parametrizations" in n_ else decay).append(q)
    return torch.optim.AdamW([{"params": decay, "weight_decay": 1e-4},
                              {"params": no_decay, "weight_decay": 0.0}], lr=lr)


def test_weight_decay_on_parametrisation_coords_destroys_the_weight():
    """Regression test for a trap that would have silently invalidated the whole arm.

    Reported as a collapse, this looks exactly like the failure `orth` exists to fix.
    """
    m = ResidueWorldModelB(d_in=32, d_model=8, length=4, hidden=16, adapter_mode="orth")
    bad = torch.optim.AdamW(m.parameters(), lr=0.1, weight_decay=1e-4)
    z = torch.randn(3, 4, 32)
    bad.zero_grad()
    m.encode(z).pow(2).mean().backward()
    bad.step()
    assert float(m.adapter[0].weight.abs().max()) == 0.0, (
        "if this no longer zeroes the weight, torch changed the parametrisation and the "
        "no_decay split in train_wm_b.py can be revisited")


def _low_rank_rows(n=600, d=64, rank=20, seed=0):
    """Rows with a known effective rank, the shape of real per-residue states."""
    g = torch.Generator().manual_seed(seed)
    basis = torch.randn(rank, d, generator=g)
    coef = torch.randn(n, rank, generator=g)
    return coef @ basis


def test_orth_adapter_stays_orthonormal_through_an_optimiser_step():
    """The whole point of `orth` is that it holds DURING training, not just at init."""
    m = ResidueWorldModelB(d_in=32, d_model=8, length=4, hidden=16, adapter_mode="orth")
    opt = _adamw(m, lr=0.1)
    z = torch.randn(3, 4, 32)
    for _ in range(3):
        opt.zero_grad()
        # a loss that WANTS to collapse the latent: drive every row to zero
        m.encode(z).pow(2).mean().backward()
        opt.step()
    w = m.adapter[0].weight                      # (d_model, d_in) = (8, 32)
    assert torch.allclose(w @ w.T, torch.eye(8), atol=1e-4), (
        "orthogonal parametrisation did not survive an optimiser step")


def test_frozen_adapter_does_not_move_but_the_heads_do():
    m = ResidueWorldModelB(d_in=32, d_model=8, length=4, hidden=16, adapter_mode="frozen")
    before = m.adapter[0].weight.clone()
    head_before = m.reward[0].weight.clone()
    opt = torch.optim.AdamW([q for q in m.parameters() if q.requires_grad], lr=0.1)
    z = torch.randn(3, 4, 32)
    opt.zero_grad()
    m.predict_reward(m.encode(z)).pow(2).mean().backward()
    opt.step()
    assert torch.equal(m.adapter[0].weight, before), "frozen adapter moved"
    assert not torch.equal(m.reward[0].weight, head_before), "heads should still train"


def _collapse_arm(mode, recon_w, steps=300, seed=0):
    """Train an adapter against a pressure whose optimum is a rank-1 latent.

    Shrinking every direction equally would NOT lower effective rank -- the measure is
    scale-invariant. A low-rank TARGET is the pressure that does, and it is what a
    dynamics loss applies when flattening its target is the cheapest way to be right.
    """
    z = _low_rank_rows(n=600, d=64, rank=20).reshape(60, 10, 64)
    torch.manual_seed(seed)
    m = ResidueWorldModelB(d_in=64, d_model=32, length=10, hidden=48,
                           adapter_mode=mode, recon=recon_w > 0)
    opt = _adamw(m, lr=0.02)
    torch.manual_seed(1)
    target = torch.randn(32)
    for _ in range(steps):
        opt.zero_grad()
        h = m.encode(z)
        loss = (h - target).pow(2).mean()
        if recon_w:
            loss = loss + recon_w * ((m.reconstruct(h) - z).pow(2).mean() / z.var())
        loss.backward()
        opt.step()
    with torch.no_grad():
        h = m.encode(z)
        preserved = (effective_rank(m.rows(h).numpy())
                     / effective_rank(z.reshape(-1, 64).numpy()))
        r2 = (1 - float((m.reconstruct(h) - z).pow(2).mean() / z.var())
              ) if recon_w else float("nan")
    return preserved, r2


def test_the_free_adapter_collapses_under_a_low_rank_target():
    """The Step 3.2 failure reproduced in miniature."""
    preserved, _ = _collapse_arm("free", 0.0)
    assert preserved < 0.35, f"expected collapse, got {preserved:.3f}"


def test_orthogonality_alone_does_NOT_prevent_the_collapse():
    """A measured negative result, kept because it is the obvious fix and it fails.

    A semi-orthogonal map cannot be rank-deficient, so the intuition is that it cannot
    lose rank. That intuition is wrong for a map that REDUCES dimension: W still chooses
    which d_model-dimensional slice of the input to keep, and training is free to align
    W's null space with the input's signal directions. 1280 -> 256 leaves a 1024-
    dimensional null space, which is more than enough room to hide an input whose
    effective rank is 54-90.
    """
    preserved, _ = _collapse_arm("orth", 0.0)
    assert preserved < 0.35, (
        f"orth held {preserved:.3f}; if orthogonality alone now prevents the collapse, "
        "the reasoning in model.py's adapter_mode comment needs revisiting")


def test_reconstruction_preserves_rank_under_the_same_pressure():
    """The fix. Its optimum IS the input's principal subspace, which is what the gate
    measures, and R^2 is an independent readout that the latent really does retain the
    input -- a rank number alone can be manufactured by noise."""
    preserved, r2 = _collapse_arm("free", 1.0)
    assert preserved > 0.70, f"recon should hold the rank, got {preserved:.3f}"
    assert r2 > 0.80, f"rank held but the input is not recoverable (R2={r2:.3f})"


def test_reconstruct_needs_the_decoder_and_returns_input_shape():
    m = ResidueWorldModelB(d_in=32, d_model=8, length=4, hidden=16)
    with pytest.raises(ValueError, match="recon=True"):
        m.reconstruct(torch.randn(2, 4, 8))
    m2 = ResidueWorldModelB(d_in=32, d_model=8, length=4, hidden=16, recon=True)
    assert m2.reconstruct(torch.randn(2, 4, 8)).shape == (2, 4, 32)


def test_an_orth_checkpoint_round_trips_through_a_rebuilt_model():
    """eval_wm_b rebuilds from `config`; an orth model stores parametrised weights, so a
    rebuild that ignored adapter_mode would silently load nothing into the adapter."""
    m = ResidueWorldModelB(d_in=32, d_model=8, length=4, hidden=16, adapter_mode="orth")
    sd = m.state_dict()
    same = ResidueWorldModelB(d_in=32, d_model=8, length=4, hidden=16, adapter_mode="orth")
    missing, unexpected = same.load_state_dict(sd, strict=False)
    assert not [k for k in missing if k.startswith("adapter")], missing
    assert not unexpected, unexpected
    # `orth` is a single Linear(d_in -> d_model) while `free` is Linear -> GELU ->
    # Linear, so a rebuild that ignored adapter_mode cannot quietly half-load: it raises.
    wrong = ResidueWorldModelB(d_in=32, d_model=8, length=4, hidden=16, adapter_mode="free")
    with pytest.raises(RuntimeError, match="size mismatch"):
        wrong.load_state_dict(sd, strict=False)


def test_adapter_mode_is_validated():
    with pytest.raises(ValueError, match="free|orth|frozen"):
        ResidueWorldModelB(d_in=8, d_model=4, length=2, hidden=4, adapter_mode="nope")
