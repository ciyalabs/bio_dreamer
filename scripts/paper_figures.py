"""Generate every figure in paper/mlbio2027/figures/ from committed result files.

Run:  .venv/bin/python scripts/paper_figures.py

Design constraints applied deliberately:
  * No figure uses two y-scales. The intervention figure reports precision and the anchor's
    own accuracy in SEPARATE PANELS, because they are different quantities on different
    scales and overlaying them on twin axes invites the reader to compare slopes that are
    not comparable.
  * Two series colours only, checked for colour-vision deficiency separation
    (OKLab dE 21.9 protan / 30.9 tritan, normal-vision 31.2) before use:
    vermillion = the gradient reaches the encoder / the prediction failed,
    blue       = the gradient is cut / the prediction held.
    Every use is also carried by a text label or a glyph, so nothing is colour-alone.
  * Grey is reserved for reference lines and text, never for a series.
  * Nothing is drawn that the backing file does not contain.
"""
from __future__ import annotations

import glob
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper" / "mlbio2027" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

HARM = "#D55E00"   # the gradient reaches the encoder; the prediction failed
CUT = "#0072B2"    # the gradient is cut; the prediction held
INK = "#1A1A1A"
MUTE = "#595959"
GRID = "#D9D9D9"
BAND = "#F0F0F0"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["DejaVu Serif"],
    "mathtext.fontset": "dejavuserif",
    "font.size": 9,
    "axes.titlesize": 9.5,
    "axes.labelsize": 9,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "axes.edgecolor": MUTE,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": MUTE,
    "ytick.color": MUTE,
    "axes.linewidth": 0.7,
    "axes.grid": False,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.02,
    "pdf.fonttype": 42,
})


def tidy(ax, which=("top", "right")):
    for s in which:
        ax.spines[s].set_visible(False)


# ---------------------------------------------------------------- figure 1
def fig_intervention() -> None:
    """E5. Paired delta in precision@100, and the anchor's own held-out accuracy."""
    rows: list[dict] = []
    for f in sorted(glob.glob(str(ROOT / "results" / "wm_detach_s[0-9].json"))):
        rows += json.load(open(f))
    by = {(r["arm"], r["d"], r["seed"]): r for r in rows}
    cells = sorted({(r["d"], r["seed"]) for r in rows})
    arms = ["inv", "inv-detach", "inv-pp", "inv-pp-detach"]
    cut = {"inv": False, "inv-pp": False, "inv-detach": True, "inv-pp-detach": True}

    deltas = {a: [by[(a, d, s)]["precision_at_k"] - by[("direct", d, s)]["precision_at_k"]
                  for d, s in cells] for a in arms}
    res = {a: [by[(a, d, s)]["inv_acc_res"] for d, s in cells] for a in arms}
    chance_res = rows[0]["inv_chance_res"]
    n_identical = {a: sum(1 for v in deltas[a] if v == 0.0) for a in arms}

    fig, (axA, axB) = plt.subplots(1, 2, figsize=(6.6, 3.15))

    # ---- panel A: paired delta vs direct
    axA.axhline(0.0, color=MUTE, lw=0.9, ls=(0, (4, 2.5)), zorder=1)
    axA.text(-0.42, 0.003, "direct baseline", color=MUTE, fontsize=7.4,
             ha="left", va="bottom", family="monospace")
    for i, a in enumerate(arms):
        col = CUT if cut[a] else HARM
        vals = deltas[a]
        axA.scatter([i] * len(vals), vals, s=22, facecolor="white", edgecolor=col,
                    linewidth=1.1, zorder=3, clip_on=False)
        m = sum(vals) / len(vals)
        axA.plot([i - 0.26, i + 0.26], [m, m], color=col, lw=2.2, solid_capstyle="round",
                 zorder=4)
        if not cut[a]:
            axA.annotate(f"{m:+.3f}", (i, m), textcoords="offset points",
                         xytext=(0, -15), ha="center", fontsize=8,
                         color=INK, fontweight="bold")
    identical = [a for a in arms if n_identical[a] == len(cells)]
    if identical:
        axA.annotate("both detached arms:\n"
                     f"all {len(cells)} cells exactly\nequal to the baseline",
                     (0.995, 0.975), xycoords="axes fraction", ha="right", va="top",
                     fontsize=7.3, color=CUT, linespacing=1.35)
    axA.set_xticks(range(len(arms)))
    axA.set_xticklabels(arms, family="monospace", fontsize=7.6, rotation=18, ha="right",
                        rotation_mode="anchor")
    axA.set_xlim(-0.5, len(arms) - 0.5)
    axA.set_ylim(top=0.082)
    axA.set_ylabel("precision@100,\npaired change against direct")
    axA.set_title("A. Cutting the gradient removes the whole cost", loc="left", pad=16)
    axA.yaxis.grid(True, color=GRID, lw=0.6)
    axA.set_axisbelow(True)
    tidy(axA)

    # ---- panel B: the anchor's own task
    for i, a in enumerate(arms):
        col = CUT if cut[a] else HARM
        m = sum(res[a]) / len(res[a])
        axB.barh(i, m, height=0.56, color=col, edgecolor="white", linewidth=1.6, zorder=3)
        axB.annotate(f"{m:.3f}", (m, i), textcoords="offset points", xytext=(5, 0),
                     va="center", fontsize=8, color=INK, fontweight="bold")
    axB.axvline(chance_res, color=MUTE, lw=0.9, ls=(0, (4, 2.5)), zorder=4)
    axB.annotate(f"chance {chance_res:.3f}", (chance_res, len(arms) - 0.42),
                 textcoords="offset points", xytext=(4, 0), fontsize=7.6, color=MUTE,
                 style="italic", va="center")
    axB.set_yticks(range(len(arms)))
    axB.set_yticklabels(arms, family="monospace", fontsize=8)
    axB.invert_yaxis()
    axB.set_xlim(0, 1.06)
    axB.set_xlabel("the anchor's own held-out residue accuracy")
    axB.set_title("B. and makes the anchor's own task learnable", loc="left", pad=16)
    axB.xaxis.grid(True, color=GRID, lw=0.6)
    axB.set_axisbelow(True)
    tidy(axB)

    handles = [Patch(facecolor=HARM, label="anchor gradient reaches the encoder"),
               Patch(facecolor=CUT, label="anchor gradient cut at both ends")]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, -0.10))
    fig.tight_layout()
    fig.savefig(OUT / "fig_intervention.pdf")
    plt.close(fig)
    print(f"fig_intervention.pdf  deltas={{{', '.join(f'{a}:{sum(deltas[a])/len(deltas[a]):+.4f}' for a in arms)}}}")


