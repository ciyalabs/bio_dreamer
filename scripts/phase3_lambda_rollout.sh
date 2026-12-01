#!/usr/bin/env bash
# phase3_lambda_rollout.sh -- does a rank-preserving latent still roll out?
#
# WHY THIS RUN EXISTS
#
# `scripts/phase3_sigreg_sweep.sh` found that Step 3.2's collapse was a HYPERPARAMETER
# failure: spearman(lambda, rank_preserved) = +1.000 over lambda in {1,3,10,30}, rank
# moving 0.8746 (244 seed sd), and at lambda = 30 all four registered clauses pass 3/3.
# That sweep answered "can the rank come back". It could not answer the question that
# decides whether the answer is USEFUL, because `train_wm_b.py` measures one-step error
# and nothing downstream of it:
#
#     does a latent with its rank restored still support ACCURATE ONE-STEP DYNAMICS AND
#     REWARD PREDICTION (Step 3.3), and does it still COMPOSE over k steps (Step 3.4)?
#
# HALF OF STEP 3.3 IS ALREADY MEASURED, AND IS NOT RE-ASKED HERE FOR ITS OWN SAKE.
# The sweep's `one_step_vs_identity` is the same quantity as Step 3.3's
# `latent_vs_identity` -- cross-checked at lambda = 1, agreeing to 0.004-0.08 across the
# six assays, the gap being split, n and seed. It already rises monotonically with lambda:
#
#     lambda      1        3        10       30
#     one-step    0.0929   0.1228   0.1624   0.1801      <- ceiling is 0.25
#
# So raising lambda BUYS RANK AND SPENDS ONE-STEP ACCURACY, and at lambda = 30 it has
# spent 72% of the headroom under its own ceiling. What is NOT measured anywhere is the
# half that decides planning:
#
#   * Step 3.3  `reward_vs_identity`, `reward_corr_predicted_vs_true` -- reward error
#     THROUGH the predicted latent. Step 3.3's own stated rationale is that this, not
#     latent MSE, "is what actually matters for planning".
#   * Step 3.4  the k = 1..9 curve, and specifically `reward_corr` at k = 9.
#
# THE PREDICTION, RECORDED BEFORE THE RUN
#
# P1  `latent_vs_identity` rises by about the sweep's factor: ~1.7x at lambda = 10 and
#     ~1.9x at lambda = 30 against lambda = 1. Near-certain -- it is the same quantity,
#     so this is a consistency check on the harness, not a finding.
#
# P2  `reward_corr_predicted_vs_true` falls BELOW the whole lambda = 1 band
#     (0.9776-0.9976) on at least 4 of 6 assays at lambda = 30, but stays above 0.90.
#     Reason for the floor: inverse-dynamics aa top-1 is flat at ~0.998 across every arm
#     of the sweep, so the high-lambda latent is not pinned at init and still steps.
#
# P3  Step 3.4's `latent_vs_identity` stays FLAT in k at every lambda -- it does not
#     compound -- just at a higher level. At lambda = 1 it is flat or falling (PHOT 0.042
#     -> 0.027 over k = 1..9; CAPSD 0.218 -> 0.230). That flatness is a property of the
#     IDENTITY BASELINE degrading as the true state moves k residues away, not evidence
#     the model composes well, and raising lambda should not change it.
#
# P4  Step 3.4's `reward_corr` at k = 9 degrades MORE at higher lambda. At lambda = 1,
#     CAPSD falls 0.9907 -> 0.8348 over k = 1..9 while PHOT holds 0.9974 -> 0.9767. CAPSD
#     at lambda = 30 (rank 2.5668, the pathological cell) ends below its own 0.8348.
#
# P5  THE ONE THAT MATTERS, and the reason this is worth a pod: NO lambda gives both
#     readable rank preservation AND lambda = 1's reward accuracy. The frontier is real
#     and has no free point on it. Confidence: moderate only. If P5 is WRONG -- if
#     lambda = 10 preserves rank at 0.6852 with every assay readable AND holds reward
#     correlation inside the lambda = 1 band -- then Phase 3 has a world model that is
#     both rank-preserving and rollout-capable, which is a POSITIVE result this project
#     does not currently have, and Step 3.2's `rescope` should be revisited.
#
# WHY lambda = 10 IS IN THE GRID AND NOT JUST THE GATE-CLEARING lambda = 30
#
# lambda = 10 is the strongest arm whose every per-assay figure is INTERPRETABLE: its
# maximum is 0.7515 and nothing exceeds 1.0. It misses the gate on ONE clause by 0.0148
# (mean rank 0.6852 vs 0.70) and passes the other three. lambda = 30 buys that last 0.015
# by pushing CAPSD to 2.5668 and Q6WV12 to 1.1006, where the ratio stops distinguishing
# "preserved" from "inflated". Reading the rollout only at lambda = 30 would measure the
# arm whose rank figure cannot be interpreted.
#
# WHY lambda = 1 IS RE-RUN HERE RATHER THAN TAKEN FROM results/pod_phase3/
# Same reason the sweep re-ran it: the existing lambda = 1 eval is from 2026-11-28/29 on a
# different pod, a different checkpoint and code that has moved since. A curve whose
# control comes from another run is not a curve. It costs one extra concurrent cell.
#
# SEEDS. One seed (0) per arm. The sweep already established the seed spread on the rank
# axis (+/- 0.0036 at lambda = 1); this run is about the SHAPE of the reward/rollout
# trade, not its significance, and 3 seeds x 3 arms x 6 assays would triple a 4-hour job
# to answer a question nothing turns on.
#
# COST. The binding cost is CAPSD: 13.9 min to encode (52.3 GB) and ~104 min to train one
# 20-epoch cell at batch 24. Arms run CONCURRENTLY per assay -- the sweep ran 15 at once
# on one A40 and the workload is not FLOP-bound -- so 3 arms cost about what 1 does.
# Eval is nearly free: 13 s to 2.3 min per assay, measured.
#
#   PY=python3 bash scripts/phase3_lambda_rollout.sh

