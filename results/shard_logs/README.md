# Shard stdout, kept as the primary source for log-recovered runs

Two scripts in Phase 10 write their JSON only after their last cell — `wm_thesis.py` after
its last (width, seed) and `wm_real.py` after its whole budget loop. Several shards were
stopped early to free a contended GPU, or were still fitting their final arm when the pod
was released, so for those runs the printed line is the only record. `wm_report.py` and
`wm_real_report.py` parse these files when `BD_LOGS` points at this directory, a JSON row
always wins over a log row, and both reports count the recovered rows separately so they
can be told apart.

That matters for 61 runs: 50 in `results/wm_objectives.md` and 11 in `results/wm_real.md`.
The files are kept here because the pod they were produced on has been terminated, and a
number whose only source is a deleted machine is not a provenance record.

| file | what it is |
|---|---|
| `cap_d{32,64,128,256}.log` | the capacity sweep, stopped at 3–5 seeds per width when the GPU was time-slicing 15 CUDA contexts |
| `wmreal_s{0,1,2}.log` | HIS3, three seeds; the `all-sig0.1` arm was still fitting at release |
| `rl_long1200.log` | the 4×-training actor check, partial — its first cell matches the 300-update result |
| `rec_d128.log` | the reconstruction arms, partial |

Reproduce the merged reports with:

    BD_LOGS=results/shard_logs python -I scripts/wm_report.py
    BD_LOGS=results/shard_logs python -I scripts/wm_real_report.py
