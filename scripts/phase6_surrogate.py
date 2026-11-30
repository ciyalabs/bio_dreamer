"""Step 6.1 — what the project's reward model actually knows about a held-out landscape.

Phase 5 registered the prediction that H4 fails, and registered the quantity that
decides it: the surrogate's Spearman against the truth, which has to reach about
0.69 at B = 100 for both H4 margins to clear. Phase 5 could only estimate that
requirement on synthetic Potts draws. This measures the left-hand side on a real
four-site landscape, with the real reward model, in the campaign the registered
budget rule defines.

The surrogate is not re-specified here. It is `gp_structure_kernel` from Step 2.4 --
Kermut eq. 4 with the ProteinMPNN site kernel and the MSA Transformer prior mean --
which is the configuration that passed H1 at +0.574, imported from
`scripts/gp_reward.py` rather than reimplemented. The only thing Phase 6 changes is
what it is fitted on: the complete single-mutant scan of the landscape itself, which
is what the registered allocation buys (PREREGISTRATION.md, "Phase 6 -- the protocol").

What it reports, in the order the pre-registration asks for:

  calibration first   Spearman, top-of-distribution precision, interval coverage,
                      and the over-optimism of the surrogate's own top picks
  trust region second the three-part predicate as far as it can be built, its
                      rejection rates, and the ablation

Run:  .venv/bin/python -I scripts/phase6_surrogate.py
Out:  results/phase6_surrogate.json
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gp_reward import (  # noqa: E402
    ExactGP,
    assay_vocabulary,
    fit,
    load_site_data,
    pair_distances,
    rho,
    score_from_matrix,
)

from biodreamer.eval.campaign import load_campaign  # noqa: E402

OUT = Path("results/phase6_surrogate.json")
MPNN = Path("data/processed/mpnn_matrix.npz")
PRIORS = Path("data/processed/phase6_priors.npz")

# The registered prior mean, and the substitute the Phase 6 addendum registers for
# TEV and TrpB4 because the registered one does not exist for them. GB1 is the one
# landscape where both can be read, so the substitution's cost is measured here and
# the measured penalty is what applies to every TEV and TrpB4 number later.
PRIOR_REGISTERED = "MSA_Transformer_ensemble"
PRIOR_SUBSTITUTE = "saprot"   # the backbone H1's passing configuration was read on

LANDSCAPES = ["GB1", "ParD3", "TEV", "TrpB4"]
# Declared sensitivity around the registered allocation. The decisive configuration
# is the complete scan; the rest show how the answer moves with label count, which
# is the quantity Phase 5 said Phase 6 should be spending its effort on.
N_TRAIN_SWEEP = [0, 19, 38, 76]
# BEYOND the registered allocation, and budget-illegal at any B this project reports:
# these draw from order<=2 and answer a different question -- how many true labels
# the surrogate would need to reach the Spearman that H4 requires. That is the
# quantity Phase 5 identified as decisive, and it is worth knowing even though no
# configuration here could be entered into the H4 comparison. Read on order>=3 only,
# so a training point is never also a test point.
LABEL_CURVE = [76, 150, 300, 600, 1200, 2167]
STEPS, LR, SEED = 300, 0.05, 0
CHUNK = 20_000
# Budgets the pre-registration reports H4 at. 1 read for the wild type, len(train)
# for the labels, the remainder for verification.
BUDGETS = [100, 300, 1000]


def _standardise(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mu, sd = x.mean(0), x.std(0) + 1e-8
    return (x - mu) / sd, mu, sd


def _hamming_to_set(variants: np.ndarray, train: np.ndarray) -> np.ndarray:
    """Minimum Hamming distance from each variant to any training variant."""
    out = np.full(len(variants), variants.shape[1], dtype=np.int16)
    for row in train:
        d = (variants != row).sum(axis=1).astype(np.int16)
        np.minimum(out, d, out=out)
    return out


def measure(name: str) -> dict:
    camp = load_campaign(name)
    priors = {
        p: camp.priors[p]
        for p in (PRIOR_REGISTERED, PRIOR_SUBSTITUTE)
        if p in camp.priors
    }
    if not priors:
        raise KeyError(
            f"{name} has neither {PRIOR_REGISTERED} nor {PRIOR_SUBSTITUTE}; it has "
            f"{sorted(camp.priors)} -- run scripts/phase6_priors.py"
        )
    # Which prior is decisive depends on what exists. The registered one is used
    # wherever it exists; on a landscape ProteinGym does not cover, the substitute is,
    # and the Phase 6 addendum requires the penalty measured on GB1 to be quoted
    # beside every such number.
    decisive = PRIOR_REGISTERED if PRIOR_REGISTERED in priors else PRIOR_SUBSTITUTE
    ls = camp.landscape
    rows = camp.feat_rows
    y = ls.fitness[rows]
    wt_fit = ls.wild_type_fitness()
    opt_seq, opt_fit = ls.global_optimum()
    span = opt_fit - wt_fit
    print(f"\n=== {name} ===")
    jr = "n/a" if camp.join_rho is None else f"{camp.join_rho:.6f}"
    print(f"  {ls.n:,} variants, {len(rows):,} with features, join rho {jr}, "
          f"{camp.dropped} unencoded; priors {sorted(camp.priors)}")
    print(f"  wild type {ls.wild_type} at {wt_fit:.4f}; optimum {opt_seq} at {opt_fit:.4f}")

    scan = camp.training_rows()
    order_f = ls.order()[rows]
    low = np.flatnonzero(order_f <= 2)        # the pool the label curve draws from
    test3 = np.flatnonzero(order_f >= 3)      # the scoring the curve is read on
    print(f"  single-mutant scan: {len(scan)} of the {19 * ls.n_sites} possible; "
          f"{len(low):,} variants at order<=2, {len(test3):,} at order>=3")

    site = load_site_data(camp.mpnn_key)
    with np.load(MPNN) as m:
        mpnn = m[camp.mpnn_key]
    # The ProteinMPNN score as the second mean term, exactly as Step 2.4 supplies it.
    # The wild type's substitution string is EMPTY, and the shared `parse_subs` indexes
    # into each token without checking, so scoring it raises IndexError. Its score is 0
    # by definition -- the summed log-odds of no substitutions -- so it is set rather
    # than parsed. Only landscapes whose wild type has a feature row hit this, which is
    # ParD3 and TEV but not GB1, because ProteinGym stores only mutants.
    struct_score = np.zeros(len(camp.mutant))
    _has = np.array([bool(str(m)) for m in camp.mutant])
    if _has.any():
        struct_score[_has] = score_from_matrix(camp.mutant[_has], mpnn, camp.parent)

    emb = camp.emb.astype(np.float64)
    out: dict = {
        "landscape": name,
        "mpnn_key": camp.mpnn_key,
        "priors_available": sorted(camp.priors),
        "decisive_prior": decisive,
        "n_variants": ls.n,
        "n_featured": len(rows),
        "n_unencoded": camp.dropped,
        "join_rho": camp.join_rho,
        "wild_type": ls.wild_type,
        "wild_type_fitness": wt_fit,
        "optimum": opt_seq,
        "optimum_fitness": opt_fit,
        "scan_size": int(len(scan)),
        "configs": {},
    }

    keep: dict = {}   # the registered configuration, for the trust region below
    jobs = [(p, n, "scan") for p in priors for n in N_TRAIN_SWEEP]
    jobs += [(p, n, "curve") for p in priors for n in LABEL_CURVE]
    for prior_name, n_train, kind in jobs:
      f0_all = priors[prior_name]
      if True:
          t0 = time.time()
          label = (
              f"{prior_name}/prior_only" if n_train == 0
              else f"{prior_name}/{'scan' if kind == 'scan' else 'labels'}_{n_train}"
          )
          if label in out["configs"]:
              continue
          if n_train == 0:
              # No label from the landscape at all: the prior mean alone, which is the
              # only genuinely transferred configuration available.
              pred = f0_all.copy()
              var = np.zeros_like(pred)
              pred_scale = None
          else:
              pool = scan if kind == "scan" else low
              tr = (
                  pool
                  if n_train >= len(pool)
                  else np.sort(
                      np.random.default_rng(SEED).choice(pool, n_train, replace=False)
                  )
              )
              te = np.arange(len(rows))
              xtr_s, mu, sd = _standardise(emb[tr])
              ytr = y[tr]
              ytr_s = (ytr - ytr.mean()) / (ytr.std() + 1e-12)
              f0m, f0s = f0_all[tr].mean(), f0_all[tr].std() + 1e-12
              stm, sts = struct_score[tr].mean(), struct_score[tr].std() + 1e-12

              def f0_block(idx):
                  return torch.stack(
                      [
                          torch.tensor((f0_all[idx] - f0m) / f0s),
                          torch.tensor((struct_score[idx] - stm) / sts),
                      ],
                      dim=1,
                  )

              S_tr, S_te, keys, train_cols = assay_vocabulary(
                  camp.mutant[tr], camp.mutant[te]
              )
              train_keys = [keys[i] for i in train_cols]
              dists_cross = [torch.tensor(d) for d in pair_distances(keys, train_keys, site)]
              dists_tr = [d[train_cols] for d in dists_cross]
              str_tr = torch.tensor(S_tr[:, train_cols].toarray())

              xt = torch.tensor(xtr_s)
              yt = torch.tensor(ytr_s)
              f0tr = f0_block(tr)
              gp = fit(xt, yt, f0tr, True, STEPS, LR, SEED,
                       str_tr=str_tr, dists_tr=dists_tr)

              def chunks():
                  for s0 in range(0, len(te), CHUNK):
                      blk = te[s0 : s0 + CHUNK]
                      yield (
                          torch.tensor((emb[blk] - mu) / sd),
                          f0_block(blk),
                          S_te[s0 : s0 + CHUNK],
                      )

              pred_s, var_s = gp.predict(
                  xt, yt, f0tr, chunks(), with_var=True,
                  str_tr=str_tr, dists_tr=dists_tr, dists_cross=dists_cross,
              )
              # back to the landscape's own fitness scale, so over-optimism is in
              # fitness units rather than in whatever the standardisation chose
              pred = pred_s * (ytr.std() + 1e-12) + ytr.mean()
              var = var_s * (ytr.std() + 1e-12) ** 2
              pred_scale = float(ytr.std())

          sd_post = np.sqrt(np.maximum(var, 0.0))
          r = rho(pred, y)
          cfg: dict = {
              "n_train": int(n_train),
              "pool": kind,
              "spearman": r,
              # order>=3 only: the scoring the label curve must be read on, because
              # above 76 labels the training set reaches into order 2
              "spearman_order3plus": rho(pred[test3], y[test3]),
              "pearson": float(np.corrcoef(pred, y)[0, 1]),
              "seconds": round(time.time() - t0, 1),
              "pred_scale": pred_scale,
          }
          # top-of-distribution behaviour: the only region the planner ever visits
          order_pred = np.argsort(pred)[::-1]
          for k in (23, 100, 223, 923):
              top = order_pred[:k]
              best = float(y[top].max())
              cfg[f"top{k}"] = {
                  "best_true_fitness": best,
                  "gain_fraction": (best - wt_fit) / span,
                  "hit_optimum": bool(abs(best - opt_fit) < 1e-9),
                  "mean_true": float(y[top].mean()),
                  "mean_predicted": float(pred[top].mean()),
                  "frac_above_wild_type": float((y[top] > wt_fit).mean()),
              }
              if n_train > 0:
                  gap = float(pred[top].mean() - y[top].mean())
                  cfg[f"top{k}"]["over_optimism"] = gap
                  cfg[f"top{k}"]["over_optimism_in_posterior_sd"] = gap / float(
                      sd_post[top].mean() + 1e-12
                  )
          if n_train > 0:
              z = (y - pred) / (sd_post + 1e-12)
              cfg["calibration"] = {
                  "coverage_1sd": float((np.abs(z) <= 1).mean()),
                  "coverage_2sd": float((np.abs(z) <= 2).mean()),
                  "z_sd": float(z.std()),
                  "mean_posterior_sd": float(sd_post.mean()),
              }
              err = np.abs(pred - y)
              cfg["uncertainty_finds_error"] = {
                  "spearman_all": rho(sd_post, err),
                  "spearman_top1000": rho(sd_post[order_pred[:1000]], err[order_pred[:1000]]),
              }
          if prior_name == decisive and kind == "scan" and n_train >= len(scan):
              keep.update(pred=pred, sd=sd_post, train=tr)
          out["configs"][label] = cfg
          print(f"  {label:34s} spearman {r:+.3f} "
                f"(order>=3 {cfg['spearman_order3plus']:+.3f})  top23 gain "
                f"{cfg['top23']['gain_fraction']:+.3f} hit {int(cfg['top23']['hit_optimum'])}"
                f"  top100 gain {cfg['top100']['gain_fraction']:+.3f}"
                f"  ({cfg['seconds']}s)")

    # ---- the trust region, on the registered allocation ----
    #
    # Three components were registered. The latent-plausibility one cannot be built --
    # no world model exists for a held-out landscape and none can be trained for one --
    # so f0 stands in for it, declared as a deviation in PREREGISTRATION.md. What is
    # here is: mutational distance from the nearest training sequence, GP posterior sd
    # (the Step 2.3 uncertainty, exact rather than ensembled), and f0 plausibility.
    pred, sd_post, tr = keep["pred"], keep["sd"], keep["train"]
    dmin = _hamming_to_set(ls.variants[rows], ls.variants[rows][tr])
    seqs_f = np.array(ls.sequences())[rows]
    opt_row = int(np.flatnonzero(seqs_f == opt_seq)[0])
    f0_reg = priors[decisive]

    tre: dict = {
        "note": "latent plausibility is UNAVAILABLE; f0 substitutes, see PREREGISTRATION.md",
        "mutational": {
            "distance_histogram": {
                int(d): int(c) for d, c in zip(*np.unique(dmin, return_counts=True))
            },
            "max_distance": int(dmin.max()),
            "optimum_distance": int(dmin[opt_row]),
            "reject_fraction_at_threshold": {
                int(t): float((dmin > t).mean()) for t in range(0, int(dmin.max()) + 1)
            },
        },
    }
    print(f"  trust region, mutational: distances to the scan reach {dmin.max()}; "
          f"the optimum sits at {dmin[opt_row]}")

    # thresholds calibrated on the TRAINING points, as the step registers
    for comp, score, keep_high in (
        ("posterior_sd", sd_post, False),   # admit LOW uncertainty
        ("f0_plausibility", f0_reg, True),  # admit HIGH prior plausibility
    ):
        rows_out = {}
        for q in (50, 75, 90, 100):
            thr = float(np.percentile(score[tr], q))
            adm = score >= thr if keep_high else score <= thr
            rows_out[q] = {
                "threshold": thr,
                "reject_fraction": float((~adm).mean()),
                "optimum_admissible": bool(adm[opt_row]),
            }
        tre[comp] = rows_out
        at100 = rows_out[100]
        print(f"  trust region, {comp:16s} at the training extreme: rejects "
              f"{at100['reject_fraction']:.1%}, optimum admissible "
              f"{at100['optimum_admissible']}")

    # ---- the ablation: what the trust region costs and what it prevents ----
    # At budget B the campaign has already spent 1 + len(tr) reads, so it verifies
    # B - 1 - len(tr) candidates. "on" admits only candidates inside every component
    # at its training extreme; "off" takes the surrogate's top-k outright.
    adm_all = (
        (dmin <= int(dmin[opt_row]))
        & (sd_post <= float(sd_post[tr].max()))
        & (f0_reg >= float(np.percentile(f0_reg[tr], 0)))
    )
    order_all = np.argsort(pred)[::-1]
    order_adm = order_all[adm_all[order_all]]
    abl = {}
    for B in BUDGETS:
        k = B - 1 - len(tr)
        if k <= 0:
            continue
        row = {}
        for tag, order_x in (("off", order_all), ("on", order_adm)):
            top = order_x[:k]
            best = float(y[top].max())
            row[tag] = {
                "k_verified": int(len(top)),
                "best_true_fitness": best,
                "gain_fraction": (best - wt_fit) / span,
                "hit_optimum": bool(abs(best - opt_fit) < 1e-9),
                "mean_predicted": float(pred[top].mean()),
                "mean_true": float(y[top].mean()),
                "inflation": float(pred[top].mean() - y[top].mean()),
            }
        abl[B] = row
        print(f"  ablation B={B:>4d} (k={row['off']['k_verified']}): "
              f"gain off {row['off']['gain_fraction']:+.3f} / on "
              f"{row['on']['gain_fraction']:+.3f}; inflation off "
              f"{row['off']['inflation']:+.3f} / on {row['on']['inflation']:+.3f}")
    tre["ablation"] = abl
    tre["admissible_fraction"] = float(adm_all.mean())
    out["trust_region"] = tre
    return out


def _write(results: list[dict]) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "config": {
            "surrogate": "gp_structure_kernel (Kermut eq.4 + the registered prior mean)",
            "source": "scripts/gp_reward.py, imported not reimplemented",
            "n_train_sweep": N_TRAIN_SWEEP,
            "label_curve": LABEL_CURVE,
            "registered_allocation": "the complete single-mutant scan",
            "budgets": BUDGETS,
            "steps": STEPS, "lr": LR, "seed": SEED,
        },
        "phase5_requirement_spearman": 0.690,
        "landscapes": results,
    }, indent=2))


def main() -> int:
    results: list[dict] = []
    for n in LANDSCAPES:
        try:
            results.append(measure(n))
        except (FileNotFoundError, KeyError, ValueError, IndexError) as e:
            # A landscape whose features are not built is reported as such rather than
            # silently absent, so a missing row cannot be mistaken for a measured one.
            print(f"\n=== {n} === SKIPPED: {type(e).__name__}: {e}")
            results.append({"landscape": n, "skipped": f"{type(e).__name__}: {e}"})
        # Written after EVERY landscape. The first full run measured GB1 for 22 minutes
        # and then died on ParD3 before writing anything, so all of it was lost. A long
        # run that only persists at the end persists nothing.
        _write(results)
    _write(results)
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
