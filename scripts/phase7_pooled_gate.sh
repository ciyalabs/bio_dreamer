#!/usr/bin/env bash
# phase7_pooled_gate.sh — Step 3.2's gate, re-read on the POOLED state.
#
# Step 3.2 FAILED on the registered per-residue state: rank_preserved_vs_input 0.354
# mean / 0.279 min against a 0.70 / 0.50 bar, over six planning assays. Step 7.1's
# `abl_pooling` then measured the pooled state at +0.4317 (+9.8 seed sd) on PHOT with
# bit-identical transitions. That is far larger than every rung of the registered remedy
# ladder combined, so the obvious question is whether the gate would have passed at all
# had the state been pooled -- and until today it could not be asked.
#
# **Why it could not be asked before.** `results/world_model_B.md` records that the
# pooled cache was built for the H1 and literature splits and excluded the low-order
# PARENTS of transitions, so reading transitions out of it lost most of them: 55 of
# D7PM05's 20,513, 92 of Q6WV12's 34,111. A pooled arm scored on 55 transitions is
# measuring starvation, and the same document warns that "starvation and collapse look
# alike in this metric". Step 7.2's H1 re-seed encode supplied every missing parent as a
# side effect, and the pooled caches now admit exactly what the per-residue ones do:
#
#     CAPSD 45,848 · D7PM05 20,513 · GFP 29,074 · PHOT 1,231,742
#     Q6WV12 34,111 · Q8WTC7 34,533      (GCN4 144, skipped below --min-transitions,
#                                         exactly as in Phase 3)
#
# So this is the same gate, the same six assays, the same 20 epochs and the same 60,000
# cap as the run that failed, with one thing changed.
#
# `train_wm_b.py` reads the gate itself when given every planning assay, so one run per
# seed IS the gate reading; no separate collector is needed for the verdict.
#
#   bash scripts/phase7_pooled_gate.sh

set -euo pipefail
EPOCHS=20
CAP=60000
BATCH=512
SEEDS=(0 1 2)
OUT_DIR=results/pooled_gate
PY="${PY:-.venv/bin/python}"
JOBS=2

while [[ $# -gt 0 ]]; do
  case "$1" in
    --epochs) EPOCHS="$2"; shift 2 ;;
    --seeds)  IFS=, read -r -a SEEDS <<< "$2"; shift 2 ;;
    --jobs)   JOBS="$2"; shift 2 ;;
    --out)    OUT_DIR="$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
mkdir -p "$OUT_DIR"

# One torch process grabs every core for its intra-op pool and then thrashes against a
# second. Measured on the rented A40: five runs at 96 threads each gave load 92 and
# 9 min/epoch; capped at 12 they gave load 10 and 1 min/epoch.
CORES=$(nproc)
export OMP_NUM_THREADS=$(( CORES / JOBS > 1 ? CORES / JOBS : 1 ))
export MKL_NUM_THREADS=$OMP_NUM_THREADS OPENBLAS_NUM_THREADS=$OMP_NUM_THREADS
echo "$CORES cores, $JOBS concurrent, $OMP_NUM_THREADS threads each"

run_seed() {
  local s="$1" out="$OUT_DIR/pooled_gate_seed${s}.json"
  if [[ -f "$out" ]]; then echo "have $out"; return; fi
  echo "=== pooled gate, seed $s === $(date -u +%H:%M)"
  # --track-step none: these runs are evidence for a Step 3.2 decision NOT YET TAKEN,
  # and the tracker aggregates every run at a step. Three pooled runs recorded under
  # 3.2 on 2026-11-30 moved that gate's mean from 0.1597 to 0.2725 by being averaged
  # into a reading of a different architecture. The JSON each run writes is the record.
  $PY -I scripts/train_wm_b.py --state pooled --epochs "$EPOCHS" \
      --batch "$BATCH" --max-transitions "$CAP" --seed "$s" --track-step none \
      --out "$out" > "$OUT_DIR/seed${s}.log" 2>&1
  echo "    seed $s done $(date -u +%H:%M)"
}

i=0
for s in "${SEEDS[@]}"; do
  run_seed "$s" &
  i=$(( i + 1 ))
  if (( i % JOBS == 0 )); then wait; fi
done
wait
echo POOLED_GATE_DONE
