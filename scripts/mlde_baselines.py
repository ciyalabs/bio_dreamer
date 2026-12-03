"""Published MLDE methods, re-priced so every method pays for the reads it actually uses.

MLDE papers and directed-evolution baselines are not usually compared in the same
currency. MLDE (Wittmann 2021) spends its whole budget on one training set, fits a
regressor, then ranks the full combinatorial library for free. Directed evolution spends
its budget walking, and one greedy step on a four-site library over 20 residues measures
76 neighbours -- so a DE baseline "given 100 evaluations" has in fact taken one and a bit
steps, while MLDE given 100 evaluations has seen 100 variants and nominated from 149,361.
`biodreamer/eval/baselines.py::CountingOracle` was written for exactly this discrepancy.

Here every method is handed the same CountingOracle with the same hard budget B of
distinct reads, nominates 100 variants at the end, and is scored on what those 100 are
actually worth on the true landscape. Nominating is not free either: confirming 100
nominations costs 100 more reads, and that is reported, because a method that returns
unmeasured candidates has not yet delivered a protein.

The second axis is library size, because this project's own finding is that the advantage
of modelling over screening depends on the size of the variable region. GB1 and TrpB4 vary
four positions; HIS3 varies 171. If MLDE's margin over random screening is large at four
sites and gone at 171, the published numbers are a statement about library size rather
than about the method.

`ftmlde` uses the registered zero-shot priors that come with each campaign. HIS3 has no
cached embedding or prior, so its rows are one-hot only and the prior-guided arms are
absent -- marked as such rather than silently given random features.

    BD_LANDSCAPES=GB1,TrpB4,HIS3 BD_BUDGETS=96,384,1536 python -I scripts/mlde_baselines.py
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]
TAG = os.environ.get("BD_TAG", "")
OUT_JSON = ROOT / "results" / f"mlde_baselines{TAG}.json"
OUT_MD = ROOT / "results" / f"mlde_baselines{TAG}.md"

LANDS = os.environ.get("BD_LANDSCAPES", "GB1,TrpB4,HIS3").split(",")
BUDGETS = tuple(int(x) for x in os.environ.get("BD_BUDGETS", "96,384,1536").split(","))
_sl = os.environ.get("BD_SEED_LIST")
SEEDS = [int(x) for x in _sl.split(",")] if _sl else list(range(5))
TOPN = 100          # how many variants a method nominates
LAM = 1.0


# ---------------------------------------------------------------- landscapes
def one_hot(S: np.ndarray, R: int) -> np.ndarray:
    n, L = S.shape
    oh = np.zeros((n, L * R), dtype=np.float32)
    rows = np.arange(n)
    for s in range(L):
        oh[rows, s * R + S[:, s]] = 1.0
    return oh


def get_landscape(name: str) -> dict:
    """Returns index-aligned arrays: residue codes, fitness, one-hot, PLM emb, prior."""
    if name == "HIS3":
        import his3_scale_test as H
        S, y, L, R = H.load()
        X = {"onehot": one_hot(S, R)} if os.environ.get("BD_ONEHOT", "1") == "1" else {}
        if os.environ.get("BD_FACT", "1") == "1":
            X["fact32"] = None      # fitted, not precomputed; see `predict`
        for k in ("kernel1", "kernel2"):
            if os.environ.get("BD_KERNEL", "0") == "1":
                X[k] = None         # kernel ridge; see `predict`
        return {"name": name, "S": S, "y": y, "L": L, "R": R, "X": X, "prior": None}

    from biodreamer.eval.campaign import load_campaign
    c = load_campaign(name)
    rows = c.feat_rows
    geno = np.array(c.landscape.sequences())[rows]
    alpha = sorted({ch for g in geno for ch in g})
    aai = {a: i for i, a in enumerate(alpha)}
    S = np.array([[aai[ch] for ch in g] for g in geno], dtype=np.int64)
    y = np.asarray(c.landscape.fitness)[rows].astype(np.float64)
    prior = None
    if c.priors:
        # the registered zero-shot score with the widest spread, named in the output
        k = max(c.priors, key=lambda k: float(np.std(c.priors[k])))
        prior = (k, np.asarray(c.priors[k], dtype=np.float64))
    X = {}
    if os.environ.get("BD_ONEHOT", "1") == "1":
        X["onehot"] = one_hot(S, len(alpha))
        X["emb"] = c.emb.astype(np.float32)
    for k in ("kernel1", "kernel2"):
        if os.environ.get("BD_KERNEL", "0") == "1":
            X[k] = None             # kernel ridge; see `predict`
    return {"name": name, "S": S, "y": y, "L": S.shape[1], "R": len(alpha),
            "X": X, "prior": prior}


# ---------------------------------------------------------------- regressor
def ridge_fit_predict(Xtr, ytr, Xall, lam=LAM) -> np.ndarray:
    """Ridge in whichever space is smaller; the dual form is required on embeddings."""
    ym = float(ytr.mean())
    yc = ytr - ym
    A = Xtr.astype(np.float64)
    n, d = A.shape
    if d <= n:
        w = np.linalg.solve(A.T @ A + lam * np.eye(d), A.T @ yc)
    else:
        w = A.T @ np.linalg.solve(A @ A.T + lam * np.eye(n), yc)
    # cast the WEIGHTS, not the library: HIS3 one-hot in float64 is 13.6 GB
    return Xall @ w.astype(Xall.dtype, copy=False) + ym


def predict(land, feat, tr, rng) -> np.ndarray:
    """Model-class dispatcher.

    `fact32` is the rank-32 factorised interaction model from `his3_scale_test.py`, which
    `results/real_landscape_factorisation.md` found loses nothing to one-hot pairwise on a
    real protein and is this project's best model class at HIS3 scale. It is here so the
    HIS3 comparison is against the strongest model available rather than against additive
    one-hot: one-hot PAIRWISE is not an option at 171 positions (5,817,420 parameters
    against at most a few thousand measurements), so without this arm a reader could
    reasonably object that MLDE was handed a deliberately weak regressor.
    """
    if feat in ("kernel1", "kernel2"):
        # One-hot polynomial kernel ridge in closed form. This is the strongest model
        # class available at HIS3 scale and the reason it is affordable at all: the Gram
        # entries are m and m + m(m-1)/2 in the number of matching positions, so exact
        # PAIRWISE ridge needs no design matrix. Building one would take 5,817,420 columns.
        import crossover as C
        M = C.matches(land["S"], land["S"][tr])
        return C.krr_from(M[tr], M, land["y"][tr], 1 if feat == "kernel1" else 2)
    if feat == "fact32":
        import torch

        import his3_scale_test as H
        H.DEV = os.environ.get("BD_DEVICE", "cpu")
        H.EPOCHS = int(os.environ.get("BD_FACT_EPOCHS", "1500"))
        m = H.fit_factorised(land["S"][tr], land["y"][tr], land["L"], land["R"], 32,
                             int(rng.integers(0, 2 ** 31)))
        out = []
        with torch.no_grad():
            for k in range(0, len(land["S"]), 65536):
                out.append(m(torch.tensor(land["S"][k:k + 65536],
                                          device=H.DEV)).cpu().numpy())
        return np.concatenate(out)
    X = land["X"][feat]
    return ensemble_predict(X[tr], land["y"][tr], X, rng)


def ensemble_predict(Xtr, ytr, Xall, rng, n_models=5) -> np.ndarray:
    """MLDE's ensemble, as bagged ridge: the paper's point is averaging, not the learner."""
    out = np.zeros(len(Xall))
    for _ in range(n_models):
        b = rng.integers(0, len(ytr), size=len(ytr))
        out += ridge_fit_predict(Xtr[b], ytr[b], Xall)
    return out / n_models


# ---------------------------------------------------------------- oracle
class Reads:
    """Distinct-read counter with a hard budget. A repeat read is free, as in a real lab."""

    def __init__(self, y: np.ndarray, budget: int) -> None:
        self.y, self.budget = y, budget
        self.seen: dict[int, float] = {}

    def __call__(self, idx) -> np.ndarray:
        idx = np.atleast_1d(np.asarray(idx, dtype=np.int64))
        for i in idx:
            i = int(i)
            if i not in self.seen:
                if len(self.seen) >= self.budget:
                    raise StopIteration
                self.seen[i] = float(self.y[i])
        return np.array([self.seen[int(i)] for i in idx])

    def take(self, idx) -> np.ndarray:
        """Read as many of `idx` as the budget allows, in order, and return those taken."""
        got = []
        for i in np.asarray(idx, dtype=np.int64):
            if len(self.seen) >= self.budget and int(i) not in self.seen:
                break
            self(i)
            got.append(int(i))
        return np.array(got, dtype=np.int64)

    @property
    def n(self) -> int:
        return len(self.seen)

    @property
    def measured(self) -> np.ndarray:
        return np.array(sorted(self.seen), dtype=np.int64)


# ---------------------------------------------------------------- neighbour table
def neighbour_fn(S: np.ndarray, R: int):
    """Library members one substitution from a given row. Directed evolution needs this,
    and it is the step that prices DE honestly: at four sites it is 76 reads a move."""
    S8 = np.ascontiguousarray(S.astype(np.int8))
    key = {S8[i].tobytes(): i for i in range(len(S8))}
    L = S8.shape[1]

    def nb(i: int) -> np.ndarray:
        row = S8[i].copy()
        out = []
        for p in range(L):
            orig = row[p]
            for r in range(R):
                if r == orig:
                    continue
                row[p] = r
                j = key.get(row.tobytes())
                if j is not None:
                    out.append(j)
            row[p] = orig
        return np.array(out, dtype=np.int64)
    return nb


# ---------------------------------------------------------------- methods
def m_random_screen(land, B, rng, feat):
    rd = Reads(land["y"], B)
    idx = rng.permutation(len(land["y"]))[:B]
    rd.take(idx)
    m = rd.measured
    nom = m[np.argsort(-land["y"][m])[:TOPN]]
    return nom, rd.n, True


def m_mlde(land, B, rng, feat):
    """Random training set, ensemble regressor, rank the whole library."""
    rd = Reads(land["y"], B)
    tr = rd.take(rng.permutation(len(land["y"]))[:B])
    p = predict(land, feat, tr, rng)
    return np.argsort(-p)[:TOPN], rd.n, False


def m_ftmlde(land, B, rng, feat):
    """Prior-focused training set: the top-2B by zero-shot score, subsampled to B."""
    if land["prior"] is None:
        return None
    _, pr = land["prior"]
    pool = np.argsort(-pr)[:max(2 * B, B + 1)]
    rd = Reads(land["y"], B)
    tr = rd.take(rng.permutation(pool)[:B])
    p = predict(land, feat, tr, rng)
    return np.argsort(-p)[:TOPN], rd.n, False


def m_prior_only(land, B, rng, feat):
    """The zero-shot prior with no measurements at all: 0 reads, 100 nominations."""
    if land["prior"] is None:
        return None
    _, pr = land["prior"]
    return np.argsort(-pr)[:TOPN], 0, False


def m_directed_evolution(land, B, rng, feat):
    """Single-mutation walk, charged for every neighbour it looks at."""
    rd = Reads(land["y"], B)
    nb = land["_nb"]
    cur = int(rng.integers(0, len(land["y"])))
    rd.take([cur])
    best, best_y = cur, float(land["y"][cur])
    while rd.n < B:
        cand = nb(cur)
        if len(cand) == 0:
            break
        got = rd.take(rng.permutation(cand))
        if len(got) == 0:
            break
        v = land["y"][got]
        j = int(got[int(np.argmax(v))])
        if float(land["y"][j]) <= best_y:
            # local optimum within what the budget let us see: restart elsewhere
            cur = int(rng.integers(0, len(land["y"])))
            if rd.n < B:
                rd.take([cur])
            continue
        best, best_y, cur = j, float(land["y"][j]), j
    m = rd.measured
    nom = m[np.argsort(-land["y"][m])[:TOPN]]
    return nom, rd.n, True


def _active(land, B, rng, feat, rounds):
    """Fit, measure the most promising unmeasured variants, repeat."""
    rd = Reads(land["y"], B)
    per = max(1, B // rounds)
    rd.take(rng.permutation(len(land["y"]))[:per])
    p = None
    while rd.n < B:
        m = rd.measured
        p = predict(land, feat, m, rng)
        p2 = p.copy()
        p2[m] = -np.inf
        rd.take(np.argsort(-p2)[:per])
    m = rd.measured
    if p is None:
        p = predict(land, feat, rd.measured, rng)
    return np.argsort(-p)[:TOPN], rd.n, False


def m_active4(land, B, rng, feat):
    return _active(land, B, rng, feat, 4)


def m_active16(land, B, rng, feat):
    return _active(land, B, rng, feat, 16)


MODEL_FREE = {"random-screen", "directed-evolution", "prior-only"}
WANT = set(x for x in os.environ.get("BD_METHODS", "").split(",") if x)
FEATS = set(x for x in os.environ.get("BD_FEATS", "").split(",") if x)
METHODS = [
    ("random-screen", m_random_screen),
    ("prior-only", m_prior_only),
    ("directed-evolution", m_directed_evolution),
    ("mlde", m_mlde),
    ("ftmlde", m_ftmlde),
    ("active-4r", m_active4),
    ("active-16r", m_active16),
]


# ---------------------------------------------------------------- scoring
def grade(land, nom, reads, verified) -> dict:
    y = land["y"]
    top = set(np.argsort(-y)[:TOPN].tolist())
    best = float(y[nom].max())
    return {"best_true": best,
            "pct_of_library": float((y < best).mean()),
            "precision_at_100": len([i for i in nom.tolist() if i in top]) / TOPN,
            "reads": int(reads),
            "reads_with_confirmation": int(reads if verified else reads + len(nom)),
            "already_verified": bool(verified)}


def main() -> None:
    rows = []
    # BD_REPORT_ONLY=1 rebuilds the markdown from the committed JSON without re-running a
    # single fit. Added 2026-12-03 so the reporting fix to the `reads` columns could be
    # applied to the committed documents without spending 80 fits to reproduce numbers that
    # are already on disk and already verified against them.
    if os.environ.get("BD_REPORT_ONLY") == "1":
        rows = json.loads(OUT_JSON.read_text())
        print(f"report-only: {len(rows)} rows from {OUT_JSON.relative_to(ROOT)}")
    for name in ([] if os.environ.get("BD_REPORT_ONLY") == "1" else LANDS):
        t0 = time.time()
        land = get_landscape(name)
        feats = [f for f in ("emb", "onehot", "fact32", "kernel1", "kernel2")
                 if f in land["X"] and (not FEATS or f in FEATS)]
        land["_nb"] = neighbour_fn(land["S"], land["R"])
        pn = land["prior"][0] if land["prior"] else "none"
        print(f"\n{name}: {len(land['y']):,} variants, L={land['L']}, R={land['R']}, "
              f"features={feats}, prior={pn} ({time.time() - t0:.0f}s to load)", flush=True)
        for B in BUDGETS:
            for feat in feats:
                for mname, fn in METHODS:
                    if WANT and mname not in WANT:
                        continue
                    if mname in MODEL_FREE and feat != feats[0]:
                        continue  # model-free: feature set is irrelevant, run once
                    vals = []
                    for seed in SEEDS:
                        out = fn(land, B, np.random.default_rng(1000 * seed + B), feat)
                        if out is None:
                            break
                        g = grade(land, *out)
                        rows.append({"landscape": name, "budget": B,
                                     "feature": "—" if mname in MODEL_FREE else feat,
                                     "method": mname, "seed": seed, **g})
                        vals.append(g)
                    if vals:
                        print(f"  B={B:5d} {feat:7s} {mname:19s} "
                              f"best={np.mean([v['best_true'] for v in vals]):+8.3f} "
                              f"pct={np.mean([v['pct_of_library'] for v in vals]):.4f} "
                              f"p@100={np.mean([v['precision_at_100'] for v in vals]):.3f} "
                              f"reads={np.mean([v['reads'] for v in vals]):.0f}"
                              f"(+{0 if vals[0]['already_verified'] else TOPN})", flush=True)
            OUT_JSON.write_text(json.dumps(rows, indent=2) + "\n")

    # ---------------- report
    Lx = ["# Published MLDE methods, re-priced at equal oracle reads", "",
          "Every method is handed the same hard budget of **distinct** oracle reads and "
          "nominates 100 variants. The `reads` columns give **total reads to deliver a "
          "protein at that budget**: the reads spent measuring, plus 100 for a method whose "
          "nominations are unmeasured and must still be confirmed. `random-screen` and "
          "`directed-evolution` nominate variants they have already measured, so they pay "
          "no confirmation cost and their reads equal their budget. "
          "`pct` is the fraction of the library its best nomination beats. "
          f"Mean of {len(SEEDS)} seeds.", "",
          "`directed-evolution` is charged for every neighbour it evaluates, which is the "
          "accounting the literature omits: one step on a four-site library over 20 "
          "residues is 76 reads.", ""]
    for name in LANDS:
        sub = [r for r in rows if r["landscape"] == name]
        if not sub:
            continue
        feats = sorted({r["feature"] for r in sub}, reverse=True)
        Lx += [f"## {name}", "",
               "| method | features | " + " | ".join(f"B={b} pct" for b in BUDGETS)
               + " | " + " | ".join(f"B={b} p@100" for b in BUDGETS)
               + " | " + " | ".join(f"B={b} reads" for b in BUDGETS) + " |",
               "|---|---|" + "---:|" * (3 * len(BUDGETS))]
        for mname, _ in METHODS:
            for feat in feats:
                if (mname in MODEL_FREE) != (feat == "—"):
                    continue
                cells, pcells, rd = [], [], []
                for b in BUDGETS:
                    v = [r for r in sub if r["method"] == mname
                         and r["budget"] == b and r["feature"] == feat]
                    cells.append(f"{np.mean([x['pct_of_library'] for x in v]):.4f}"
                                 if v else "—")
                    pcells.append(f"{np.mean([x['precision_at_100'] for x in v]):.3f}"
                                  if v else "—")
                    # Reads are reported PER BUDGET. Averaging them across budgets, as this
                    # printed until 2026-12-03, puts a meaningless number beside per-budget
                    # columns: (96+384+1536)/3 = 672, and 672+100 = 772 for a method charged
                    # the confirmation cost, where the true figure at B=1536 is 1,636. In a
                    # paper whose argument is honest read accounting that is the worst
                    # possible cell to get wrong.
                    rd.append(f"{np.mean([x['reads_with_confirmation'] for x in v]):,.0f}"
                              if v else "—")
                if all(c == "—" for c in cells):
                    continue
                Lx.append(f"| {mname} | {feat} | " + " | ".join(cells) + " | "
                          + " | ".join(pcells) + " | " + " | ".join(rd) + " |")
        Lx.append("")
    OUT_MD.write_text("\n".join(Lx) + "\n")
    print(f"\nwrote {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
