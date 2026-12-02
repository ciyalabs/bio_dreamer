"""The per-position auxiliary heads must differ from the pooled ones in the one way claimed.

`scripts/wm_perpos.py` argues that the inverse-dynamics anchor failed in Phase 10 because
its head read a mean-pooled latent and so could not learn its own task. Two ways that
argument could be hollow, both pinned here:

  * if the per-position head were simply BIGGER, a win would be capacity, not plumbing;
  * if the reproducing arms did not actually reproduce, the experiment would not be arguing
    with the result it claims to be arguing with -- so `System(d)` with no per-position head
    must consume an RNG stream identical to `wm_thesis.System(d)`, parameter for parameter.

The mechanism itself is also tested rather than asserted: on frozen synthetic latents where
one position differs, the per-position head recovers the position far above chance and the
pooled head stays at it.
"""

import os
from pathlib import Path

import pytest

os.environ.setdefault("BD_DEVICE", "cpu")
torch = pytest.importorskip("torch")

ROOT = Path(__file__).resolve().parents[2]


def _load():
    import importlib.util
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location(
        "wm_perpos", ROOT / "scripts" / "wm_perpos.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def mod():
    return _load()


def test_arms_without_a_per_position_head_match_wm_thesis_parameter_for_parameter(mod):
    """The four reproducing arms are the harness check. They are only a check if the model
    they build is bit-identical to the one the ablation built, which requires constructing
    no extra modules -- any module added unconditionally shifts every later init draw."""
    import wm_thesis as W

    torch.manual_seed(0)
    ref = W.System(32)
    torch.manual_seed(0)
    here = mod.System(32)
    ra, ha = dict(ref.named_parameters()), dict(here.named_parameters())
    assert set(ra) == set(ha), (
        f"extra/missing parameters with no per-position head: "
        f"{set(ha) ^ set(ra)} -- the reproducing arms can no longer reproduce")
    for k in ra:
        assert torch.equal(ra[k], ha[k]), f"{k} differs: the RNG stream has shifted"


def test_the_reproducing_arms_really_are_plain(mod):
    """A reproducing arm with a per-position flag set would silently make the harness check
    pass against the wrong model."""
    for name, _ld, _li, pd_, pi, at, gt in mod.ARMS:
        if name in mod.REPRODUCES:
            assert not (pd_ or pi or at or gt), (
                f"{name} is listed as reproducing the ablation but is not plain")


def test_every_arm_tuple_has_the_fields_fit_unpacks(mod):
    for a in mod.ARMS:
        assert len(a) == 7, f"{a[0]}: {len(a)} fields, fit() unpacks 7"


def test_the_per_position_inverse_head_is_not_bigger_than_the_pooled_one(mod):
    """A win must not be buyable with parameters."""
    d = 128
    torch.manual_seed(0)
    m = mod.System(d, pp_inv=True)
    pooled = sum(p.numel() for p in m.inv.parameters())
    perpos = sum(p.numel() for n, p in m.named_parameters() if n.startswith("inv_pp"))
    assert perpos < pooled, (
        f"per-position inverse head has {perpos:,} parameters against the pooled head's "
        f"{pooled:,}; a precision gain would be confounded with capacity")


def test_mean_pooling_is_untouched_unless_the_arm_asks_for_attention(mod):
    torch.manual_seed(0)
    Z = torch.randn(4, mod.L, 16)
    assert torch.equal(mod.System(16).pool(Z), Z.mean(1))
    assert not torch.equal(mod.System(16, attn_pool=True).pool(Z), Z.mean(1))


def test_the_pooled_dynamics_head_predicts_one_delta_for_every_position(mod):
    """This is the defect the per-position dynamics head fixes, and the claim in the
    script's docstring. If the pooled head ever stopped broadcasting, the comparison
    would be measuring something else."""
    d = 16
    torch.manual_seed(0)
    m = mod.System(d, pp_dyn=True).eval()
    Za = torch.randn(3, mod.L, d)
    a = torch.randn(3, d)
    with torch.no_grad():
        pooled_delta = m.dyn(torch.cat([Za.mean(1), a], -1))[:, None, :].expand_as(Za)
        pp_delta = m.dynamics_pp(Za, a) - Za
    assert torch.allclose(pooled_delta[:, 0], pooled_delta[:, 1]), (
        "the pooled dynamics delta is supposed to be position-independent")
    assert not torch.allclose(pp_delta[:, 0], pp_delta[:, 1]), (
        "the per-position dynamics head is still producing one delta for every position")


def _accuracy(head, params, pos, res, ntr, steps=400):
    opt = torch.optim.Adam(params, lr=1e-2)
    f = torch.nn.functional
    for _ in range(steps):
        opt.zero_grad()
        pl, rl = head(slice(0, ntr))
        (f.cross_entropy(pl, pos[:ntr]) + f.cross_entropy(rl, res[:ntr])).backward()
        opt.step()
    with torch.no_grad():
        pl, _ = head(slice(ntr, None))
    return float((pl.argmax(-1) == pos[ntr:]).float().mean())


def test_the_per_position_head_can_learn_the_action_and_the_pooled_head_cannot(mod):
    """The mechanism, measured on frozen latents so only the head's reach is at issue.

    Za is random per position; Zb replaces one position with a residue-specific vector.
    The per-position head sees where they differ. The pooled head sees only
    (v_res - Za[pos]) / L added to a mean it cannot invert, so the position is not there
    to be read -- which is exactly why its held-out accuracy sat at chance in
    `results/wm_inv_probe_d128.md`.
    """
    L, R, d, N, ntr = mod.L, mod.R, 16, 3000, 2000
    torch.manual_seed(0)
    m = mod.System(d, pp_inv=True)
    Za = torch.randn(N, L, d)
    pos = torch.randint(0, L, (N,))
    res = torch.randint(0, R, (N,))
    Zb = Za.clone()
    Zb[torch.arange(N), pos] = torch.randn(R, d)[res]

    pp = _accuracy(lambda s: m.inverse_pp(Za[s], Zb[s]),
                   [p for n, p in m.named_parameters() if n.startswith("inv_pp")],
                   pos, res, ntr)
    pooled_head = mod.System(d).inv
    def pooled(s):
        o = pooled_head(torch.cat([Za[s].mean(1), Zb[s].mean(1)], -1))
        return o[:, :L], o[:, L:]
    po = _accuracy(pooled, list(pooled_head.parameters()), pos, res, ntr)

    chance = 1.0 / L
    assert pp > 10 * chance, (
        f"the per-position inverse head reached {pp:.3f} against chance {chance:.3f}; it "
        "cannot express the task either, and the experiment's premise is wrong")
    assert po < 3 * chance, (
        f"the pooled inverse head reached {po:.3f} against chance {chance:.3f} on frozen "
        "latents; mean pooling does not destroy the position after all")
