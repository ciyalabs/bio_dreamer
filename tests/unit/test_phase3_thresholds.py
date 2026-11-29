"""The Step 3.2 gate must mean the same thing in plan.yaml and in the code that reads it.

Phase 2 learned this the hard way: `h1_verdict_gp.py` reads H1's conditions out of
`plan.yaml` precisely so a threshold cannot drift from its registration. Phase 3's gate
is asserted in two scripts, so the registered values are pinned here instead.

If a threshold legitimately changes, it changes in `plan.yaml` first and this test is
what forces the code to follow.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def _step(step_id: str) -> dict:
    plan = yaml.safe_load((ROOT / "plan.yaml").read_text())

    def walk(o):
        if isinstance(o, dict):
            if o.get("id") == step_id:
                return o
            for v in o.values():
                if (r := walk(v)) is not None:
                    return r
        elif isinstance(o, list):
            for v in o:
                if (r := walk(v)) is not None:
                    return r
        return None

    s = walk(plan)
    assert s is not None, f"step {step_id} missing from plan.yaml"
    return s


def test_plan_still_carries_the_superseded_reading_as_well_as_the_amendment():
    """The original floor is recorded as a FAIL and kept visible. Deleting it would make
    the amendment look like the gate that was always registered."""
    ts = _step("3.2")["thresholds"]
    old = [t for t in ts if t["metric"] == "latent_effective_rank_ratio"]
    new = [t for t in ts if t["metric"] == "rank_preserved_vs_input"]
    assert len(old) == 1 and old[0]["value"] == 0.5
    assert old[0].get("superseded"), "the original floor must stay marked as superseded"
    assert old[0].get("verdict") == "FAIL"
    assert len(new) == 2, "the amendment is a mean AND a min condition"


def test_code_thresholds_match_the_registered_ones():
    ts = _step("3.2")["thresholds"]
    want = {
        "RANK_FLOOR": next(
            t["value"] for t in ts if t["metric"] == "latent_effective_rank_ratio"),
        "PRESERVED_FLOOR_MEAN": next(
            t["value"] for t in ts
            if t["metric"] == "rank_preserved_vs_input" and t.get("aggregate") == "mean"),
        "PRESERVED_FLOOR_MIN": next(
            t["value"] for t in ts
            if t["metric"] == "rank_preserved_vs_input" and t.get("aggregate") == "min"),
        "ONE_STEP_CEIL_MEAN": next(
            t["value"] for t in ts
            if t["metric"] == "one_step_vs_identity" and t.get("aggregate") == "mean"),
        "ONE_STEP_CEIL_MAX": next(
            t["value"] for t in ts
            if t["metric"] == "one_step_vs_identity" and t.get("aggregate") == "max"),
    }
    for script in ("scripts/train_wm_b.py", "scripts/collect_phase3.py"):
        src = (ROOT / script).read_text()
        for name, value in want.items():
            m = re.search(rf"^{name}\s*=\s*([0-9.]+)", src, re.M)
            assert m, f"{script} does not define {name}"
            assert float(m.group(1)) == value, (
                f"{script} has {name} = {m.group(1)} but plan.yaml registers {value}"
            )


def test_the_gate_requires_the_model_to_be_a_model_not_just_high_rank():
    """The rank clauses are ONE-SIDED and an untrained adapter clears them.

    `scripts/where_rank_dies.py` measures 0.71-0.79 preservation at random
    initialisation, so rank alone cannot be the gate. Deleting the one-step clauses
    would make a model that has learned nothing pass Step 3.2.
    """
    ts = _step("3.2")["thresholds"]
    step = [t for t in ts if t["metric"] == "one_step_vs_identity"]
    assert len(step) == 2, "the gate needs a mean AND a max one-step condition"
    assert all(t["op"] == "<=" for t in step), "one-step is an error ratio: lower is better"
    assert all(t.get("added") == "2026-11-29" for t in step), (
        "these were added after the first FAIL and must stay dated as such")
    # calibrated on numbers already in hand, so it is strictly harder, never a rescue
    by_agg = {t["aggregate"]: t["value"] for t in step}
    assert by_agg["mean"] <= 0.25 and by_agg["max"] <= 0.5


def test_step_3_4_deviation_is_registered_not_just_described_in_code():
    """The GB1/HIS3 substitution is a deviation from a registered experiment. It has to
    live in plan.yaml, not only in a docstring, or it is not on the record."""
    s = _step("3.4")
    dev = s.get("deviation")
    assert dev, "step 3.4's deviation must be registered in plan.yaml"
    assert dev.get("registered_before_the_run") is True
    for field in ("what", "why", "what_is_lost", "what_would_restore_it"):
        assert dev.get(field), f"deviation is missing `{field}`"
    ids = {e["id"] for e in s["experiments"]}
    assert {"rollout_2step_gb1", "rollout_his3"} <= ids, (
        "the original experiments stay listed, marked not-run, rather than deleted"
    )
