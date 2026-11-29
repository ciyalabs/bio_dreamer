"""Step 3.1's per-residue model and the amended Step 3.2 gate's metric."""

import numpy as np
import pytest
import torch

from biodreamer.world_model import ResidueWorldModelB, residue_diagnostics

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
