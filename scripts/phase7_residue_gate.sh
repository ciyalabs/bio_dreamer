#!/usr/bin/env bash
# phase7_residue_gate.sh — Step 3.2's gate on the REGISTERED per-residue state, at 3 seeds.
#
# Two things need this run.
#
# 1. Step 7.2's census. Of 32 registered headline numbers, Step 3.2's five are the last
#    still resting on a single seed; every other single-seed number was closed during
#    Phase 7. `min_seeds_on_headline` is 1 because of them, so the gate fails on them
#    alone.
# 2. The pooling ablation. `scripts/phase7_pooled_gate.sh` reads the same gate on the
#    POOLED state across the same six assays at the same three seeds. Running the
#    registered state the same way turns Step 7.1's single-assay +0.4317 into a paired
#    2 x 3 x 6 comparison at gate scale.
#
# One assay at a time, because each per-residue cache is 7-52 GB and they do not fit
# together; the cache is freed once that assay's three seeds are done. The gate is
# mean/min ACROSS assays, so `scripts/phase7_gate_collect.py` aggregates the per-assay
# JSONs rather than train_wm_b doing it in one pass.
#
# --track-step none throughout: this is evidence for a Step 3.2 decision not yet taken,
# and the tracker averages every run recorded at a step.
#
#   PY=python3 bash scripts/phase7_residue_gate.sh

set -euo pipefail
EPOCHS=20
CAP=60000
SEEDS=(0 1 2)
OUT_DIR=results/residue_gate
PY="${PY:-python}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --epochs) EPOCHS="$2"; shift 2 ;;
    --seeds)  IFS=, read -r -a SEEDS <<< "$2"; shift 2 ;;
    --out)    OUT_DIR="$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
mkdir -p "$OUT_DIR"

say() { printf '\n\033[1m== %s  %s\033[0m\n' "$*" "$(date -u +%H:%M)"; }

# smallest first, so a failure surfaces cheaply before CAPSD and PHOT commit real time
ASSAYS=(
  D7PM05_CLYGR_Somermeyer_2022
  GFP_AEQVI_Sarkisyan_2016
  Q6WV12_9MAXI_Somermeyer_2022
  Q8WTC7_9CNID_Somermeyer_2022
  PHOT_CHLRE_Chen_2023
  CAPSD_AAV2S_Sinai_2021
)

nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CORES=$(nproc)
export OMP_NUM_THREADS=$(( CORES / 3 > 1 ? CORES / 3 : 1 ))
export MKL_NUM_THREADS=$OMP_NUM_THREADS OPENBLAS_NUM_THREADS=$OMP_NUM_THREADS
echo "$CORES cores, 3 seeds concurrent, $OMP_NUM_THREADS threads each"

for A in "${ASSAYS[@]}"; do
  have=0
  for s in "${SEEDS[@]}"; do
    [[ -f "$OUT_DIR/${A}__seed${s}.json" ]] && have=$(( have + 1 ))
  done
  if (( have == ${#SEEDS[@]} )); then echo "have all seeds for $A"; continue; fi

  case "$A" in
    CAPSD_AAV2S_Sinai_2021) EB=32;  TB=24  ;;
    PHOT_CHLRE_Chen_2023)   EB=192; TB=128 ;;
    *)                      EB=96;  TB=64  ;;
  esac

  say "$A — encode per-residue, uncapped"
  $PY -I scripts/encode_residue_states.py --assay "$A" --max-transitions 0 \
      --batch-size "$EB" 2>&1 | tail -2

  say "$A — train ${#SEEDS[@]} seeds concurrently"
  for s in "${SEEDS[@]}"; do
    out="$OUT_DIR/${A}__seed${s}.json"
    [[ -f "$out" ]] && continue
    $PY -I scripts/train_wm_b.py --assay "$A" --state residue --epochs "$EPOCHS" \
        --batch "$TB" --max-transitions "$CAP" --seed "$s" --track-step none \
        --out "$out" > "$OUT_DIR/${A}_s${s}.log" 2>&1 &
  done
  wait
  echo "  $A done: $(ls "$OUT_DIR/${A}__seed"*.json 2>/dev/null | wc -l) seed(s)"

  rm -f data/processed/residue_cache/*__"$A".npy
  df -h / | tail -1
done

say "done"
ls "$OUT_DIR"/*.json | wc -l
tar -czf /workspace/residue_gate.tar.gz "$OUT_DIR"
echo RESIDUE_GATE_DONE
