"""Generate the per-assay appendix of paper/mlbio2027 from the committed result markdown.

The tables in Appendix C are NOT transcribed. Every row here is read out of a committed
`results/*.md` file, which is itself regenerable from the backing JSON with BD_REPORT_ONLY=1.
Regenerate this file rather than correcting it in place.

Run:  .venv/bin/python scripts/paper_appendix_tables.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from paper_pred_table import md_to_tex  # noqa: E402  (the one escaping routine, shared)

OUT = ROOT / "paper" / "mlbio2027" / "appendix_tables.tex"

# (results file, heading filter, caption prefix). A heading filter of None takes every table.
SOURCES = [
    ("crossover_real.md",
     lambda h: h.startswith("Pool 5,000") or h.startswith("Pool 20,000"),
     "Per-assay results at a fixed pool"),
    ("crossover_real.md",
     lambda h: h.startswith("Pool swept"),
     "Per-assay results with the pool swept"),
    ("metric_inversion.md", lambda h: h.startswith("Every assay"),
     "Metric inversion, every assay"),
    ("tail_separation.md", lambda h: h.startswith("Every assay"),
     "Tail separation, every assay"),
]


def split_cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_tables(text: str) -> list[tuple[str, list[str], list[list[str]], list[str]]]:
    """-> [(heading, header cells, body rows, column alignments)]"""
    out = []
    blocks = re.split(r"^## ", text, flags=re.M)[1:]
    for b in blocks:
        heading = b.splitlines()[0].strip()
        lines = b.splitlines()[1:]
        hdr = sep = None
        rows: list[list[str]] = []
        for i, ln in enumerate(lines):
            if re.match(r"^\|[-: |]+\|$", ln.strip()) and i > 0 and lines[i - 1].startswith("|"):
                hdr = split_cells(lines[i - 1])
                sep = split_cells(ln)
                for ln2 in lines[i + 1:]:
                    if not ln2.startswith("|"):
                        break
                    rows.append(split_cells(ln2))
                break
        if hdr and rows:
            align = ["r" if s.endswith(":") else "l" for s in sep]
            out.append((heading, hdr, rows, align))
    return out


BUDGET_COL = re.compile(r"^B=([\d,]+)\s*(.*)$")


def melt_budgets(hdr: list[str], rows: list[list[str]], align: list[str]):
    """Reshape `B=96 ratio | B=384 ratio | ... | B=96 rho | ...` into one row per budget.

    A 14-column table does not fit a TMLR page; the same data in long form fits in six or
    seven. Rows in which every measured column is an em-dash carry no measurement -- that
    budget was not run for that assay -- and are dropped. The count of dropped rows is
    reported so the reduction is visible rather than silent.
    """
    ids = [k for k, h in enumerate(hdr) if not BUDGET_COL.match(h)]
    vals = [k for k, h in enumerate(hdr) if BUDGET_COL.match(h)]
    if not vals:
        return hdr, rows, align, 0
    budgets, measures = [], []
    for k in vals:
        b, m = BUDGET_COL.match(hdr[k]).groups()
        if b not in budgets:
            budgets.append(b)
        if m not in measures:
            measures.append(m)
    new_hdr = [hdr[k] for k in ids] + ["budget"] + measures
    new_align = [align[k] for k in ids] + ["r"] + ["r"] * len(measures)
    out, dropped = [], 0
    for r in rows:
        for b in budgets:
            cells = []
            for m in measures:
                want = f"B={b} {m}".strip()
                k = next((k for k in vals if hdr[k] == want), None)
                cells.append(r[k] if k is not None else "---")
            if all(c.strip() in {"\u2014", "---", "-", ""} for c in cells):
                dropped += 1
                continue
            out.append([r[k] for k in ids] + [b] + cells)
    return new_hdr, out, new_align, dropped


def emit(heading: str, hdr: list[str], rows: list[list[str]], align: list[str],
         caption_prefix: str, src: str) -> str:
    ncol = len(hdr)
    rows = [r for r in rows if len(r) == ncol]
    hdr, rows, align, dropped = melt_budgets(hdr, rows, align)
    spec = "".join(align)
    head_tex = " & ".join(md_to_tex(h) for h in hdr) + r" \\"
    body = "\n".join(" & ".join(md_to_tex(c) for c in r) + r" \\" for r in rows)
    src_tex = src.replace("_", r"\_")
    cap = (f"{caption_prefix}: {md_to_tex(heading)}. "
           f"Generated from \\texttt{{results/{src_tex}}}.")
    if dropped:
        cap += (f" One row per budget; {dropped} (assay, budget) combinations that were not "
                "run are omitted.")
    return (
        "{\\footnotesize\n"
        f"\\begin{{longtable}}{{{spec}}}\n"
        f"\\caption{{{cap}}}\\\\\n"
        "\\toprule\n" + head_tex + "\n\\midrule\n\\endfirsthead\n"
        "\\toprule\n" + head_tex + "\n\\midrule\n\\endhead\n"
        "\\bottomrule\n\\endfoot\n"
        + body + "\n"
        "\\end{longtable}\n}\n"
    )


def main() -> None:
    parts: list[str] = [
        "% GENERATED by scripts/paper_appendix_tables.py -- do not edit by hand.",
        "% Every row is read from a committed results/*.md file. Regenerate, do not patch.",
        "",
    ]
    total_rows = 0
    total_dropped = 0
    seen: set[tuple[str, str]] = set()
    for src, keep, prefix in SOURCES:
        text = (ROOT / "results" / src).read_text()
        hit = 0
        for heading, hdr, rows, align in parse_tables(text):
            if not keep(heading):
                continue
            if (src, heading) in seen:
                continue
            seen.add((src, heading))
            parts.append(emit(heading, hdr, rows, align, prefix, src))
            _, melted, _, dropped = melt_budgets(hdr, rows, align)
            total_rows += len(melted)
            total_dropped += dropped
            hit += 1
        if hit == 0:
            raise SystemExit(f"no table matched the filter in {src}")
    OUT.write_text("\n".join(parts))
    print(f"wrote {OUT.relative_to(ROOT)}: {len(seen)} tables, {total_rows} data rows "
          f"({total_dropped} unrun (assay, budget) combinations omitted)")


if __name__ == "__main__":
    main()
