#!/usr/bin/env bash
# phase3_fix_arms.sh — the registered attempt to FIX the Step 3.2 collapse.
#
# `scripts/where_rank_dies.py` localised the failure: the adapter preserves 0.71-0.79 of
# the input's row rank at RANDOM INITIALISATION and 0.23-0.41 after training, and the
# loss happens inside its two Linear layers. So the gate is failed by optimisation, not
# by capacity, and the question is which constraint stops it.
#
# The arms, the selection rule and the predictions are registered in PREREGISTRATION.md
# BEFORE this runs. Two assays, because picking a fix on one assay is how the remedy
# ladder ended up reading the worst one.
#
#   bash scripts/phase3_fix_arms.sh
#
# Encodes each assay once, runs every arm against that one cache, frees it, moves on.

set -euo pipefail

EPOCHS=20
OUT_DIR="results/pod_phase3_fix"
PY="${PY:-python}"
ASSAYS=(D7PM05_CLYGR_Somermeyer_2022 GFP_AEQVI_Sarkisyan_2016)

while [[ $# -gt 0 ]]; do
  case "$1" in
    --epochs) EPOCHS="$2"; shift 2 ;;
    --out)    OUT_DIR="$2"; shift 2 ;;
    --assays) IFS=',' read -r -a ASSAYS <<< "$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

#   name          adapter  recon  what it is
#   lnorm         free     0      control: the configuration that failed
#   orth          orth     0      orthogonal Linear(1280->256); predicted to FAIL
#   recon         free     1.0    input reconstruction; predicted to PASS
#   orth_recon    orth     1.0    both
#   frozen        frozen   0      CONTROL, not a candidate: adapter held at init
ARMS=(
  "lnorm:free:0.0"
  "orth:orth:0.0"
  "recon:free:1.0"
  "orth_recon:orth:1.0"
  "frozen:frozen:0.0"
)

say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }

say "0  environment"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
mkdir -p "$OUT_DIR"

for A in "${ASSAYS[@]}"; do
  say "$A — encode (uncapped)"
  $PY -I scripts/encode_residue_states.py --assay "$A" \
      --max-transitions 0 --batch-size 96 2>&1 | tee "$OUT_DIR/encode_$A.log"

  for SPEC in "${ARMS[@]}"; do
    NAME="${SPEC%%:*}"; REST="${SPEC#*:}"
    ADAPTER="${REST%%:*}"; RECON="${REST#*:}"
    say "$A — arm '$NAME'  (adapter=$ADAPTER recon=$RECON)"
    $PY -I scripts/train_wm_b.py --state residue --assay "$A" \
        --epochs "$EPOCHS" --batch 64 --max-transitions 60000 \
        --latent-norm --adapter "$ADAPTER" --recon-weight "$RECON" \
        --save-checkpoint "$OUT_DIR/ck_$NAME" \
        --out "$OUT_DIR/${NAME}_wm_residue_$A.json" \
        2>&1 | tee "$OUT_DIR/${NAME}_train_$A.log"
  done

  rm -f data/processed/residue_cache/*__"$A".npy \
        data/processed/residue_cache/*__"$A".done.npy
  echo "  freed the per-residue cache for $A"
  df -h . | tail -1
done

say "ARM COMPARISON"
$PY -I - "$OUT_DIR" <<'PY'
import json, sys
from pathlib import Path
d = Path(sys.argv[1])
arms = ["lnorm", "orth", "recon", "orth_recon", "frozen"]
print(f"{'assay':<10} {'arm':<11} {'preserved':>10} {'1step/id':>9} {'recon 1-R2':>11} "
      f"{'pos@1':>7} {'sigreg':>7}")
print("-" * 70)
for f in sorted(d.glob("*_wm_residue_*.json")):
    arm = next((a for a in arms if f.name.startswith(a + "_wm_residue_")), None)
    if arm is None:
        continue
    j = json.loads(f.read_text())
    for assay, r in (j.get("per_assay") or {}).items():
        fin = r.get("final") or {}
        print(f"{assay.split('_')[0]:<10} {arm:<11} "
              f"{fin.get('rank_preserved_vs_input', float('nan')):>10.3f} "
              f"{fin.get('one_step_vs_identity', float('nan')):>9.3f} "
              f"{fin.get('rec', float('nan')):>11.3f} "
              f"{fin.get('inverse_position_top1', float('nan')):>7.3f} "
              f"{fin.get('sigreg_stat', float('nan')):>7.3f}")
print("\nGate: preserved mean >= 0.70 and min >= 0.50, AND one-step mean <= 0.25 "
      "and max <= 0.50")
PY
echo
echo "FIX ARMS COMPLETE"
