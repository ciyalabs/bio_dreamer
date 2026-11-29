#!/usr/bin/env bash
# phase3_full_pod.sh — Steps 3.1, 3.2, 3.3 and 3.4 in ONE pass per assay.
#
# Supersedes phase3_pod.sh, which encoded for training and would have needed a second
# encode for evaluation. The per-residue
# cache is built UNCAPPED -- every variant that participates in any transition -- and
# both passes read it:
#
#   training  builds a capped 60,000-transition subset of that same cache
#   Step 3.3  reads the held-out split of that capped build
#   Step 3.4  reads the FULL graph, because a cap fragments it and the chains die
#             (measured on D7PM05: a 60k cap left 54 two-step chains and no four-step)
#
# Encoding once instead of twice saves ~33 minutes of rented GPU. Peak disk is the
# largest single assay (~52 GB on CAPSD), because each cache is freed once that assay's
# training AND evaluation are done.
#
#   bash scripts/phase3_full_pod.sh --token-loss mutated

set -euo pipefail

EPOCHS=20
ALSO_BASELINE=0
TOKEN_LOSS=none
TOKEN_WEIGHT=1.0
SIGREG=1.0
LATENT_NORM=""
ADAPTER=free
RECON_WEIGHT=0.0
EMA_DECAY=0.0
CONTRASTIVE=0.0
MAX_TRANSITIONS=60000
MAX_CHAINS=2000
KS="1,2,3,4,5,6,7,8,9"
OUT_DIR="results/pod_phase3"
PY="${PY:-python}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --epochs)          EPOCHS="$2"; shift 2 ;;
    --token-loss)      TOKEN_LOSS="$2"; shift 2 ;;
    --token-weight)    TOKEN_WEIGHT="$2"; shift 2 ;;
    --sigreg)          SIGREG="$2"; shift 2 ;;
    --latent-norm)     LATENT_NORM="--latent-norm"; shift ;;
    --adapter)         ADAPTER="$2"; shift 2 ;;
    --recon-weight)    RECON_WEIGHT="$2"; shift 2 ;;
    --ema-decay)       EMA_DECAY="$2"; shift 2 ;;
    --contrastive)     CONTRASTIVE="$2"; shift 2 ;;
    --max-transitions) MAX_TRANSITIONS="$2"; shift 2 ;;
    --max-chains)      MAX_CHAINS="$2"; shift 2 ;;
    --ks)              KS="$2"; shift 2 ;;
    --out)             OUT_DIR="$2"; shift 2 ;;
    --also-baseline)   ALSO_BASELINE=1; shift ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }

# smallest first, so the cheap assays confirm the pipeline before CAPSD and PHOT commit
# real GPU time, and each result is written before the next begins
ASSAYS=(
  GCN4_YEAST_Staller_2018
  D7PM05_CLYGR_Somermeyer_2022
  GFP_AEQVI_Sarkisyan_2016
  Q6WV12_9MAXI_Somermeyer_2022
  Q8WTC7_9CNID_Somermeyer_2022
  PHOT_CHLRE_Chen_2023
  CAPSD_AAV2S_Sinai_2021
)

say "0  environment"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
$PY - <<'PY'
import shutil, torch
assert torch.cuda.is_available(), "no CUDA -- this needs a GPU pod"
p = torch.cuda.get_device_properties(0)
free = shutil.disk_usage(".").free / 1e9
print(f"{p.name}  {p.total_memory/1e9:.1f} GB VRAM, {free:.0f} GB free")
assert free > 70, f"need >70 GB for the largest per-residue cache, have {free:.0f} GB"
PY
mkdir -p "$OUT_DIR"
echo "token-loss=$TOKEN_LOSS weight=$TOKEN_WEIGHT sigreg=$SIGREG \
ema=$EMA_DECAY contrastive=$CONTRASTIVE latent_norm='$LATENT_NORM' epochs=$EPOCHS \
adapter=$ADAPTER recon=$RECON_WEIGHT \
also_baseline=$ALSO_BASELINE" | tee "$OUT_DIR/config.txt"

