"""Does EPISTASIS transfer across proteins, where absolute fitness does not?

`results/proteingym_transfer.md` found cross-assay fitness transfer failing at mean
precision@100 = 0.002, with NEGATIVE Spearman on three of seven assays. The suggested
reason is not only the representation: different DMS assays score different physical
quantities, so a single fitness head across them may be ill-posed.

If that is the reason, there is a quantity that should survive it. The pairwise
interaction term

    eps_ij = F(ij) - F(i) - F(j) + F(WT)

is a difference of differences, so it is invariant under any affine rescaling
F -> aF + b. Whatever assay-level scale and offset make fitness incomparable CANCELS in
eps. The prediction is therefore specific and falsifiable: **eps should transfer where F
does not.** If it does not transfer either, the problem is the representation after all,
and that is worth knowing before building anything on top of it.

Features for an unordered pair of mutations, built only from things that exist for a
protein the model has never seen -- the wild-type per-residue encoder states at the two
mutated positions and the identities of the residues involved. Nothing is indexed by
absolute position or by assay, so the model can be applied to a held-out protein:

    sym  = [ u_i + u_j , u_i * u_j , |u_i - u_j| ]   with u = [wt_latent[p], onehot(wt), onehot(mut)]

Arms, scored on the held-out protein's own doubles:

  zero         predict eps = 0, i.e. assume additivity. The null, and the thing to beat.
  eps-local    ridge trained on the held-out protein's OWN doubles (a ceiling).
  eps-transfer ridge trained on the other proteins' doubles. The question.

Writes `results/epistasis_transfer.json` and `.md`.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from biodreamer.protein_dreamer.cache import sequence_hash
from biodreamer.reward.data import assays_for, detection_limits, load_assay

ROOT = Path(__file__).resolve().parents[1]
POS = ROOT / "data" / "processed" / "positional_cache"
BACKBONE = "westlake-repl_SaProt_650M_AF2"
OUT_JSON = ROOT / "results" / "epistasis_transfer.json"
OUT_MD = ROOT / "results" / "epistasis_transfer.md"

AA = "ACDEFGHIKLMNPQRSTVWY"
AAI = {a: i for i, a in enumerate(AA)}
MUT = re.compile(r"^([A-Z])(\d+)([A-Z])$")
SEEDS = range(3)
MIN_DOUBLES = 60          # below this a fold's Spearman is not worth reporting
LATENT_DIMS = 64          # PCA of wt_latent; 1280 raw would dominate the 40 one-hot dims


def parse(mstr: str) -> list[tuple[int, str, str]] | None:
    out = []
    for tok in str(mstr).split(":"):
        m = MUT.match(tok.strip())
        if not m:
            return None
        out.append((int(m.group(2)), m.group(1), m.group(3)))
    return sorted(out)


def dataset(name: str, limits) -> dict | None:
    """Singles, doubles and wild-type per-residue states for one assay."""
    f = POS / f"{BACKBONE}__{name}.npz"
    if not f.exists():
        return None
    wt_latent = np.load(f, allow_pickle=True)["wt_latent"].astype(np.float32)
    a = load_assay(name, limits)
    singles, doubles, wt_score = {}, [], 0.0
    for mstr, sc in zip(a.mutant, a.score):
        muts = parse(mstr)
        if muts is None:
            continue
        if len(muts) == 1:
            singles[muts[0]] = float(sc)
        elif len(muts) == 2:
            doubles.append((muts[0], muts[1], float(sc)))
    rows = []
    for mi, mj, sc in doubles:
        if mi in singles and mj in singles:
            p_i, p_j = mi[0] - 1, mj[0] - 1
            if 0 <= p_i < len(wt_latent) and 0 <= p_j < len(wt_latent):
                rows.append((mi, mj, sc - singles[mi] - singles[mj] + wt_score))
    if len(rows) < MIN_DOUBLES:
        return None
    return {"name": name, "wt_latent": wt_latent, "rows": rows}


def unit(m: tuple[int, str, str], wt_latent: np.ndarray, proj: np.ndarray) -> np.ndarray:
    p, w, x = m
    z = wt_latent[p - 1] @ proj
    o = np.zeros(40, dtype=np.float32)
    if w in AAI:
        o[AAI[w]] = 1.0
    if x in AAI:
        o[20 + AAI[x]] = 1.0
    return np.concatenate([z, o])


def pair_features(d: dict, proj: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    X, y = [], []
    for mi, mj, eps in d["rows"]:
        ui = unit(mi, d["wt_latent"], proj)
        uj = unit(mj, d["wt_latent"], proj)
        X.append(np.concatenate([ui + uj, ui * uj, np.abs(ui - uj)]))
        y.append(eps)
    return np.asarray(X, dtype=np.float32), np.asarray(y, dtype=np.float64)


def ridge(X: np.ndarray, y: np.ndarray, lam: float = 10.0) -> np.ndarray:
    A = np.c_[X, np.ones(len(X), dtype=np.float32)].astype(np.float64)
    reg = lam * np.eye(A.shape[1])
    reg[-1, -1] = 0.0
    return np.linalg.solve(A.T @ A + reg, A.T @ y)


def main() -> None:
    limits = detection_limits()
    names = assays_for("planning") + ["SPG1_STRSG_Wu_2016", "F7YBW8_MESOW_Aakre_2015",
                                      "F7YBW8_MESOW_Ding_2023"]
    data = {}
    for n in names:
        try:
            d = dataset(n, limits)
        except Exception as e:  # noqa: BLE001
            print(f"  SKIP {n}: {e}")
            continue
        if d is None:
            print(f"  SKIP {n}: no positional cache or < {MIN_DOUBLES} usable doubles")
            continue
        data[n] = d
        print(f"  {n}: {len(d['rows'])} doubles with computable eps")
    if len(data) < 3:
        raise SystemExit("need at least three proteins for leave-one-out")

    # one shared random projection of the 1280-d latent, fixed across proteins
    rng0 = np.random.default_rng(0)
    proj = rng0.standard_normal((1280, LATENT_DIMS)).astype(np.float32) / np.sqrt(1280)
    feats = {n: pair_features(d, proj) for n, d in data.items()}

    rows = []
    for held in data:
        Xh, yh = feats[held]
        Xs = np.concatenate([feats[n][0] for n in data if n != held])
        ys = np.concatenate([(feats[n][1] - feats[n][1].mean()) / (feats[n][1].std() or 1.0)
                             for n in data if n != held])
        tr_pred = np.c_[Xh, np.ones(len(Xh), dtype=np.float32)].astype(np.float64) @ ridge(Xs, ys)
        rec = {"held_out": held, "n_doubles": len(yh),
               "transfer_rho": float(spearmanr(tr_pred, yh).statistic),
               "eps_sd": float(np.std(yh))}
        locs = []
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            idx = rng.permutation(len(yh))
            cut = len(yh) // 2
            a, b = idx[:cut], idx[cut:]
            beta = ridge(Xh[a], yh[a])
            p = np.c_[Xh[b], np.ones(len(b), dtype=np.float32)].astype(np.float64) @ beta
            locs.append(float(spearmanr(p, yh[b]).statistic))
        rec["local_rho"] = float(np.mean(locs))
        rows.append(rec)
        print(f"  {held:32} n={len(yh):6d} transfer_rho={rec['transfer_rho']:+.3f} "
              f"local_rho={rec['local_rho']:+.3f}")

    OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")
    tm = float(np.mean([r["transfer_rho"] for r in rows]))
    lm = float(np.mean([r["local_rho"] for r in rows]))
    L = ["# Does epistasis transfer across proteins, where fitness does not?", "",
         "`eps_ij = F(ij) - F(i) - F(j) + F(WT)` is invariant under any affine rescaling "
         "of F, so the assay-to-assay scale and offset differences that make absolute "
         "fitness incomparable should cancel. Features are built only from the wild-type "
         "per-residue encoder states at the two mutated positions and the residue "
         "identities, so nothing is indexed by position or assay and the model applies to "
         "a protein it has never seen.", "",
         "Compare against `results/proteingym_transfer.md`, where cross-assay FITNESS "
         "transfer scored mean precision@100 = 0.002 with negative Spearman on three of "
         "seven assays.", "",
         "| held-out protein | doubles | ρ(eps) transferred | ρ(eps) within-protein |",
         "|---|---:|---:|---:|"]
    for r in sorted(rows, key=lambda x: -x["transfer_rho"]):
        L.append(f"| {r['held_out']} | {r['n_doubles']} | {r['transfer_rho']:+.3f} "
                 f"| {r['local_rho']:+.3f} |")
    L += [f"| **mean** | | **{tm:+.3f}** | **{lm:+.3f}** |", "",
          f"Transferred mean ρ(eps) = **{tm:+.3f}**; within-protein **{lm:+.3f}**. "
          + ("**Epistasis transfers**, which absolute fitness did not."
             if tm > 0.05 else
             "**Epistasis does not transfer either**, so the affine-invariance argument "
             "is not sufficient and the limit is the representation rather than the "
             "assay-comparability problem."), ""]
    OUT_MD.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT_MD.relative_to(ROOT)}  transfer={tm:+.3f} local={lm:+.3f}")


if __name__ == "__main__":
    main()
