"""`--inverse-weight` must actually remove the inverse-dynamics head's gradient.

Step 7.1's `abl_inverse_head` is a claim about what the head contributes, so a flag that
is accepted and then ignored would produce two identical arms and a confident "the head
does nothing". Both halves are pinned: the loss assembly weights the term in EVERY
training path, and a run at weight 0 leaves the head at chance while the same run at the
registered weight 1.0 does not.
"""

import re
import types
from pathlib import Path

import numpy as np
import pytest

torch = pytest.importorskip("torch")

ROOT = Path(__file__).resolve().parents[2]


def _load():
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "train_wm_b", ROOT / "scripts" / "train_wm_b.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_no_training_path_adds_the_inverse_loss_unweighted():
    """A new path that forgets the weight is the regression this catches."""
    src = (ROOT / "scripts" / "train_wm_b.py").read_text()
    assignments = re.findall(r"^\s*loss = \(?(.+?)\)?\n(?=\s*opt\.zero_grad)",
                             src, re.M | re.S)
    assert assignments, "no loss assembly found -- has the script been restructured?"
    for expr in assignments:
        flat = " ".join(expr.split())
        assert "l_inv" in flat, f"loss assembly without an inverse term: {flat}"
        assert "args.inverse_weight * l_inv" in flat, (
            f"l_inv is added unweighted, so --inverse-weight is silently ignored: {flat}"
        )


def _tiny_transitions(n_states=512, length=6, n_aa=20, seed=0):
    """A synthetic pooled transition set where the action IS recoverable.

    Each state's vector carries its position and amino acid in dedicated coordinates, so
    a trained inverse head can reach them and an untrained one cannot. Without that the
    test would pass for the wrong reason: a head that cannot learn the task looks exactly
    like a head that was switched off.
    """
    rng = np.random.default_rng(seed)
    d = 32
    z = rng.normal(size=(n_states, d)).astype(np.float32) * 0.1
    pos = rng.integers(0, length, size=n_states)
    aa = rng.integers(0, n_aa, size=n_states)
    z[np.arange(n_states), pos] += 4.0
    z[np.arange(n_states), length + (aa % (d - length))] += 4.0
    src = np.arange(n_states)
    dst = (np.arange(n_states) + 1) % n_states
    class _Tr:
        def __len__(self):
            return n_states

    tr = _Tr()
    tr.z, tr.src, tr.dst = z, src, dst
    tr.position, tr.aa = pos[dst], aa[dst]
    tr.score = rng.normal(size=n_states).astype(np.float32)
    tr.assay = "synthetic"
    return tr


def _args(mod, **over):
    # `warmup == epochs` holds the dynamics weight at zero for the whole run. That is
    # deliberate: the ablation is about the inverse term, and with the dynamics loss two
    # orders of magnitude larger it shapes the adapter by itself and the head stays at
    # chance in BOTH arms -- which would make the test pass for the wrong reason.
    a = dict(seed=0, d_model=16, lr=5e-2, epochs=30, warmup=30, ramp=1, batch=64,
             sigreg=1.0, clip_grad=0.0, inverse_weight=1.0)
    a.update(over)
    return types.SimpleNamespace(**a)


@pytest.mark.parametrize("weight,recoverable", [(1.0, True), (0.0, False)])
def test_weight_zero_leaves_the_head_at_chance(weight, recoverable):
    mod = _load()
    tr = _tiny_transitions()
    out = mod.run_one(tr, _args(mod, inverse_weight=weight), torch.device("cpu"))
    top1 = out["final"]["inverse_position_top1"]
    chance = 1.0 / 6  # `length` positions
    if recoverable:
        assert top1 > 3 * chance, (
            f"the registered weight 1.0 only reached {top1:.3f} on a task built to be "
            "recoverable -- the test's own premise has broken, not the flag"
        )
    else:
        assert top1 < 2 * chance, (
            f"weight 0 still recovers the action at {top1:.3f}; the term is not off"
        )