for A in "${ASSAYS[@]}"; do
  case "$A" in
    CAPSD_AAV2S_Sinai_2021) EB=32;  TB=24 ; VB=96  ; CB=48  ;;
    PHOT_CHLRE_Chen_2023)   EB=192; TB=128; VB=1024; CB=512 ;;
    *)                      EB=96;  TB=64 ; VB=512 ; CB=256 ;;
  esac

  say "$A — encode (uncapped: every transition endpoint)"
  $PY -I scripts/encode_residue_states.py --assay "$A" \
      --max-transitions 0 --batch-size "$EB" 2>&1 | tee "$OUT_DIR/encode_$A.log"

  say "$A — train (Steps 3.1/3.2)"
  $PY -I scripts/train_wm_b.py --state residue --assay "$A" \
      --epochs "$EPOCHS" --batch "$TB" --max-transitions "$MAX_TRANSITIONS" \
      --token-loss "$TOKEN_LOSS" --token-weight "$TOKEN_WEIGHT" --sigreg "$SIGREG" \
      --ema-decay "$EMA_DECAY" --contrastive "$CONTRASTIVE" $LATENT_NORM \
      --adapter "$ADAPTER" --recon-weight "$RECON_WEIGHT" \
      --save-checkpoint "$OUT_DIR/checkpoints" \
      --out "$OUT_DIR/wm_residue_$A.json" 2>&1 | tee "$OUT_DIR/train_$A.log"

  CK="$OUT_DIR/checkpoints/wm_residue__$A.pt"
  if [[ -f "$CK" ]]; then
    say "$A — evaluate (Steps 3.3/3.4)"
    $PY -I scripts/eval_wm_b.py --assay "$A" --checkpoint "$CK" \
        --max-transitions "$MAX_TRANSITIONS" --eval-batch "$VB" \
        --max-chains "$MAX_CHAINS" --chain-batch "$CB" --ks "$KS" \
        --out "$OUT_DIR/eval_$A.json" 2>&1 | tee "$OUT_DIR/eval_$A.log"
  else
    echo "  $A: no checkpoint (skipped below --min-transitions); no 3.3/3.4"
  fi

  # The registered architecture, with no remedy and no deviation, on the SAME cache.
  # Training is minutes where encoding is tens of minutes, so carrying the reference
  # configuration through every assay costs little and is what makes "the gate fails"
  # a statement about the design rather than about one configuration of it.
  if [[ "$ALSO_BASELINE" -eq 1 ]]; then
    say "$A — train + evaluate the REGISTERED baseline for reference"
    $PY -I scripts/train_wm_b.py --state residue --assay "$A" \
        --epochs "$EPOCHS" --batch "$TB" --max-transitions "$MAX_TRANSITIONS" \
        --save-checkpoint "$OUT_DIR/checkpoints_baseline" \
        --out "$OUT_DIR/baseline_wm_residue_$A.json" \
        2>&1 | tee "$OUT_DIR/baseline_train_$A.log"
    BCK="$OUT_DIR/checkpoints_baseline/wm_residue__$A.pt"
    if [[ -f "$BCK" ]]; then
      $PY -I scripts/eval_wm_b.py --assay "$A" --checkpoint "$BCK" \
          --max-transitions "$MAX_TRANSITIONS" --eval-batch "$VB" \
          --max-chains "$MAX_CHAINS" --chain-batch "$CB" --ks "$KS" \
          --out "$OUT_DIR/baseline_eval_$A.json" \
          2>&1 | tee "$OUT_DIR/baseline_eval_$A.log"
    fi
  fi

  rm -f data/processed/residue_cache/*__"$A".npy \
        data/processed/residue_cache/*__"$A".done.npy
  echo "  freed the per-residue cache for $A"
  df -h . | tail -1
done

say "collect"
$PY -I scripts/collect_phase3.py --dir "$OUT_DIR" --out "$OUT_DIR/summary.json" || true
if [[ "$ALSO_BASELINE" -eq 1 ]]; then
  say "collect — registered baseline"
  $PY -I scripts/collect_phase3.py --dir "$OUT_DIR" --prefix baseline_ \
      --out "$OUT_DIR/baseline_summary.json" || true
fi
echo
echo "PHASE 3 RUN COMPLETE"
du -sh "$OUT_DIR"
