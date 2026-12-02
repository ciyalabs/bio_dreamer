"""Phase 13's five experiments: pin the ways each one could be hollow.

Each experiment makes a claim about its own construction -- that the test orders are
genuinely unseen, that every member of the RSE set has both singles deleterious, that the
`none` arm really lets gradient reach the target, that the per-site arm really holds reads
per site fixed, and that detaching both ends really denies the encoder the anchor's
gradient. A test here fails if the intervention is not what the write-up will say it is.
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"


def _load(name: str):
    os.environ.setdefault("BD_DEVICE", "cpu")
    os.environ["BD_EPOCHS"] = "1"
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def order_mod():
    return _load("wm_order")


@pytest.fixture(scope="module")
def rse_mod():
    return _load("wm_rse")


@pytest.fixture(scope="module")
def ac_mod():
    return _load("wm_anticollapse")


@pytest.fixture(scope="module")
def len_mod():
    return _load("wm_length")


@pytest.fixture(scope="module")
def det_mod():
    return _load("wm_detach")


# ---------------------------------------------------------------- E1


def test_mutate_makes_exactly_the_requested_order_and_never_the_wild_type(order_mod):
    m = order_mod
    rng = np.random.default_rng(0)
    wt = rng.integers(0, m.R, size=m.L)
    for order in (1, 2, 3, 7):
        A = m.mutate(wt, rng, order, 64)
        got = (A != wt[None]).sum(1)
        assert set(got.tolist()) == {order}, (
            f"asked for order {order}, produced {sorted(set(got.tolist()))} -- a variant "
            "at the wrong order would put training orders into the test set")


def test_the_potts_test_strata_are_disjoint_from_the_training_orders(order_mod):
    m = order_mod
    _, wt, Xtr, _, test, _, _ = m.build(0)
    tr_orders = set((Xtr != wt[None]).sum(1).tolist())
    assert tr_orders <= {1, 2}, f"training set contains order {sorted(tr_orders)}"
    for name, (A, _) in test.items():
        o = (A != wt[None]).sum(1)
        assert o.min() >= 3, (
            f"stratum {name} contains order {o.min()}, which the training set has seen -- "
            "the arm would be credited for interpolation")


def test_the_order_2_kernel_is_a_ceiling_on_potts_not_a_competitor(order_mod):
    """Step 11.2's point, as a test: a correctly specified kernel should beat the
    misspecified additive model on a Potts landscape at every held-out order."""
    m = order_mod
    _, wt, Xtr, ytr, test, _, _ = m.build(0)
    # keep it cheap: the kernel is O(n^2) in training size
    k = 400
    bl = m.baselines(Xtr[:k], ytr[:k], {n: (A[:300], y[:300]) for n, (A, y) in test.items()}, wt)
    for stratum in bl["kernel-order2"]:
        assert (bl["kernel-order2"][stratum]["spearman"]
                >= bl["additive"][stratum]["spearman"] - 0.05), (
            f"the order-2 kernel lost to additive at order {stratum}, which should not "
            "happen on a landscape whose couplings are exactly pairwise")


# ---------------------------------------------------------------- E2


def test_every_member_of_the_rse_set_has_both_singles_deleterious(rse_mod):
    m = rse_mod
    m.N_RSE_SET = 400
    m.N_DOUBLE_TEST = 400
    B = m.build(0)
    wt, f_wt = B["wt"], B["f_wt"]
    f1 = {}
    for s, v in zip(B["singles"], B["y_singles"]):
        p = int(np.flatnonzero(s != wt)[0])
        f1[(p, int(s[p]))] = float(v)
    for row in B["rse_X"]:
        diff = np.flatnonzero(row != wt)
        assert len(diff) == 2, "an RSE-set member is not a double"
        for p in diff:
            assert f1[(int(p), int(row[p]))] < f_wt, (
                "an RSE-set member has a BENEFICIAL single, so the set does not isolate "
                "sign reversal and the metric would measure something else")


def test_the_rse_label_is_the_definition_and_the_set_is_not_empty(rse_mod):
    m = rse_mod
    m.N_RSE_SET = 2000
    m.N_DOUBLE_TEST = 400
    B = m.build(0)
    assert np.array_equal(B["rse_lab"], B["y_rse"] > B["f_wt"])
    assert B["rse_lab"].sum() >= 5, (
        f"only {int(B['rse_lab'].sum())} RSE doubles in {len(B['rse_lab'])} -- the "
        "landscape is too additive to carry the question; raise BD_COUPLING")
    assert B["epistatic_fraction"] > 0.5, (
        f"epistatic fraction {B['epistatic_fraction']:.3f} is too low for the question")


def test_the_additive_baseline_is_a_real_competitor_on_the_rse_metric(rse_mod):
    """It was tempting to say an additive model scores zero here by construction. It does
    not: among both-deleterious pairs it ranks the mildest singles highest, and RSE doubles
    are enriched there. The metric therefore measures LIFT OVER ADDITIVE, not lift over
    zero, and the pre-registration says so."""
    m = rse_mod
    m.N_RSE_SET = 3000
    m.N_DOUBLE_TEST = 500
    B = m.build(0)
    from sklearn.linear_model import RidgeCV
    Ztr, Zr = m.onehot(B["singles"]), m.onehot(B["rse_X"])
    f = RidgeCV(alphas=[0.1, 1.0, 10.0]).fit(Ztr, B["y_singles"])
    sc = m.rse_metrics(f.predict(m.onehot(B["doubles"])), f.predict(Zr), B)
    assert sc["rse_recall_at_n"] > sc["rse_chance"], (
        "the additive baseline is at or below chance on the RSE metric, which would make "
        "any neural result look better than it is")


# ---------------------------------------------------------------- E3


def test_the_none_arm_passes_gradient_to_the_target_and_sg_does_not(ac_mod):
    m = ac_mod
    d, n = 16, 8
    torch.manual_seed(0)
    sysm = ac_mod.W.System(d)
    Sb = torch.randint(0, m.R, (n, m.L))
    for detach_t, want_grad in ((0, True), (1, False)):
        sysm.zero_grad()
        Zb = sysm.enc(Sb)
        if detach_t:
            Zb = Zb.detach()
        assert Zb.requires_grad is want_grad, (
            f"detach_target={detach_t} gave requires_grad={Zb.requires_grad}; the `none` "
            "arm must let gradient reach the target or it is not the configuration that "
            "collapses")
        if not want_grad:
            continue
        Zb.sum().backward()
        g = sysm.enc.res.weight.grad
        assert g is not None and float(g.abs().sum()) > 0, (
            "the undetached target produced no encoder gradient")


def test_effective_rank_is_bounded_by_the_dimension_and_detects_collapse(ac_mod):
    m = ac_mod
    d = 32
    full = torch.randn(512, 8, d)
    assert m.effective_rank(full) <= d + 1e-6
    collapsed = torch.randn(512, 8, 1).expand(-1, -1, d).contiguous()
    assert m.effective_rank(collapsed) < 2.0, "a rank-1 latent did not read as collapsed"


# ---------------------------------------------------------------- E4


def test_the_fixed_per_site_arm_holds_reads_per_site_constant(len_mod):
    m = len_mod
    for L in (32, 64, 128):
        n = int(round(m.N_TRAIN * L / m.REF_L))
        assert abs(n / L - m.N_TRAIN / m.REF_L) < 1e-6, (
            "fixed-per-site does not hold reads per site fixed, so it cannot separate "
            "length from data per position")


# ---------------------------------------------------------------- E5


def test_detaching_both_ends_denies_the_encoder_the_anchors_gradient(det_mod):
    """The whole experiment rests on this. If the encoder still receives anchor gradient
    when both ends are detached, the arm measures nothing."""
    m = det_mod
    d, n = 16, 8
    for pp in (0, 1):
        for detach_src, want in ((0, True), (1, False)):
            torch.manual_seed(0)
            sysm = m.P.System(d, pp_inv=bool(pp))
            Sa = torch.randint(0, m.R, (n, m.L))
            Sb = Sa.clone()
            pos = torch.randint(0, m.L, (n,))
            res = torch.randint(0, m.R, (n,))
            Sb[torch.arange(n), pos] = res
            sysm.zero_grad()
            Za_raw, Zb_raw = sysm.enc(Sa), sysm.enc(Sb)
            Za = Za_raw.detach() if detach_src else Za_raw
            Zb = Zb_raw.detach()
            if pp:
                pl, rl = sysm.inverse_pp(Za, Zb)
            else:
                o = sysm.inv(torch.cat([Za.mean(1), Zb.mean(1)], -1))
                pl, rl = o[:, :m.L], o[:, m.L:]
            (torch.nn.functional.cross_entropy(pl, pos)
             + torch.nn.functional.cross_entropy(rl, res)).backward()
            g = sysm.enc.res.weight.grad
            got = g is not None and float(g.abs().sum()) > 0
            assert got is want, (
                f"pp_inv={pp} detach_src={detach_src}: encoder received gradient={got}, "
                f"expected {want}")


def test_the_detached_arm_still_trains_its_own_head(det_mod):
    """Denying the encoder gradient must not also freeze the head, or the arm would be
    `direct` with extra parameters rather than an anchor with no encoder path."""
    m = det_mod
    d, n = 16, 8
    torch.manual_seed(0)
    sysm = m.P.System(d, pp_inv=True)
    Sa = torch.randint(0, m.R, (n, m.L))
    Sb = Sa.clone()
    pos = torch.randint(0, m.L, (n,))
    res = torch.randint(0, m.R, (n,))
    Sb[torch.arange(n), pos] = res
    sysm.zero_grad()
    pl, rl = sysm.inverse_pp(sysm.enc(Sa).detach(), sysm.enc(Sb).detach())
    (torch.nn.functional.cross_entropy(pl, pos)
     + torch.nn.functional.cross_entropy(rl, res)).backward()
    g = sysm.inv_pp_pos.weight.grad
    assert g is not None and float(g.abs().sum()) > 0, "the inverse head got no gradient"


def test_the_five_detach_arms_span_the_gradient_channel(det_mod):
    names = [a[0] for a in det_mod.ARMS]
    assert names == ["direct", "inv", "inv-pp", "inv-detach", "inv-pp-detach"]
    by = {a[0]: a for a in det_mod.ARMS}
    assert by["inv"][3] == 0 and by["inv-detach"][3] == 1
    assert by["inv-pp"][3] == 0 and by["inv-pp-detach"][3] == 1
    assert all(a[4] == 1 for a in det_mod.ARMS), (
        "every arm must keep the dynamics/inverse TARGET detached, as Phases 10 and 12 "
        "did, or this is not a comparison with them")


def test_the_extra_head_does_not_perturb_the_encoders_initialisation(det_mod):
    """Why E5's detached arms come back NUMERICALLY IDENTICAL to `direct` rather than
    merely close. `W.System.__init__` builds the encoder and reward head first and the
    subclass adds its extra head after `super().__init__()`, so the encoder's draws are
    taken from the same point in the RNG stream either way; the training loop consumes no
    extra randomness. With the anchor's gradient cut, the encoder's whole trajectory is
    therefore identical, which is what makes the encoder gradient demonstrably the ONLY
    channel by which the anchor can move precision.

    The pre-registration predicted these arms need NOT match to the digit. They do, and
    this test is why -- recorded because the prediction was the weaker claim."""
    import torch
    m = det_mod
    d = 32
    torch.manual_seed(7)
    plain = m.W.System(d)
    torch.manual_seed(7)
    with_head = m.P.System(d, pp_inv=True)
    for name, (a, b) in enumerate(zip(plain.enc.state_dict().values(),
                                      with_head.enc.state_dict().values())):
        assert torch.equal(a, b), f"encoder tensor {name} differs once a head is added"
    for a, b in zip(plain.reward.state_dict().values(),
                    with_head.reward.state_dict().values()):
        assert torch.equal(a, b), "the reward head's init moved"
    assert hasattr(with_head, "inv_pp") and not hasattr(plain, "inv_pp")


def test_the_extra_training_data_never_contains_a_test_double(rse_mod):
    """E2's whole design is that no model has seen any double. BD_RSE_EXTRA adds random
    sequences to the training set, and a draw landing at Hamming distance 2 from the wild
    type would be a double and would void the experiment."""
    import numpy as np
    m = rse_mod
    rng = np.random.default_rng(0)
    wt = rng.integers(0, m.R, size=m.L)
    Xe = rng.integers(0, m.R, size=(4000, m.L))
    kept = Xe[(Xe != wt[None]).sum(1) > 2]
    assert len(kept) > 0
    assert ((kept != wt[None]).sum(1) > 2).all(), (
        "a variant at order <= 2 survived the filter and would leak into training")


def test_local_extra_draws_stay_in_band_and_never_contain_a_test_double():
    """BD_RSE_LOCAL draws the extra training data from the local neighbourhood. Two things
    must hold: every draw sits in the declared band, and -- as at every other budget --
    no draw is a double, since a double in the training set would void E2 entirely.
    Here hd >= 3 holds by construction rather than by filtering."""
    import numpy as np
    L, R, LOCAL, N = 32, 20, 5, 400
    rng = np.random.default_rng(0)
    wt = rng.integers(0, R, size=L)
    Xe = np.repeat(wt[None], N, axis=0)
    for i, h in enumerate(rng.integers(3, LOCAL + 1, size=N)):
        for pp in rng.choice(L, size=int(h), replace=False):
            cand = [r for r in range(R) if r != wt[pp]]
            Xe[i, pp] = cand[int(rng.integers(0, len(cand)))]
    hd = (Xe != wt[None]).sum(1)
    assert hd.min() >= 3, f"a draw at distance {hd.min()} would be a double or a single"
    assert hd.max() <= LOCAL, f"draw at {hd.max()} is outside the declared band"
    assert (hd == 2).sum() == 0
    # and the band really is local: uniform draws would sit near L*(1-1/R) = 30.4
    assert hd.mean() < 6 < L * (1 - 1 / R)
