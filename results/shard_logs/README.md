# Shard stdout, kept as the primary source for log-recovered runs

Two scripts in Phase 10 write their JSON only after their last cell — `wm_thesis.py` after
its last (width, seed) and `wm_real.py` after its whole budget loop. Several shards were
stopped early to free a contended GPU, or were still fitting their final arm when the pod
was released, so for those runs the printed line is the only record. `wm_report.py` and
`wm_real_report.py` parse these files when `BD_LOGS` points at this directory, a JSON row
always wins over a log row, and both reports count the recovered rows separately so they
can be told apart.

That matters for 32 runs in `results/wm_objectives.md`. (`results/wm_real.md` needed it
while its shards were mid-flight; all three finished and it now reads entirely from JSON.)
The files are kept here because the pod they were produced on has been terminated, and a
number whose only source is a deleted machine is not a provenance record.

They are committed with `git add -f`: the repository's `.gitignore` carries a `*.log` rule
inherited from a Django template, which silently excluded all 43 of them until 2026-12-02 —
so for a while this README claimed a provenance the repository did not actually carry. Any
log added here in future needs the same `-f`.

The dedup matters as much as the recovery. `fit()` seeds per arm, so re-running a
(width, seed, arm) configuration returns the identical number — and the capacity sweep
re-ran the ablation's own configurations at d = 64 and d = 128. Keying the dedup on the
shard tag counted those twice and inflated `inv` from 0 of 6 cells at p = 0.031 to 0 of 15
at p = 0.001. The merger now keys on (width, seed, arm, measured value), which separates a
duplicate (matches exactly) from a legitimate repeat (essentially never does).

| file | what it is |
|---|---|
| `cap_d{32,64,128,256}.log` | the capacity sweep, stopped at 3–5 seeds per width when the GPU was time-slicing 15 CUDA contexts. Only its d=32 and d=256 cells are new; the rest duplicate the ablation |
| `rec_d{64,128}.log` | the reconstruction arms, partial — `rec_d64` was stopped to free the GPU |
| `rl_long1200.log` | the 4×-training actor check, partial — its first cell matches the 300-update result. Not parsed by either merger; kept for the record |
| `all/` | all 43 shard logs from the pod, including those whose runs are already in JSON. Pointing `BD_LOGS` here is a test of the dedup, not a way to get more data: it adds 2 runs (the abandoned d=512 cells) rather than double-counting |

Reproduce the merged reports with:

    BD_LOGS=results/shard_logs python -I scripts/wm_report.py
    BD_LOGS=results/shard_logs python -I scripts/wm_real_report.py

## `perpos/` — Phase 12.1, complete shards

`perpos/` holds the stdout of all ten `wm_perpos.py` shards (two widths × five seeds). Unlike
the Phase 10 logs above, **nothing here is log-recovered**: every shard ran to completion and
wrote its JSON, and all ten `results/wm_perpos_d*s*.json` were md5-verified against the pod
copies before the pod was stopped. The logs are kept for the per-fit wall-clock and because
the machine that produced them has been terminated.

`wm_perpos_report.py` reads only the JSON shards, and dedups on (width, seed, arm) so that
re-running a shard replaces rather than doubles its rows.


## Why these files are the provenance, and not the tracker

`results/tracking.db` — the `bdtrack` ledger — does **not** contain any run from Phases 10,
11 or 12. Its 1,810 rows stop at step id 9.5, and so do `results/summary.json` and
`results/RESULTS.md`, the committed export that stands in for the gitignored database (last
written 2026-12-02T03:23). Every phase since then ran as a standalone script, so for those
results the record is exactly three things: the JSON under `results/`, the logs in this
directory, and the git history — which for Phase 12.1 includes `dacf0d6`, the
pre-registration commit that contains no results and precedes every result file.

So `bdtrack status` is a view of Phases 0–9, not of the project. `RESEARCH_PLAN.md` records the
same boundary under "Tracking this plan" and "What remains" item 6.
