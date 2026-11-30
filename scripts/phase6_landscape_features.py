"""Everything a Phase 6 surrogate needs for a landscape that is not in ProteinGym.

GB1 came free: it IS a ProteinGym assay, so its construct was already encoded, its
ProteinMPNN site matrix already computed and its prior already published. TEV, TrpB4
and ParD3's three-site library are not in ProteinGym in any usable form, so all three
inputs have to be produced. This script produces them, in three resumable steps:

    priors      masked-marginal (L, 20) log-probability matrices for the parent, one
                per backbone. These stand in for the registered MSA Transformer prior,
                which cannot be computed for a protein ProteinGym does not cover --
                the substitution and its cost are registered in PREREGISTRATION.md.
    structure   ESMFold the parent, then ProteinMPNN `--unconditional_probs_only`, so
                the Kermut structure kernel has the site distributions it needs. The
                SSMuLA-shipped PDBs cannot be used: TEV's has 242 CA atoms for a
                233-residue parent and TrpB's has 766 for 390, because it is a dimer.
    embed       pooled embeddings of every variant, spliced into the whole parent.

Each step writes into the same per-key files the rest of the project reads, and each
skips keys it already has, so an interrupted run resumes and a rented box can be
destroyed the moment the step it was paying for finishes.

The parent and its variable positions are verified against the registered wild type
before anything is computed. A wrong site list produces a dense, healthy-looking set
of embeddings of the wrong proteins, and that is the one failure mode here that no
later step would catch.

    python -I scripts/phase6_landscape_features.py --dry-run
    python -I scripts/phase6_landscape_features.py --landscapes TEV,TrpB4 --step priors
    python -I scripts/phase6_landscape_features.py --landscapes TEV,TrpB4 --step structure
    python -I scripts/phase6_landscape_features.py --landscapes TEV,TrpB4 --step embed
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zeroshot_baseline import (  # noqa: E402
    AA,
    BACKBONES,
    load_backbone,
    logprobs,
    matrix_path,
)

from biodreamer.eval.landscape import (  # noqa: E402
    KNOWN_WILD_TYPES,
    PARENT_FASTA,
    VARIABLE_POSITIONS,
    Landscape,
    read_fasta,
)
from biodreamer.protein_dreamer.cache import sequence_hash  # noqa: E402

SSMULA = Path("data/raw/ssmula/extracted/data")
POOLED = Path("data/processed/pooled_cache")
PDB_DIR = Path("data/processed/wt_structures")
MPNN_OUT = Path("data/processed/mpnn_matrix.npz")

# TEV is the odd one out and has to be, for a reason worth recording. It ships a
# `Complete Sequence` column and no usable parent: its FASTA is 236 residues while
# the column's sequences are 233, so splicing into the FASTA would be wrong. The
# positions below were derived from the column itself -- the rows where
# `Mutation Distance == 0` give the wild type, and the positions that ever differ
# from it are exactly four. Verified two ways: the parent spells TDHS there, which is
# the registered wild type, and reading those four positions out of every row's
# complete sequence reproduces the `Sequences` genotype column for all 159,132 rows.
TEV_POSITIONS = (143, 145, 164, 167)

LANDSCAPES = {
    "TEV": {"csv": "TEV/fitness_landscape/TEV.csv", "from_column": True,
            "positions": TEV_POSITIONS},
    "TrpB4": {"csv": "TrpB/fitness_landscape/TrpB4.csv", "from_column": False},
    "ParD3": {"csv": "ParD3/fitness_landscape/ParD3.csv", "from_column": False},
}


def resolve(name: str) -> tuple[str, tuple[int, ...], list[str], Landscape]:
    """(parent, 1-based positions, one full sequence per variant, landscape)."""
    spec = LANDSCAPES[name]
    path = SSMULA / spec["csv"]
    wt_expected = KNOWN_WILD_TYPES[name][0]

    if spec["from_column"]:
        df = pd.read_csv(path)
        df.columns = [str(c).replace("﻿", "").strip() for c in df.columns]
        seqs = df["Complete Sequence"].astype(str).str.strip().str.upper()
        wt_rows = df.index[df["Mutation Distance"] == 0]
        if len(wt_rows) != 1:
            raise ValueError(f"{name}: {len(wt_rows)} rows at mutation distance 0")
        parent = seqs.loc[wt_rows[0]]
        positions = tuple(spec["positions"])
        geno = df["Sequences"].astype(str).to_numpy()
        read = np.array(["".join(s[p - 1] for p in positions) for s in seqs])
        bad = int((read != geno).sum())
        if bad:
            raise ValueError(
                f"{name}: positions {positions} disagree with the genotype column on "
                f"{bad} of {len(geno)} rows"
            )
        ls = Landscape(
            name,
            np.array([list(g) for g in geno]),
            df["Fitness Mean"].to_numpy(float),
            wt_expected,
        )
        full = seqs.tolist()
    else:
        positions = VARIABLE_POSITIONS[name]
        parent = read_fasta(PARENT_FASTA[name])
        ls = Landscape.from_csv(path, name)
        full = ls.full_sequences(parent)

    spelled = "".join(parent[p - 1] for p in positions)
    if spelled != wt_expected:
        raise ValueError(
            f"{name}: parent spells {spelled!r} at {positions} but the registered "
            f"wild type is {wt_expected!r}"
        )
    if len(full) != ls.n:
        raise ValueError(f"{name}: {len(full)} sequences for {ls.n} variants")
    return parent, positions, full, ls


def do_priors(name: str, parent: str, backbones: list[str], device: str,
              dtype: str, batch: int) -> None:
    """Masked-marginal (L, 20) matrices for the parent, one file per backbone."""
    for bk in backbones:
        dest = matrix_path(bk)
        have = dict(np.load(dest)) if dest.exists() else {}
        if name in have:
            print(f"  {bk:7s} {name}: cached {have[name].shape}")
            continue
        tok, model, dev = load_backbone(bk, device, dtype)
        t0 = time.time()
        lp = logprobs(tok, model, parent, list(range(1, len(parent) + 1)),
                      structure_aware=(bk == "saprot"), device=dev,
                      rule="masked-marginals", batch=batch)
        mat = np.stack([lp[p] for p in range(1, len(parent) + 1)]).astype(np.float32)
        native = float(np.mean([
            mat[i].argmax() == AA.index(parent[i])
            for i in range(len(parent)) if parent[i] in AA
        ]))
        have[name] = mat
        dest.parent.mkdir(parents=True, exist_ok=True)
        np.savez(dest, **have)
        print(f"  {bk:7s} {name}: L={mat.shape[0]} in {time.time() - t0:.0f}s, "
              f"native-argmax recovery {native:.1%} -> {dest}")
        del model


def do_structure(name: str, parent: str) -> None:
    """ESMFold the parent, then ProteinMPNN's unconditional site distributions."""
    from d1_fold import Folder  # noqa: PLC0415
    from structure_score import ensure_mpnn, run_mpnn  # noqa: PLC0415

    PDB_DIR.mkdir(parents=True, exist_ok=True)
    pdb = PDB_DIR / f"{name}.pdb"
    if not pdb.exists():
        print(f"  folding {name} ({len(parent)} residues)...", flush=True)
        pdb.write_text(Folder().fold(parent))
    have = dict(np.load(MPNN_OUT)) if MPNN_OUT.exists() else {}
    if name in have:
        print(f"  {name}: MPNN cached {have[name].shape}")
        return
    ensure_mpnn()
    mat = run_mpnn(pdb, PDB_DIR / "mpnn_out" / name)
    if mat.shape[0] != len(parent):
        raise ValueError(
            f"{name}: ProteinMPNN returned {mat.shape[0]} positions for a "
            f"{len(parent)}-residue parent"
        )
    have[name] = mat.astype(np.float32)
    np.savez(MPNN_OUT, **have)
    native = float(np.mean([mat[i].argmax() == AA.index(parent[i])
                            for i in range(len(parent)) if parent[i] in AA]))
    meta = Path("data/processed/mpnn_meta.json")
    old = json.loads(meta.read_text()) if meta.exists() else {"assays": []}
    old["assays"] = sorted(set(old.get("assays", [])) | {name})
    meta.write_text(json.dumps(old, indent=2))
    print(f"  {name}: MPNN L={mat.shape[0]}, native-argmax recovery {native:.1%}")


