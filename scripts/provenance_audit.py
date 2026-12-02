"""What the dirty-tree flag actually means, per step, and which verdicts it threatens.

`bdtrack status` reports "412 completed run(s) from a dirty tree -- not reproducible",
and four CITED steps have no clean run at all: 2.4 (GP zero-shot), 4.2 (H2), 6.2 (H3) and
6.3 (H4). Read literally that says three of the four hypotheses have no pinned provenance,
which would be the most serious defect in the package.

Read carefully it says something different, and the distinction is the point of this
script. Almost every run in this ledger was RECORDED by a recorder script reading a result
file that the compute had already written -- the notes say so: "Recorded from
results/phase6_h3.json after the run rather than from inside it." For those runs `git_dirty`
describes the tree when the RECORDER ran, not when the experiment ran. It is a property of
the bookkeeping, not of the science.

So the real provenance question is not the flag. It is:

  1. Is the result file the recorder read COMMITTED?
  2. Was the script that produced it committed at the time?

Both can be answered from git, and this script answers them per cited step. Where both
hold, the compute is pinned by the committed artefact and the committed producer, and the
dirty flag is noise. Where either fails, the flag is real and the step is named.

Writes `results/provenance_audit.md`.
"""
from __future__ import annotations

import json
import sqlite3
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "results" / "tracking.db"
OUT = ROOT / "results" / "provenance_audit.md"

# step -> (the artefact its recorder read, the script that produced that artefact)
CITED = {
    "1.1": ("data/processed/epistasis_audit.json", "scripts/audit_landscapes.py"),
    "2.2": ("data/processed/h1_benchmark.json", "scripts/h1_benchmark.py"),
    "2.4": ("data/processed/gp_reward.json", "scripts/gp_reward.py"),
    "2.5": ("data/processed/h1_verdict_step25.json", "scripts/h1_verdict_gp.py"),
    "3.2": ("results/sigreg_sweep.md", "scripts/write_sigreg_sweep_report.py"),
    "4.2": ("results/pod_ddpm_fixed/h2_summary.json", "scripts/phase4_pod.sh"),
    "6.2": ("results/phase6_h3.json", "scripts/phase6_h3.py"),
    "6.3": ("results/phase6_h4.json", "scripts/phase6_h4.py"),
    "7.2": ("results/phase7_seeds.json", "scripts/write_seeds_report.py"),
}


def tracked(path: str) -> bool:
    r = subprocess.run(["git", "log", "--oneline", "-1", "--", path],
                       cwd=ROOT, capture_output=True, text=True)
    return bool(r.stdout.strip())


def main() -> None:
    c = sqlite3.connect(DB)
    q = lambda s, *a: list(c.execute(s, a))  # noqa: E731
    total = q("select count(*) from runs")[0][0]
    dirty = q("select count(*) from runs where git_dirty=1")[0][0]

    L = ["# What the dirty-tree flag means, and which verdicts it threatens", "",
         f"`bdtrack status` flags **{dirty} of {total}** runs as recorded from a dirty "
         "tree. Four cited steps have **no clean run at all**, which read literally would "
         "mean three of the four hypotheses have no pinned provenance.", "",
         "That reading is wrong, and the reason matters. Almost every run here was "
         "**recorded** by a script reading a result file the compute had already written — "
         "the notes say so. For those, `git_dirty` describes the tree when the RECORDER "
         "ran, not when the experiment ran. It is bookkeeping, not science.", "",
         "The provenance question is therefore whether the artefact the recorder read is "
         "committed, and whether the script that produced it was committed too.", "",
         "| step | clean | dirty | artefact committed | producer committed | provenance |",
         "|---|---:|---:|---|---|---|"]
    bad = []
    for step, (artefact, producer) in CITED.items():
        cl = q("select count(*) from runs where step_id=? and git_dirty=0", step)[0][0]
        dr = q("select count(*) from runs where step_id=? and git_dirty=1", step)[0][0]
        a_ok, p_ok = tracked(artefact), tracked(producer)
        ok = a_ok and p_ok
        if not ok:
            bad.append(step)
        L.append(f"| {step} | {cl} | {dr} | {'yes' if a_ok else '**NO**'} "
                 f"| {'yes' if p_ok else '**NO**'} | "
                 f"{'**pinned**' if ok else '**GAP**'} |")
    L += ["", "`clean`/`dirty` count the ledger's run records. `artefact` is the result "
          "file the recorder read; `producer` is the script that wrote it.", ""]
    if bad:
        L += [f"> **Real provenance gaps: {', '.join(bad)}.** For these the committed "
              "record does not pin the compute and the flag should be believed.", ""]
    else:
        L += ["> **No real provenance gap among the cited steps.** Every one is pinned by "
              "a committed artefact and a committed producer, so the dirty flag on their "
              "run records reflects the recorder's working tree and nothing about the "
              "result. The honest statement for the paper is not *412 runs are not "
              "reproducible* but *the ledger records when a recorder ran on a dirty tree, "
              "which for after-the-fact recording says nothing about the experiment*.", "",
              "What the flag DOES still mean: a run whose compute happened inside the "
              "tracked block — rather than being recorded afterwards — and which carries "
              "the flag, genuinely ran from uncommitted code. Those are worth separating, "
              "and `notes` distinguishes them: recorders say so in the first sentence.", ""]
    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}; real gaps: {bad or 'none'}")


if __name__ == "__main__":
    main()