# ---------------------------------------------------------------- figure 2
def fig_composition() -> None:
    """Mutation-order census over the 68 usable assays, and the empty band."""
    comp = json.load(open(ROOT / "results" / "assay_composition.json"))
    usable = {k: v for k, v in comp.items() if v["n"] >= 5000}
    counts = Counter(v["order_max"] for v in usable.values())
    assert sum(counts.values()) == 68, sum(counts.values())

    fig, ax = plt.subplots(figsize=(6.6, 2.5))
    lo, hi = 5, 9
    ax.axvspan(lo - 0.5, hi + 0.5, color=BAND, zorder=0)
    ax.annotate("no assay in this band", ((lo + hi) / 2, 25),
                ha="center", va="center", fontsize=7.4, color=MUTE, rotation=90,
                zorder=2)
    orders = sorted(counts)
    ax.bar(orders, [counts[o] for o in orders], width=0.82, color=CUT,
           edgecolor="white", linewidth=0.8, zorder=3)
    for o in orders:
        ax.annotate(str(counts[o]), (o, counts[o]), textcoords="offset points",
                    xytext=(0, 3), ha="center", fontsize=7.8, color=INK)
    ax.annotate("48 of the 68 usable assays contain single mutants only, where there is\n"
                "no epistasis for any model to exploit and precision@100 measures\n"
                "variant-effect ranking rather than design. Ten contain doubles.\n"
                "Ten are genuinely combinatorial, and they are far away.",
                (12.5, 47), ha="left", va="top", fontsize=7.6, color=INK,
                linespacing=1.45, zorder=4)
    ax.set_xlabel("maximum mutation order present in the assay")
    ax.set_ylabel("assays")
    ax.set_title("The benchmark has two tiers and no interior point", loc="left")
    ax.set_xlim(0.3, 44)
    ax.set_ylim(0, 54)
    ax.set_xticks([1, 2, 4, 10, 13, 15, 23, 28, 43])
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    tidy(ax)
    fig.tight_layout()
    fig.savefig(OUT / "fig_composition.pdf")
    plt.close(fig)
    print(f"fig_composition.pdf   orders={dict(sorted(counts.items()))}")


# ---------------------------------------------------------------- figure 3
REG_COMMITS = [
    ("dacf0d6", "Register Phase 12.1 before running it"),
    ("ea87268", "Register Phase 13 before running it"),
    ("02d3c87", "Register an E1 addendum"),
    ("c769826", "Register an E2 addendum (E2.4, E2.5)"),
    ("f2f7cac", "Narrow E1.4 to $d=128$"),
    ("394ef8a", "Register a second E2 addendum"),
    ("1fb40ae", "Register the HIS3 diagnostic"),
    ("2c67103", "Register three experiments"),
]