def do_embed(name: str, full: list[str], backbones: list[str], batch: int) -> None:
    """Pooled embeddings of every variant, merged by hash into the per-landscape file."""
    from encode_corpus import pool_group  # noqa: PLC0415

    from biodreamer.protein_dreamer.encoder import ProteinEncoder  # noqa: PLC0415

    for bk in backbones:
        enc = ProteinEncoder(bk)
        t0 = time.time()
        dest = pool_group(enc, name, full, batch)
        print(f"  {bk:7s} {name}: {len(full):,} variants in "
              f"{time.time() - t0:.0f}s -> {dest}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--landscapes", default="TEV,TrpB4,ParD3")
    ap.add_argument("--step", default="all",
                    choices=["all", "priors", "structure", "embed"])
    ap.add_argument("--backbones", default="saprot",
                    help="comma-separated; saprot is the registered default and the "
                         "backbone H1's passing configuration was read on")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--dtype", default="float16")
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    names = [n.strip() for n in args.landscapes.split(",") if n.strip()]
    bad = [n for n in names if n not in LANDSCAPES]
    if bad:
        raise SystemExit(f"unknown landscape(s) {bad}; known: {sorted(LANDSCAPES)}")
    backbones = [b.strip() for b in args.backbones.split(",") if b.strip()]
    bad = [b for b in backbones if b not in BACKBONES]
    if bad:
        raise SystemExit(f"unknown backbone(s) {bad}; known: {sorted(BACKBONES)}")

    resolved = {}
    for n in names:
        parent, positions, full, ls = resolve(n)
        resolved[n] = (parent, positions, full, ls)
        print(f"  {n:6s} parent L={len(parent):4d} at {positions}, spells "
              f"{KNOWN_WILD_TYPES[n][0]}; {ls.n:,} variants, "
              f"{sum(len(s) for s in full) / 1e6:.1f}M residues")
    if args.dry_run:
        total = sum(sum(len(s) for s in r[2]) for r in resolved.values())
        print(f"\ndry run: {total / 1e6:.1f}M residues to embed per backbone, "
              f"{len(backbones)} backbone(s)")
        return 0

    for n, (parent, _, full, _) in resolved.items():
        print(f"\n=== {n} ===", flush=True)
        if args.step in ("all", "priors"):
            do_priors(n, parent, backbones, args.device, args.dtype, args.batch)
        if args.step in ("all", "structure"):
            do_structure(n, parent)
        if args.step in ("all", "embed"):
            do_embed(n, full, backbones, args.batch)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
