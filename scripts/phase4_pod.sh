#!/usr/bin/env bash
# phase4_pod.sh — Step 4.1 and Step 4.2 (H2) in one pass on one rented GPU.
#
# Three arms x N seeds on one assay, from a single encode. The arms go through
# scripts/train_wm_b.py --arch {b,flow,ddpm}, not through separate scripts, so the data,
# the splits, the seeds, the auxiliary losses and the diagnostics are identical by
# construction -- H2 is a claim about dynamics heads and anything else that differed
# would be measured as if it were one.
#
# Gradient clipping is applied to ALL arms even though only the generative ones need it:
# giving a stabiliser to one arm would confound the comparison. Registered in
# PREREGISTRATION.md along with everything else below, before this was first run.
#
#   bash scripts/phase4_pod.sh --assay PHOT_CHLRE_Chen_2023
#
# PHOT and CAPSD are the only two assays whose transition graphs stay connected out to
# k = 9 (measured in Step 3.4), and `error_growth_slope` is fitted over k = 1..9, so the
# choice of assay is forced rather than preferred.

set -euo pipefail

ASSAY=PHOT_CHLRE_Chen_2023
EPOCHS=20
SEEDS="0 1 2"
ARCHS="b flow ddpm"
SAMPLE_STEPS=4
POINT_SAMPLES=8
MAX_TRANSITIONS=60000
MAX_CHAINS=2000
KS="1,2,3,4,5,6,7,8,9"
OUT_DIR="results/pod_phase4"
PY="${PY:-python}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --assay)          ASSAY="$2"; shift 2 ;;
    --epochs)         EPOCHS="$2"; shift 2 ;;
    --seeds)          SEEDS="$2"; shift 2 ;;
    --archs)          ARCHS="$2"; shift 2 ;;
    --sample-steps)   SAMPLE_STEPS="$2"; shift 2 ;;
    --point-samples)  POINT_SAMPLES="$2"; shift 2 ;;
    --max-transitions) MAX_TRANSITIONS="$2"; shift 2 ;;
    --ks)             KS="$2"; shift 2 ;;
    --out)            OUT_DIR="$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

case "$ASSAY" in
  CAPSD_AAV2S_Sinai_2021) EB=32;  TB=24 ; VB=96  ; CB=48  ;;
  PHOT_CHLRE_Chen_2023)   EB=192; TB=128; VB=1024; CB=512 ;;
  *)                      EB=96;  TB=64 ; VB=512 ; CB=256 ;;
esac

say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }

say "0  environment"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
mkdir -p "$OUT_DIR"
echo "assay=$ASSAY epochs=$EPOCHS seeds='$SEEDS' archs='$ARCHS' K=$SAMPLE_STEPS \
point_samples=$POINT_SAMPLES" | tee "$OUT_DIR/config.txt"

say "$ASSAY — encode once (uncapped: every transition endpoint)"
$PY -I scripts/encode_residue_states.py --assay "$ASSAY" \
    --max-transitions 0 --batch-size "$EB" 2>&1 | tee "$OUT_DIR/encode_$ASSAY.log"

for ARCH in $ARCHS; do
  for SEED in $SEEDS; do
    TAG="${ARCH}_s${SEED}"
    say "$ASSAY — train arm '$ARCH' seed $SEED"
    $PY -I scripts/train_wm_b.py --state residue --assay "$ASSAY" \
        --epochs "$EPOCHS" --batch "$TB" --max-transitions "$MAX_TRANSITIONS" \
        --latent-norm --arch "$ARCH" --sample-steps "$SAMPLE_STEPS" \
        --clip-grad 1.0 --seed "$SEED" \
        --save-checkpoint "$OUT_DIR/ck_$TAG" \
        --out "$OUT_DIR/train_$TAG.json" 2>&1 | tee "$OUT_DIR/train_$TAG.log"

    CK="$OUT_DIR/ck_$TAG/wm_residue__$ASSAY.pt"
    if [[ -f "$CK" ]]; then
      say "$ASSAY — H2 metrics for '$ARCH' seed $SEED"
      $PY -I scripts/eval_h2.py --assay "$ASSAY" --checkpoint "$CK" \
          --max-transitions "$MAX_TRANSITIONS" --eval-batch "$VB" \
          --max-chains "$MAX_CHAINS" --chain-batch "$CB" --ks "$KS" \
          --point-samples "$POINT_SAMPLES" --seed "$SEED" \
          --out "$OUT_DIR/h2_$TAG.json" 2>&1 | tee "$OUT_DIR/h2_$TAG.log"
    else
      echo "  $TAG: no checkpoint, skipping H2"
    fi
  done
done

rm -f data/processed/residue_cache/*__"$ASSAY".npy \
      data/processed/residue_cache/*__"$ASSAY".done.npy
echo "  freed the per-residue cache for $ASSAY"
df -h . | tail -1

say "collect — H2 verdict against the registered thresholds"
$PY -I scripts/collect_h2.py --dir "$OUT_DIR" --out "$OUT_DIR/h2_summary.json" || true
echo
echo "PHASE 4 RUN COMPLETE"
du -sh "$OUT_DIR"
