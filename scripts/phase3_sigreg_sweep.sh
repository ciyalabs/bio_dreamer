#!/usr/bin/env bash
# phase3_sigreg_sweep.sh — does raising SIGReg's weight buy back the rank it is losing?
#
# WHY THIS RUN EXISTS
#
# Step 3.2's declared diagnostics (scripts/phase3_training_diagnostics.py) found that
# SIGReg's own statistic *rises* on 5 of 6 assays as the latent collapses, with
# spearman(delta statistic, delta rank) = -0.943, while the inverse head keeps solving its
# task at pos@1 ~ 1.000. Step 3.1 calls SIGReg "the anti-collapse mechanism, and with no
# EMA it is the ONLY one". So the term is not failing, it is being OUTVOTED -- the
# optimiser pays its penalty to buy the dynamics, inverse and reward terms.
#
# That is a correlational claim over six points. This run is the intervention. Step 7.1
# only ever tested SIGReg on/off at the registered weight of 1.0, and OFF moved rank by
# +0.0068 (+0.2 seed sd) -- which is what you expect from removing a term that is already
# being ignored, and says nothing about what happens when it is given more votes.
#
# THE PREDICTION, RECORDED BEFORE THE RUN
#
# This will NOT clear Step 3.2's gate, and the limiting case is already measured.
# `scripts/where_rank_dies.py` reads the trained adapters stage by stage:
#
#     untrained adapter          rank_preserved 0.711 - 0.790   <- clears the 0.70 bar
#     trained, --latent-norm                    0.228 - 0.414
#     trained, registered                       0.024 - 0.120
#
# The architecture clears the gate at initialisation and training destroys it, inside the
# two Linear layers. lambda -> infinity pins the adapter near init, so the sweep's far end
# is a configuration that preserves rank by learning nothing -- and the nearest measured
# point to the gate's corner, the `frozen` rung at 0.748 rank / 0.435 one-step, is already
# over the one-step ceiling of 0.25. So the expected result is a FRONTIER, and the only
# open question is whether it passes through (rank >= 0.70, one-step <= 0.25).
#
# Both outcomes are results. A dose-response curve means the term was outvoted and the
# negative result gets a mechanism. A flat curve means the term is inert at ANY weight,
# which is a far stronger statement than "removing it changes nothing".
#
# WHY THE BASE ARM IS --latent-norm AND NOT THE REGISTERED BASELINE
#
# Two reasons, both measured.
#
# 1. Two of the gate's four clauses are out of SIGReg's reach on the registered arm.
#    CAPSD alone IS the `rank_preserved min` failure (0.0152) and IS the
#    `one_step_vs_identity max` failure (1.0000), and its failure mode is a norm
#    explosion -- latent sd 3.35 at epoch 3 to 6.7e5 at epoch 20. SIGReg is
#    scale-invariant (see --latent-norm's own help text), so no weight can penalise norm
#    growth. The LayerNorm is what removes that direction, and under it CAPSD goes from
#    rank 1.0 and diverging to the BEST assay at 0.444.
# 2. The one-step ceiling is the budget this sweep gets to spend, and the arms differ
#    fivefold in how much of it is left:
#
#                      rank    one-step   headroom under the 0.25 ceiling
#      registered      0.077   0.219      0.031
#      --latent-norm   0.354   0.089      0.161
#
#    The registered arm's lower one-step is also partly an artefact of its own collapse:
#    a near-constant latent is trivially easy to step forward.
#
# DESIGN
#
# lambda in {1, 3, 10, 30} -- a log grid. lambda = 1 is re-run HERE at three seeds rather
# than taken from the 2026-11-29 single-seed read, because the whole point of Phase 7 was
# that single-seed numbers in this project have been wrong: the registered arm's own
# spread is +/- 0.0249 on a mean of 0.0523, 48% relative. A lambda curve where the
# baseline is one seed and the rest are three is not a curve.
#
# Plus one cell per assay for `--ema-decay 0.996`, at lambda = 1. Step 7.1 measured EMA at
# +0.0893 (+3.3 seed sd, real) on the registered arm; it is untested on this one, and it
# is the second anti-collapse mechanism Step 3.1 said did not exist.
#
# All six planning assays, because the gate is mean/min ACROSS assays and because reading
# this project's rank metric on a subset has produced a wrong answer three times
# (Step 7.1's +0.4317 twice, and the ladder run on D7PM05 alone understating the
# configuration by a third). 6 assays x 5 arms x 3 seeds = 90 cells.
#
# BATCH SIZE IS PINNED TO THE REGISTERED RUNS AND IS NOT A FREE PARAMETER.
# The per-assay encode/train batch sizes below are copied from
# scripts/phase7_residue_gate.sh. RESEARCH_PLAN.md already carries a batch-size caveat on
# the pooled-vs-residue comparison (512 vs 24-128, forced by memory); spending a bigger
# card's VRAM on a bigger batch here would add a SECOND confound to the exact arm this
# sweep is measured against. The extra VRAM buys concurrency instead.
#
# SCHEDULING
#
# Assay-major: all 15 cells of one assay run concurrently, then its cache is freed. The
# cells of one assay share the same memmap, so only ONE assay's cache (max 52 GB, CAPSD)
# needs to stay page-resident at a time instead of all 119 GB. The workload is not
# FLOP-bound -- a 20-epoch run is ~1.2 PFLOP, about 17 seconds of A40 compute, against
# ~18 minutes of wall clock -- so the binding resources are vCPU, system RAM and enough
# VRAM for 15 CUDA contexts, not tensor cores.
#
# --track-step none throughout: this is evidence for a Step 3.2 decision not yet taken,
# and the tracker averages every run recorded against a step.
#
#   PY=python3 bash scripts/phase3_sigreg_sweep.sh

