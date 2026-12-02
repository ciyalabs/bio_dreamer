"""Mutation-order composition of each ProteinGym assay, so "library composition" is a
measured column rather than a proxy.

`results/crossover_real.md` attributes the between-protein ceiling to how much of a
library's epistasis a pairwise model can reach, and uses the model's global Spearman as a
stand-in. The underlying quantity is simpler and directly countable: how many
substitutions each measured variant carries. GB1-Olson is singles and doubles over 55
positions; HIS3 spans orders 1 to 28. Counting it costs one pass over the mutant strings
and no model fitting, so there is no reason to keep proxying it.

    python -I scripts/assay_composition.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "data/raw/proteingym/extracted/DMS_ProteinGym_substitutions"
OUT = ROOT / "results" / "assay_composition.json"
MIN_N = 5000


def main() -> None:
    rows = {}
    for p in sorted(DIR.glob("*.csv")):
        try:
            df = pd.read_csv(p, usecols=["mutant"])
        except Exception:                                    # noqa: BLE001
            continue
        if len(df) < MIN_N:
            continue
        order = np.array([len(str(m).split(":")) for m in df["mutant"]])
        pos = set()
        for m in df["mutant"]:
            for tok in str(m).split(":"):
                tok = tok.strip()
                if len(tok) > 2 and tok[1:-1].isdigit():
                    pos.add(int(tok[1:-1]))
        rows[p.stem] = {
            "n": int(len(order)), "n_positions": len(pos),
            "order_mean": float(order.mean()), "order_median": float(np.median(order)),
            "order_max": int(order.max()),
            "frac_order_le2": float((order <= 2).mean()),
        }
        print(f"  {p.stem:42s} n={len(order):>7,} L={len(pos):>4} "
              f"order mean={order.mean():5.2f} max={order.max():>3} "
              f"<=2: {(order <= 2).mean():.3f}", flush=True)
    OUT.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(rows)} assays)")


if __name__ == "__main__":
    main()
