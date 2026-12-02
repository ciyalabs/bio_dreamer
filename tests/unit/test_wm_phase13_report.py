"""The Phase 13 reporter must survive its own inputs, unattended.

It runs once, hours after the grid is launched, with nobody watching. A crash there loses
the scoring of five pre-registered experiments, so these tests fabricate shards and check
that every registered prediction is scored and every output document is written -- and that
a missing experiment degrades to a skip rather than taking the other four down with it.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"


def _load(tmp: Path):
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location("wm_phase13_report",
                                                  SCRIPTS / "wm_phase13_report.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["wm_phase13_report"] = mod
    spec.loader.exec_module(mod)
    mod.RES = tmp
    mod.VERDICTS.clear()
    return mod


ORDERS = ["3", "4", "5-6", "7-8", "9-28"]


def _shards(tmp: Path, seeds=range(5), dims=(64, 128)):
    for s in seeds:
        order = []
        for i, o in enumerate(ORDERS):
            for name in ("additive", "additive+count", "kernel-order2"):
                order.append({"d": None, "seed": s, "arm": name, "order": o,
                              "precision_at_k": 0.1, "spearman": 0.5 + 0.01 * i})
            for d in dims:
                for arm in ("direct", "dyn", "dyn-pp", "inv-pp", "sig0.1", "all-pp"):
                    row = {"d": d, "seed": s, "arm": arm, "order": o,
                           "precision_at_k": 0.2, "spearman": 0.3 + 0.01 * i,
                           "n_params": 1000}
                    if arm in ("dyn", "dyn-pp", "all-pp"):
                        row["latent_mse_vs_fixed_ref"] = 1.0 + 0.5 * i
                    order.append(row)
        (tmp / f"wm_order_his3_s{s}.json").write_text(json.dumps(order))
        (tmp / f"wm_order_potts_s{s}.json").write_text(json.dumps(order))

        rse = []
        for name in ("additive", "additive+count"):
            rse.append({"d": None, "seed": s, "arm": name, "precision_at_k": 0.5,
                        "rse_recall_at_n": 0.25, "rse_chance": 0.015, "rse_lift": 16.0,
                        "rse_spearman": 0.3, "n_rse": 60, "rse_set_size": 4000,
                        "epistatic_fraction": 0.85, "rse_above_median": 0.8})
        for d in dims:
            for arm in ("direct", "dyn", "dyn-pp", "inv-pp", "sig0.1", "all-pp"):
                rse.append({"d": d, "seed": s, "arm": arm, "precision_at_k": 0.3,
                            "rse_recall_at_n": 0.10, "rse_chance": 0.015, "rse_lift": 6.0,
                            "rse_spearman": 0.2, "n_rse": 60, "rse_set_size": 4000,
                            "epistatic_fraction": 0.85, "rse_above_median": 0.6})
        (tmp / f"wm_rse_s{s}.json").write_text(json.dumps(rse))

        ac = []
        for d in dims:
            for arm, er, k8 in (("direct", 0.9, 3.0), ("none", 0.03, 1.4), ("sg", 0.8, 1.5),
                                ("sg+sigreg", 0.85, 1.5), ("ema", 0.8, 1.9),
                                ("ema+varcov", 0.9, 2.0)):
                ac.append({"d": d, "seed": s, "arm": arm, "precision_at_k": 0.11,
                           "spearman": 0.5, "one_step_latent_mse": 0.03,
                           "one_step_vs_do_nothing": 1.1, "inv_acc_pos": 0.03,
                           "inv_acc_res": 0.05, "latent_var": 1.0,
                           "effective_rank": er * d, "effective_rank_ratio": er,
                           "rollout_k1_vs_fixed_ref": 1.0, "rollout_k2_vs_fixed_ref": 1.2,
                           "rollout_k4_vs_fixed_ref": 1.3, "rollout_k8_vs_fixed_ref": k8})
        (tmp / f"wm_anticollapse_s{s}.json").write_text(json.dumps(ac))

        det = []
        for d in dims:
            for arm, ds, p, acc in (("direct", 0, 0.120, 0.03), ("inv", 0, 0.070, 0.03),
                                    ("inv-pp", 0, 0.085, 0.93), ("inv-detach", 1, 0.118, 0.60),
                                    ("inv-pp-detach", 1, 0.119, 0.90)):
                det.append({"d": d, "seed": s, "arm": arm, "lam_inv": 0 if arm == "direct" else 1,
                            "pp_inv": int("pp" in arm), "detach_src": ds, "detach_tgt": 1,
                            "precision_at_k": p, "spearman": 0.5, "inv_acc_pos": acc,
                            "inv_acc_res": acc, "inv_chance_pos": 1 / 32,
                            "inv_chance_res": 1 / 20, "n_params": 1000})
        (tmp / f"wm_detach_s{s}.json").write_text(json.dumps(det))

    for s in range(3):
        ln = []
        for sc, drop in (("fixed-budget", 0.15), ("fixed-per-site", 0.05)):
            for i, L in enumerate((32, 64, 128, 256)):
                for h in (1, 2, 4, 8, 9):
                    ln.append({"L": L, "seed": s, "scale": sc, "d": 128, "horizon": h,
                               "n_train": 4000, "reads_per_site": 4000 / L,
                               "precision_at_k": 0.1, "spearman": 0.5, "fit_s": 10,
                               "latent_mse": 1.0, "latent_mse_vs_fixed_ref": 1.5,
                               "reward_corr_rollout_vs_encoder": (
                                   0.99 if h == 1 else 0.95 - drop * i),
                               "reward_corr_rollout_vs_true": 0.5,
                               "reward_corr_encoder_vs_true": 0.9})
        (tmp / f"wm_length_s{s}.json").write_text(json.dumps(ln))


def test_every_registered_prediction_is_scored_and_every_document_written(tmp_path):
    m = _load(tmp_path)
    _shards(tmp_path)
    m.main()
    tags = {t for t, *_ in m.VERDICTS}
    expected = {"E1.1", "E1.2", "E1.3", "E2.1", "E2.2", "E2.3",
                "E3.1", "E3.2", "E3.3", "E4.1", "E4.2", "E4.3",
                "E5.1", "E5.2", "E5.3"}
    assert tags == expected, f"not scored: {sorted(expected - tags)}"
    for doc in ("wm_order.md", "wm_rse.md", "wm_anticollapse.md", "wm_length.md",
                "wm_detach.md"):
        p = tmp_path / doc
        assert p.exists() and p.stat().st_size > 200, f"{doc} missing or stub"


def test_a_missing_experiment_does_not_take_the_others_down(tmp_path):
    m = _load(tmp_path)
    _shards(tmp_path)
    for f in tmp_path.glob("wm_detach_s*.json"):
        f.unlink()
    m.main()
    tags = {t for t, *_ in m.VERDICTS}
    assert "E5.1" not in tags, "E5 scored with no data"
    assert {"E1.1", "E2.2", "E3.3", "E4.1"} <= tags, "a missing shard set broke the rest"


def test_the_fabricated_outcome_is_scored_the_way_the_amendment_says(tmp_path):
    """The fixture encodes the outcome the amendment calls the informative one for E5:
    precision recovers when the gradient is cut, and the head still learns."""
    m = _load(tmp_path)
    _shards(tmp_path)
    m.main()
    v = {t: p for t, _, p, _ in m.VERDICTS}
    assert v["E5.1"] is True and v["E5.2"] is True and v["E5.3"] is True
    assert v["E3.1"] is True, "an effective_rank_ratio of 0.03 should read as collapsed"
    assert v["E4.1"] is True, "a monotone fall in L should pass E4.1"
    assert v["E2.2"] is True, "additive ahead of every arm should pass E2.2"


def test_the_dedup_separates_a_duplicate_from_a_legitimate_repeat(tmp_path):
    """Phase 10's cell counts were inflated by keying the dedup on the shard tag. The key
    includes the measured value, so an identical re-run collapses and a real repeat does not."""
    m = _load(tmp_path)
    rows = [{"d": 64, "seed": 0, "arm": "direct", "precision_at_k": 0.12},
            {"d": 64, "seed": 0, "arm": "direct", "precision_at_k": 0.12}]
    (tmp_path / "wm_detach_sA.json").write_text(json.dumps(rows))
    (tmp_path / "wm_detach_sB.json").write_text(json.dumps(
        [{"d": 64, "seed": 0, "arm": "direct", "precision_at_k": 0.14}]))
    got = m.load("wm_detach_s*.json", ("d", "seed", "arm", "precision_at_k"))
    assert len(got) == 2, f"expected the duplicate collapsed and the repeat kept, got {got}"


def test_exact_ties_are_not_counted_as_losses_by_the_sign_test(tmp_path):
    """E5's detached arms came back numerically identical to `direct` in every cell. The
    first version counted those ties as losses and printed `0/10, p = 0.002` -- a
    significant DEFEAT for a result that is perfect identity. Ties are excluded, which is
    both the standard convention and the only honest reading."""
    m = _load(tmp_path)
    p, w, n, ties = m.sign_p([0.0] * 10)
    assert (w, n, ties) == (0, 0, 10) and p != p, (
        "ten exact ties must yield no testable cells and an undefined p, not a verdict")
    p, w, n, ties = m.sign_p([0.0, 0.0, 0.01, -0.01, 0.01])
    assert (w, n, ties) == (2, 3, 2), "ties must be dropped and the rest tested"


def test_no_document_is_written_for_an_experiment_with_no_data(tmp_path):
    """A header-only document in results/ reads as a finished experiment with nothing in
    it. E1's was committed that way once; the reporter now declines to write one."""
    m = _load(tmp_path)
    m.main()
    for doc in ("wm_order.md", "wm_rse.md", "wm_anticollapse.md", "wm_length.md",
                "wm_detach.md"):
        assert not (tmp_path / doc).exists(), f"{doc} written with no shards at all"


def test_a_stray_tag_does_not_merge_into_a_seed_shard_glob(tmp_path, monkeypatch):
    """A smoke run wrote `wm_rse_smoke.json` on the pod, and the loose `wm_rse_s*.json`
    glob would have merged it into E2's 608-read baseline without a word. Seed shards are
    always `_s<digit>`, so the glob says so."""
    import json
    import scripts.wm_phase13_report as R
    monkeypatch.setattr(R, "RES", tmp_path)
    (tmp_path / "wm_rse_s0.json").write_text(json.dumps(
        [{"d": 64, "seed": 0, "arm": "additive", "rse_recall_at_n": 0.25}]))
    (tmp_path / "wm_rse_smoke.json").write_text(json.dumps(
        [{"d": 64, "seed": 9, "arm": "additive", "rse_recall_at_n": 0.99}]))
    rows = R.load("wm_rse_s[0-9].json", ("d", "seed", "arm"))
    assert len(rows) == 1, f"the stray tag leaked in: {rows}"
    assert all(r["seed"] != 9 for r in rows)
    assert len(R.load("wm_rse_s*.json", ("d", "seed", "arm"))) == 2  # the defect, pinned