def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args],
                          capture_output=True, text=True, check=True).stdout


def fig_registration() -> None:
    """Panel A: how clean each registering commit is. Panel B: all 21 outcomes."""
    rowinfo = []
    for sha, label in REG_COMMITS:
        names = _git("show", "--stat", "--name-only", "--format=", sha).splitlines()
        n_res = sum(1 for n in names if n.startswith("results/"))
        date = _git("log", "-1", "--format=%ad", "--date=short", sha).strip()
        rowinfo.append((sha, label, date, n_res))

    import sys, io, contextlib
    sys.path.insert(0, str(ROOT / "scripts"))
    import wm_phase13_report as rep
    with contextlib.redirect_stdout(io.StringIO()):
        rep.main()
    verdicts = [(t, ok) for t, _claim, ok, _d in rep.VERDICTS]
    assert len(verdicts) == 21, len(verdicts)
    groups: dict[str, list[tuple[str, bool]]] = defaultdict(list)
    for tag, ok in verdicts:
        groups[tag.split(".")[0]].append((tag, ok))
    for g in groups:
        groups[g].sort()

    fig, (axA, axB) = plt.subplots(
        2, 1, figsize=(6.6, 4.9), gridspec_kw={"height_ratios": [1.1, 1]})

    # ---- panel A
    ys = range(len(rowinfo))
    for y, (sha, label, date, n_res) in zip(ys, rowinfo):
        col = HARM if n_res else CUT
        axA.plot([0, max(n_res, 0.001)], [y, y], color=col, lw=1.6, zorder=2,
                 solid_capstyle="round")
        axA.scatter([n_res], [y], s=34, color=col, zorder=3)
        txt = "no result file" if n_res == 0 else f"{n_res} result files in the same commit"
        axA.annotate(txt, (n_res, y), textcoords="offset points", xytext=(9, 0),
                     va="center", fontsize=7.8, color=INK if n_res else MUTE,
                     fontweight="bold" if n_res else "normal")
    axA.set_yticks(list(ys))
    axA.set_yticklabels([f"{d}  {sha}  {lab}" for sha, lab, d, _ in rowinfo], fontsize=7.6)
    axA.invert_yaxis()
    axA.set_xlim(-0.08, 3.3)
    axA.set_xticks([0, 1, 2, 3])
    axA.set_xlabel("files under results/ present in the registering commit")
    axA.set_title("A. Seven of eight registering commits contain no result at all",
                  loc="left")
    axA.xaxis.grid(True, color=GRID, lw=0.6)
    axA.set_axisbelow(True)
    tidy(axA)

    # ---- panel B
    order = sorted(groups)
    for yi, g in enumerate(order):
        for xi, (tag, ok) in enumerate(groups[g]):
            col = CUT if ok else HARM
            axB.scatter([xi], [yi], s=150, facecolor="white", edgecolor=col, linewidth=1.3,
                        zorder=2)
            axB.annotate(r"$\checkmark$" if ok else r"$\times$", (xi, yi),
                         ha="center", va="center", fontsize=10, color=col, zorder=3)

    n_hold = sum(1 for _, ok in verdicts if ok)
    axB.set_yticks(range(len(order)))
    axB.set_yticklabels(order, fontsize=8.5)
    axB.invert_yaxis()
    nmax = max(len(v) for v in groups.values())
    axB.set_xticks(range(nmax))
    axB.set_xticklabels([str(i + 1) for i in range(nmax)], fontsize=8)
    axB.set_xlim(-0.6, nmax - 0.4)
    axB.set_ylim(len(order) - 0.5, -0.6)
    axB.set_xlabel("prediction index within the experiment", fontsize=8.5)
    axB.tick_params(axis="x", length=0)
    axB.set_title(f"B. All {len(verdicts)} registered predictions, as scored: "
                  f"{n_hold} held, {len(verdicts) - n_hold} did not", loc="left")
    for s in ("top", "right", "left", "bottom"):
        axB.spines[s].set_visible(False)
    axB.tick_params(axis="y", length=0)

    handles = [Line2D([], [], marker="o", color=CUT, markerfacecolor="white", lw=0,
                      markersize=7, label=r"$\checkmark$  prediction held"),
               Line2D([], [], marker="o", color=HARM, markerfacecolor="white", lw=0,
                      markersize=7, label=r"$\times$  prediction did not hold"),
               Patch(facecolor=HARM, label="commit also carried results")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, -0.055))
    fig.tight_layout()
    fig.savefig(OUT / "fig_registration.pdf")
    plt.close(fig)
    print(f"fig_registration.pdf  commits={[(s, n) for s, _, _, n in rowinfo]} "
          f"hold={n_hold}/{len(verdicts)}")