set -euo pipefail
EPOCHS=20
CAP=60000           # training cap, pinned to the registered runs and the sweep
MAX_CHAINS=2000     # pinned to the 2026-11-28/29 eval
KS="1,2,3,4,5,6,7,8,9"
LAMBDAS=(1 10 30)
SEED=0
OUT_DIR=results/phase3_lambda_eval
PY="${PY:-python}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --epochs)  EPOCHS="$2"; shift 2 ;;
    --lambdas) IFS=, read -r -a LAMBDAS <<< "$2"; shift 2 ;;
    --out)     OUT_DIR="$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
mkdir -p "$OUT_DIR"

say() { printf '\n\033[1m== %s  %s\033[0m\n' "$*" "$(date -u +%H:%M:%S)"; }
count() { local f n=0; shopt -s nullglob; for f in "$@"; do n=$(( n + 1 )); done; echo "$n"; }

# smallest first, so a failure surfaces before PHOT and CAPSD commit real time
ASSAYS=(
  D7PM05_CLYGR_Somermeyer_2022
  GFP_AEQVI_Sarkisyan_2016
  Q6WV12_9MAXI_Somermeyer_2022
  Q8WTC7_9CNID_Somermeyer_2022
  PHOT_CHLRE_Chen_2023
  CAPSD_AAV2S_Sinai_2021
)

