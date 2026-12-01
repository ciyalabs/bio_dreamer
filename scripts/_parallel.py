"""Worker-count helper shared by the sweep scripts.

`nproc` lies inside a container: on the pods this project rents it reported 96 while
the cgroup CPU quota was 8, so a pool sized from it oversubscribes about 5x and every
worker slows down. Read the quota instead, falling back to the CPU count only when no
quota is set.
"""
from __future__ import annotations

import os
from pathlib import Path


def quota_cores(default: int = 4) -> int:
    # cgroup v2
    f = Path("/sys/fs/cgroup/cpu.max")
    if f.exists():
        parts = f.read_text().split()
        if len(parts) == 2 and parts[0] != "max":
            return max(1, int(float(parts[0]) / float(parts[1])))
    # cgroup v1
    q = Path("/sys/fs/cgroup/cpu/cpu.cfs_quota_us")
    p = Path("/sys/fs/cgroup/cpu/cpu.cfs_period_us")
    if q.exists() and p.exists():
        qv, pv = int(q.read_text()), int(p.read_text())
        if qv > 0 and pv > 0:
            return max(1, qv // pv)
    try:
        return max(1, len(os.sched_getaffinity(0)))
    except AttributeError:
        return os.cpu_count() or default


def workers(cap: int | None = None) -> int:
    n = quota_cores()
    env = os.environ.get("BD_WORKERS")
    if env:
        n = int(env)
    return max(1, min(n, cap) if cap else n)