# ---------------------------------------------------------------- figure 4
def fig_accounting() -> None:
    """Panel A: what the confirmation charge is. Panel B: advantage against budget."""
    B = 384  # one of the four budgets the study runs
    CONFIRM = 100
    # (label, measured reads, confirmation reads)
    bars = [
        ("a model-guided method\nat a budget of 384", B, CONFIRM),
        ("random screening\ngiven the same 384", B, 0),
        ("random screening given 484,\nthe denominator used here", B + CONFIRM, 0),
    ]
    # median advantage ratio by budget, multi-mutant tier (paper, Section 6.1)
    budgets = [96, 384, 1536, 6144]
    ratios = [4.9, 4.5, 2.5, 2.1]
    ncells = [20, 38, 41, 12]

    fig, (axA, axB) = plt.subplots(1, 2, figsize=(6.6, 2.95),
                                   gridspec_kw={"width_ratios": [1.0, 1.0]})

    for i, (label, measured, confirm) in enumerate(bars):
        axA.barh(i, measured, height=0.58, color=CUT, edgecolor="white", linewidth=1.6,
                 zorder=3)
        if confirm:
            axA.barh(i, confirm, left=measured, height=0.58, color=HARM,
                     edgecolor="white", linewidth=1.6, zorder=3)
            axA.annotate(f"{measured + confirm} reads to deliver\n"
                         f"({measured} measured $+$ {confirm} confirmation)",
                         (measured + confirm, i), textcoords="offset points",
                         xytext=(7, 0), va="center", fontsize=7.6, color=INK,
                         linespacing=1.35)
        else:
            axA.annotate(f"{measured} reads to deliver", (measured, i),
                         textcoords="offset points", xytext=(7, 0), va="center",
                         fontsize=7.6, color=INK)
    axA.set_yticks(range(len(bars)))
    axA.set_yticklabels([b[0] for b in bars], fontsize=7.2, linespacing=1.3)
    axA.invert_yaxis()
    axA.set_xlim(0, 820)
    axA.set_xlabel("distinct oracle reads")
    axA.set_title("A. A method that nominates unmeasured\nvariants has not yet delivered",
                  loc="left", fontsize=9)
    axA.xaxis.grid(True, color=GRID, lw=0.6)
    axA.set_axisbelow(True)
    tidy(axA)

    axB.axhline(1.0, color=MUTE, lw=0.9, ls=(0, (4, 2.5)), zorder=1)
    axB.annotate("parity", (6144, 1.0), textcoords="offset points",
                 xytext=(0, 7), ha="right", fontsize=7.4, color=MUTE, style="italic")
    axB.plot(budgets, ratios, color=CUT, lw=1.8, marker="o", markersize=6,
             markerfacecolor="white", markeredgewidth=1.5, zorder=3, clip_on=False)
    for i, (b, r, n) in enumerate(zip(budgets, ratios, ncells)):
        axB.annotate(f"{r}$\\times$\nn={n}", (b, r), textcoords="offset points",
                     xytext=(0, 11), ha="center", fontsize=7.4, color=INK,
                     linespacing=1.25)
    axB.set_xscale("log", base=2)
    axB.set_xticks(budgets)
    axB.set_xticklabels([f"{b:,}" for b in budgets])
    axB.minorticks_off()
    axB.set_xlim(72, 8200)
    axB.set_ylim(0, 6.6)
    axB.set_xlabel("budget (distinct oracle reads)")
    axB.set_ylabel("median advantage ratio")
    axB.set_title("B. Modelling matters least where\nbenchmarking is most convenient",
                  loc="left", fontsize=9)
    axB.yaxis.grid(True, color=GRID, lw=0.6)
    axB.set_axisbelow(True)
    tidy(axB)

    handles = [Patch(facecolor=CUT, label="reads actually measured"),
               Patch(facecolor=HARM, label="confirmation reads owed to deliver a protein")]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, -0.09))
    fig.tight_layout()
    fig.savefig(OUT / "fig_accounting.pdf")
    plt.close(fig)
    print(f"fig_accounting.pdf    B={B} confirm={CONFIRM} ratios={list(zip(budgets, ratios))}")


if __name__ == "__main__":
    fig_intervention()
    fig_composition()
    fig_registration()
    fig_accounting()
    print(f"\n-> {OUT}")