say "0  environment"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
# `nproc` reports the HOST's cpus inside a quota-limited container; size the thread pools
# from the cgroup quota instead or they oversubscribe ~5x. Lifted from the sweep script.
quota_cores() {
  local q p
  if [[ -r /sys/fs/cgroup/cpu.max ]]; then
    read -r q p < /sys/fs/cgroup/cpu.max
  elif [[ -r /sys/fs/cgroup/cpu/cpu.cfs_quota_us ]]; then
    read -r q < /sys/fs/cgroup/cpu/cpu.cfs_quota_us
    read -r p < /sys/fs/cgroup/cpu/cpu.cfs_period_us
  else
    return 0
  fi
  [[ "$q" == "max" || "${q:-0}" -le 0 || "${p:-0}" -le 0 ]] && return 0
  echo $(( q / p > 1 ? q / p : 1 ))
}
CORES=$(quota_cores); [[ -n "$CORES" ]] || CORES=$(nproc)
NGPU=$(nvidia-smi -L | grep -c '^GPU ')
NARM=${#LAMBDAS[@]}
export OMP_NUM_THREADS=$(( CORES / NARM > 1 ? CORES / NARM : 1 ))
export MKL_NUM_THREADS=$OMP_NUM_THREADS OPENBLAS_NUM_THREADS=$OMP_NUM_THREADS
echo "$CORES cores, $NGPU GPU(s), $NARM arms/assay concurrent, $OMP_NUM_THREADS threads each"
$PY - <<'PY'
import shutil, torch
assert torch.cuda.is_available(), "no CUDA -- this needs a GPU pod"
p = torch.cuda.get_device_properties(0)
free = shutil.disk_usage(".").free / 1e9
print(f"{p.name}  {p.total_memory/1e9:.1f} GB VRAM, {free:.0f} GB free disk")
assert free > 70, f"CAPSD's per-residue cache is 52 GB; only {free:.0f} GB free"
PY
echo "epochs=$EPOCHS cap=$CAP chains=$MAX_CHAINS ks=$KS lambdas=${LAMBDAS[*]} seed=$SEED" \
  | tee "$OUT_DIR/config.txt"

for A in "${ASSAYS[@]}"; do
  want=$(( ${#LAMBDAS[@]} ))
  have=$(count "$OUT_DIR/eval__${A}__sig"*.json)
  if (( have >= want )); then echo "have all $want evals for $A"; continue; fi

  case "$A" in
    CAPSD_AAV2S_Sinai_2021) EB=32;  TB=24 ; VB=96  ; CB=48  ;;
    PHOT_CHLRE_Chen_2023)   EB=192; TB=128; VB=1024; CB=512 ;;
    *)                      EB=96;  TB=64 ; VB=512 ; CB=256 ;;
  esac

  say "$A  encode per-residue, uncapped"
  $PY -I scripts/encode_residue_states.py --assay "$A" --max-transitions 0 \
      --batch-size "$EB" > "$OUT_DIR/encode__${A}.log" 2>&1
  tail -1 "$OUT_DIR/encode__${A}.log"

  # TRAIN all arms concurrently -- they share one memmap, and the job is not FLOP-bound.
  say "$A  train ${#LAMBDAS[@]} arms concurrently (batch $TB)"
  n=0
  for lam in "${LAMBDAS[@]}"; do
    ck="$OUT_DIR/ck__sig${lam}"
    mkdir -p "$ck"
    if [[ -f "$ck/wm_residue__${A}.pt" ]]; then echo "  have checkpoint sig${lam}"; continue; fi
    CUDA_VISIBLE_DEVICES=$(( n % NGPU )) \
    $PY -I scripts/train_wm_b.py --assay "$A" --state residue --latent-norm \
        --epochs "$EPOCHS" --batch "$TB" --max-transitions "$CAP" --track-step none \
        --sigreg "$lam" --seed "$SEED" --save-checkpoint "$ck" \
        --out "$OUT_DIR/train__${A}__sig${lam}.json" \
        > "$OUT_DIR/train__${A}__sig${lam}.log" 2>&1 &
    n=$(( n + 1 ))
  done
  wait
  echo "  trained: $(count "$OUT_DIR"/ck__sig*/wm_residue__"${A}".pt)/${#LAMBDAS[@]}"

  # EVAL sequentially -- it is minutes at most and the chain sampler wants the RAM.
  say "$A  eval Steps 3.3 + 3.4, ${#LAMBDAS[@]} arms"
  for lam in "${LAMBDAS[@]}"; do
    out="$OUT_DIR/eval__${A}__sig${lam}.json"
    [[ -f "$out" ]] && { echo "  have eval sig${lam}"; continue; }
    $PY -I scripts/eval_wm_b.py --assay "$A" \
        --checkpoint "$OUT_DIR/ck__sig${lam}/wm_residue__${A}.pt" \
        --max-transitions "$CAP" --eval-batch "$VB" --chain-batch "$CB" \
        --max-chains "$MAX_CHAINS" --ks "$KS" --seed "$SEED" --out "$out" \
        > "$OUT_DIR/eval__${A}__sig${lam}.log" 2>&1
    echo "  sig${lam}: $(grep -oE '3_3[^,]*' "$OUT_DIR/eval__${A}__sig${lam}.log" | head -1 || echo wrote)"
  done

  rm -f data/processed/residue_cache/*__"$A".npy
  df -h / | tail -1
done

say "done"
echo "$(count "$OUT_DIR"/eval__*.json) evals written"
if [[ -d /workspace ]]; then
  tar -czf /workspace/phase3_lambda_eval.tar.gz "$OUT_DIR"
  ls -la /workspace/phase3_lambda_eval.tar.gz
fi
echo PHASE3_LAMBDA_ROLLOUT_DONE
