"""Step 7.2's second experiment -- does a committed result reproduce from the committed code?

The tracker has flagged "306 completed runs from a dirty tree" since Phase 0. That flag
says the recorded git sha does not identify the code that produced those runs, which is a
statement about provenance, not about arithmetic. This checks the arithmetic directly:
re-run the computation now, against the artifact committed then, and report the largest
disagreement over every number in it.

Three targets, chosen because each answers a different question:

  firewall      the Step 0.3 hard gate. A test suite over a fixed corpus with no seed
                and no model: if anything reproduces exactly, this does.
  epistasis     Step 1.1's gate metrics. An ordinary least-squares fit over complete
                landscapes -- claimed deterministic, and this is where that claim is
                either demonstrated or withdrawn.
  h1            the H1 headline, re-run at its registered split seed 0. A GP fitted by
                300 steps of Adam on a GPU, which is the hardest of the three to
                reproduce and the most consequential if it does not.
  manifest      the other half of what Step 7.2 asks for: not "does the code give the
                same answer" but "is it still the same data". Every sha256 DATA_REGISTER.md
                records is recomputed from the file on disk.

A target that disagrees is not a failure of this script. It is the measurement.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "phase7_repro.json"
PY = str(ROOT / ".venv" / "bin" / "python")

TARGETS = {
    "firewall": {
        "what": "Step 0.3's hard gate: the leakage firewall's own test suite",
        "cmd": [PY, "-m", "pytest", "tests/unit/test_firewall.py", "-q"],
        "artifact": None,          # the pass/fail IS the result
        "metric": "firewall_tests_passing",
    },
    "epistasis": {
        "what": "Step 1.1's gate metrics over every landscape",
        "cmd": [PY, "-I", "scripts/epistasis_audit.py", "--no-track"],
        "artifact": "data/processed/epistasis_audit.json",
        "metric": "nonadditive_variance_fraction",
    },
    "h1": {
        "what": "the H1 headline at its registered split seed 0",
        "cmd": [PY, "-I", "scripts/gp_reward.py", "--zs-backbone", "msa-transformer",
                "--structure-kernel", "--seed", "0"],
        "artifact": "data/processed/gp_reward_zs-msa-transformer_structkern.json",
        "metric": "spearman_mean_gp",
    },
}


# wall-clock fields are recorded INSIDE some artifacts. They are not results and they
# cannot reproduce: `epistasis_audit.json` stores per-stage seconds, and comparing them
# reported a 182-second "disagreement" on a run whose every number was identical.
TIMING_KEYS = {"timing_s", "seconds", "duration_s", "wall_clock_s", "elapsed_s"}


def leaves(node, path="") -> dict[str, float]:
    """every float in a nested structure, keyed by its path, timings excluded."""
    out = {}
    if isinstance(node, dict):
        for k, v in node.items():
            if k in TIMING_KEYS:
                continue
            out |= leaves(v, f"{path}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            out |= leaves(v, f"{path}[{i}]")
    elif isinstance(node, bool):
        pass
    elif isinstance(node, (int, float)) and math.isfinite(node):
        out[path] = float(node)
    return out


def compare(before: dict, after: dict) -> dict:
    """largest absolute and relative disagreement over the shared keys."""
    shared = sorted(set(before) & set(after))
    worst_abs = worst_rel = 0.0
    where_abs = where_rel = ""
    for k in shared:
        a, b = before[k], after[k]
        d = abs(a - b)
        if d > worst_abs:
            worst_abs, where_abs = d, k
        scale = max(abs(a), abs(b))
        r = d / scale if scale > 1e-12 else 0.0
        if r > worst_rel:
            worst_rel, where_rel = r, k
    return {
        "n_values_compared": len(shared),
        "n_only_before": len(set(before) - set(after)),
        "n_only_after": len(set(after) - set(before)),
        "max_abs_diff": worst_abs, "max_abs_diff_at": where_abs,
        "max_rel_diff": worst_rel, "max_rel_diff_at": where_rel,
        "identical": worst_abs == 0.0 and not (set(before) ^ set(after)),
    }


def check_manifest() -> dict:
    """Recompute every sha256 DATA_REGISTER.md records, from the file on disk.

    The register stores a 12-hex prefix per acquired file. A prefix is enough: a
    collision on 48 bits of a file that also matches by name and size is not the failure
    mode this guards against, which is a re-download that quietly differs.
    """
    import hashlib
    import re

    reg = ROOT / "DATA_REGISTER.md"
    rec = {"target": "manifest",
           "what": "every sha256 recorded in DATA_REGISTER.md, recomputed from disk",
           "files": []}
    if not reg.exists():
        rec["outcome"] = "DATA_REGISTER.md missing"
        return rec

    text = reg.read_text()
    pairs = re.findall(
        r"`([^`]+?\.(?:zip|csv|gz|tar|npz))`[^|]*?`sha256:([0-9a-f]{6,})`", text)
    # the same file may be cited more than once in prose; hash it once
    seen: set[tuple[str, str]] = set()
    pairs = [x for x in pairs if not (x in seen or seen.add(x))]
    # A file the register DECLARES as deleted is still reported, but in its own bucket:
    # a documented deletion is a different fact from a file that is unaccountably absent,
    # and collapsing the two either hides the first or cries wolf about the second.
    declared_gone = set(re.findall(r"NOT RETAINED: *([^\s`]+)", text))
    ok = bad = missing = gone = 0
    for fname, want in pairs:
        hits = [h for d in ("raw", "processed")
                for h in (ROOT / "data" / d).rglob(Path(fname).name)]
        if not hits:
            declared = Path(fname).name in declared_gone
            rec["files"].append({
                "file": fname, "expected": want,
                "outcome": "not retained (declared)" if declared else "not on disk"})
            gone += declared
            missing += not declared
            continue
        h = hashlib.sha256()
        with open(hits[0], "rb") as fh:
            for block in iter(lambda: fh.read(1 << 20), b""):
                h.update(block)
        got = h.hexdigest()
        same = got.startswith(want)
        rec["files"].append({
            "file": str(hits[0].relative_to(ROOT)), "expected": want,
            "observed": got[:len(want)], "outcome": "match" if same else "MISMATCH"})
        ok += same
        bad += not same
    rec["n_match"], rec["n_mismatch"], rec["n_missing"] = ok, bad, missing
    rec["n_not_retained"] = gone
    parts = []
    if bad:
        parts.append(f"{bad} mismatch(es)")
    if missing:
        parts.append(f"{missing} missing")
    if gone:
        parts.append(f"{gone} not retained (declared)")
    rec["outcome"] = "identical" if not parts else ", ".join(parts)
    return rec


def run_target(name: str, spec: dict, keep: Path) -> dict:
    rec = {"target": name, "what": spec["what"], "command": " ".join(spec["cmd"])}
    art = ROOT / spec["artifact"] if spec["artifact"] else None
    backup = None
    if art is not None:
        if not art.exists():
            rec["outcome"] = "no committed artifact to compare against"
            return rec
        backup = keep / f"{name}__committed.json"
        shutil.copy2(art, backup)
        rec["committed_artifact"] = spec["artifact"]

    t0 = time.time()
    p = subprocess.run(spec["cmd"], cwd=ROOT, capture_output=True, text=True)
    rec["seconds"] = round(time.time() - t0, 1)
    rec["exit_code"] = p.returncode
    rec["tail"] = "\n".join(p.stdout.strip().splitlines()[-3:])

    if art is None:
        rec["outcome"] = "reproduced" if p.returncode == 0 else "FAILED"
        return rec

    if p.returncode != 0:
        shutil.copy2(backup, art)          # never leave a half-written artifact behind
        rec["outcome"] = "command failed; committed artifact restored"
        return rec

    now = json.loads(art.read_text())
    then = json.loads(backup.read_text())
    rec["diff"] = compare(leaves(then), leaves(now))
    d = rec["diff"]
    # Three outcomes, not two. A re-run that adds a field -- Step 7.2 added one
    # recording how many order<=2 variants each assay has cached -- changes the key set
    # without changing a single number, and calling that "differs" would report a
    # reproducibility failure that did not happen. Only a REMOVED key or a changed value
    # is a failure.
    if d["max_abs_diff"] == 0.0 and d["n_only_before"] == 0:
        rec["outcome"] = ("identical" if d["n_only_after"] == 0
                          else "identical on every shared value; "
                               f"{d['n_only_after']} field(s) added")
    else:
        rec["outcome"] = "differs"
    # Both copies are kept side by side and the COMMITTED one is put back. Overwriting
    # it would quietly replace a published number with a re-run of it, which is a thing
    # to decide deliberately and not a side effect of checking reproducibility.
    shutil.copy2(art, keep / f"{name}__rerun.json")
    shutil.copy2(backup, art)
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None,
                    choices=sorted(set(TARGETS) | {"manifest"}))
    ap.add_argument("--keep", default=None,
                    help="directory for the before/after pair (default: alongside OUT)")
    args = ap.parse_args()

    keep = Path(args.keep) if args.keep else ROOT / "results" / "phase7_repro_artifacts"
    keep.mkdir(parents=True, exist_ok=True)

    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                         capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                                capture_output=True, text=True).stdout.strip())

    # targets are usually run one at a time, so earlier results are MERGED rather than
    # overwritten -- otherwise `--only h1` silently erases the firewall's record and the
    # seed census stops seeing it.
    previous = json.loads(OUT.read_text()) if OUT.exists() else {"targets": []}
    kept = [t for t in previous.get("targets", [])
            if t["target"] not in (args.only or list(TARGETS) + ["manifest"])]
    out = {"git_sha": sha, "tree_dirty": dirty, "targets": list(kept)}
    for name in (args.only or list(TARGETS) + ["manifest"]):
        if name == "manifest":
            print("\n== manifest: every sha256 in DATA_REGISTER.md", flush=True)
            rec = check_manifest()
            out["targets"].append(rec)
            print(f"   {rec['outcome']}: {rec.get('n_match', 0)} of "
                  f"{len(rec.get('files', []))} file(s) match")
            for f in rec.get("files", []):
                if f["outcome"] != "match":
                    print(f"     {f['outcome']}: {f['file']}")
            continue
        print(f"\n== {name}: {TARGETS[name]['what']}", flush=True)
        rec = run_target(name, TARGETS[name], keep)
        out["targets"].append(rec)
        d = rec.get("diff")
        if d:
            print(f"   {rec['outcome']}: {d['n_values_compared']} values, "
                  f"max |delta| {d['max_abs_diff']:.3g} at {d['max_abs_diff_at'] or '-'}, "
                  f"max relative {d['max_rel_diff']:.3g}")
            if d["n_only_before"] or d["n_only_after"]:
                print(f"   SHAPE CHANGED: {d['n_only_before']} key(s) gone, "
                      f"{d['n_only_after']} new")
        else:
            print(f"   {rec['outcome']} ({rec['seconds']}s)")

    order = list(TARGETS) + ["manifest"]
    out["targets"].sort(key=lambda t: order.index(t["target"]))
    out["all_identical"] = all(
        str(t.get("outcome", "")).startswith(("identical", "reproduced"))
        for t in out["targets"])
    OUT.write_text(json.dumps(out, indent=1))
    print(f"\ntree_dirty={dirty} at {sha[:8]}; "
          f"all_identical={out['all_identical']}")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