set -euo pipefail
EPOCHS=20
CAP=60000
SEEDS=(0 1 2)
LAMBDAS=(1 3 10 30)
OUT_DIR=results/sigreg_sweep
PY="${PY:-python}"
JOBS=0            # 0 = one process per cell of the current assay

while [[ $# -gt 0 ]]; do
  case "$1" in
    --epochs)  EPOCHS="$2"; shift 2 ;;
    --seeds)   IFS=, read -r -a SEEDS <<< "$2"; shift 2 ;;
    --lambdas) IFS=, read -r -a LAMBDAS <<< "$2"; shift 2 ;;
    --out)     OUT_DIR="$2"; shift 2 ;;
    --jobs)    JOBS="$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
mkdir -p "$OUT_DIR"

say() { printf '\n\033[1m== %s  %s\033[0m\n' "$*" "$(date -u +%H:%M)"; }

# `ls GLOB | wc -l` is not safe here: a non-matching glob makes ls exit 2, pipefail
# propagates it, and set -e kills the run before a single cell starts. Found by a dry
# run with a stub interpreter, not on the pod.
count() { local f n=0; shopt -s nullglob; for f in "$@"; do n=$(( n + 1 )); done; echo "$n"; }

# smallest first, so a failure surfaces cheaply before PHOT and CAPSD commit real time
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
# `nproc` reports the HOST's cpus inside a quota-limited container -- 128 on a pod whose
# cgroup quota is 27.2 -- and sizing the thread pools from it oversubscribes them ~5x and
# makes every cell slower. Read the real budget from cgroup v2, then v1, then fall back.
quota_cores() {                       # prints nothing when there is no quota
  local q p
  if [[ -r /sys/fs/cgroup/cpu.max ]]; then           # cgroup v2
    read -r q p < /sys/fs/cgroup/cpu.max
  elif [[ -r /sys/fs/cgroup/cpu/cpu.cfs_quota_us ]]; then   # cgroup v1
    read -r q < /sys/fs/cgroup/cpu/cpu.cfs_quota_us
    read -r p < /sys/fs/cgroup/cpu/cpu.cfs_period_us
  else
    return 0
  fi
  [[ "$q" == "max" || "${q:-0}" -le 0 || "${p:-0}" -le 0 ]] && return 0
  echo $(( q / p > 1 ? q / p : 1 ))
}
CORES=$(quota_cores)
[[ -n "$CORES" ]] || CORES=$(nproc)
RAM_GB=$(awk '/MemTotal/ {printf "%.0f", $2/1048576}' /proc/meminfo)
NGPU=$(nvidia-smi -L | grep -c '^GPU ')
CELLS=$(( ${#LAMBDAS[@]} * ${#SEEDS[@]} + ${#SEEDS[@]} ))   # lambdas + the EMA arm
(( JOBS > 0 )) || JOBS=$CELLS
export OMP_NUM_THREADS=$(( CORES / JOBS > 1 ? CORES / JOBS : 1 ))
export MKL_NUM_THREADS=$OMP_NUM_THREADS OPENBLAS_NUM_THREADS=$OMP_NUM_THREADS
echo "$CORES cores, ${RAM_GB} GB RAM, $NGPU GPU(s), $CELLS cells/assay, \
$JOBS concurrent, $OMP_NUM_THREADS threads each"
$PY - <<'PY'
import shutil, torch
assert torch.cuda.is_available(), "no CUDA -- this needs a GPU pod"
p = torch.cuda.get_device_properties(0)
free = shutil.disk_usage(".").free / 1e9
print(f"{p.name}  {p.total_memory/1e9:.1f} GB VRAM, {free:.0f} GB free disk")
assert free > 70, f"CAPSD's per-residue cache is 52 GB; only {free:.0f} GB free"
PY

# cell: assay, arm label, train batch, extra flags...
cell() {
  local assay="$1" arm="$2" tb="$3" gpu="$4"; shift 4
  local out="$OUT_DIR/${assay}__${arm}.json"
  [[ -f "$out" ]] && { echo "  have $arm"; return 0; }
  CUDA_VISIBLE_DEVICES="$gpu" \
  $PY -I scripts/train_wm_b.py --assay "$assay" --state residue --latent-norm \
      --epochs "$EPOCHS" --batch "$tb" --max-transitions "$CAP" --track-step none \
      "$@" --out "$out" > "$OUT_DIR/${assay}__${arm}.log" 2>&1
}

for A in "${ASSAYS[@]}"; do
  want=$CELLS
  have=$(count "$OUT_DIR/${A}__"*.json)
  if (( have >= want )); then echo "have all $want cells for $A"; continue; fi

  case "$A" in
    CAPSD_AAV2S_Sinai_2021) EB=32;  TB=24  ;;
    PHOT_CHLRE_Chen_2023)   EB=192; TB=128 ;;
    *)                      EB=96;  TB=64  ;;
  esac

  say "$A — encode per-residue, uncapped"
  $PY -I scripts/encode_residue_states.py --assay "$A" --max-transitions 0 \
      --batch-size "$EB" 2>&1 | tail -2

  say "$A — $want cells, $JOBS concurrent (batch $TB, pinned to the registered run)"
  n=0
  for lam in "${LAMBDAS[@]}"; do
    for s in "${SEEDS[@]}"; do
      cell "$A" "sig${lam}__seed${s}" "$TB" $(( n % NGPU )) \
           --sigreg "$lam" --seed "$s" &
      n=$(( n + 1 )); (( n % JOBS )) || wait
    done
  done
  for s in "${SEEDS[@]}"; do
    cell "$A" "sig1_ema__seed${s}" "$TB" $(( n % NGPU )) \
         --sigreg 1 --ema-decay 0.996 --seed "$s" &
    n=$(( n + 1 )); (( n % JOBS )) || wait
  done
  wait
  echo "  $A done: $(count "$OUT_DIR/${A}__"*.json)/$want cells"

  rm -f data/processed/residue_cache/*__"$A".npy
  df -h / | tail -1
done

say "done"
echo "$(count "$OUT_DIR"/*.json) cells written"
# /workspace only exists on the pod; off it, the JSONs in $OUT_DIR are the result and a
# missing tar must not make a completed sweep look failed.
if [[ -d /workspace ]]; then
  tar -czf /workspace/sigreg_sweep.tar.gz "$OUT_DIR"
  ls -la /workspace/sigreg_sweep.tar.gz
fi
echo SIGREG_SWEEP_DONE
