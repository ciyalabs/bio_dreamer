#!/usr/bin/env bash
# phase7_pod.sh — Step 7.1's four unmeasured ablations, on a rented GPU.
#
# Six of the ten registered ablations were measured by the phase whose subject they
# were (see scripts/phase7_inventory.py). These four were not:
#
#   abl_sigreg        SIGReg OFF was never run. The registered ladder only ADDS rungs,
#                     and Step 3.1 calls SIGReg the only anti-collapse mechanism, so
#                     the one configuration nobody tried is the one without it.
#   abl_inverse_head  never run. Predicted to contribute nothing because Step 1.4
#                     recovers the action at 0.999 from the frozen rows.
#   abl_ema           run once, one seed, one assay, recorded in prose. Its reported
#                     effect is on STABILITY, which one seed cannot establish.
#   abl_pooling       the existing pooled and per-residue runs differ in assay set and
#                     epoch count as well as in state.
#
# Two assays, chosen for what each makes possible rather than for coverage:
#
#   D7PM05  every one of its 20,513 transitions is used, so there is no subsample and
#           no seed-dependent transition set. It is also the assay the Step 3.2 remedy
#           ladder ran on, so these numbers join that table directly.
#   PHOT    the only assay where the pooled and per-residue arms can see the SAME
#           transitions. Measured before the run: at the time the design was fixed the
#           pooled cache held 165,531 of the assay's 167,529 variants (98.81%), so the
#           two candidate pools differed and `rng.choice` drew different 20,000s -- the
#           match would have been on transition COUNT only. Step 7.2's H1 re-seed encode
#           then supplied the missing 1,998 variants as a side effect, and the two arms
#           now select bit-identical transition sets at every seed (verified by hashing
#           the chosen parent->child pairs). The pairing is exact.
#
# Writes one JSON per (assay, arm, seed) as it goes, so a pod that dies at run 17 of 21
# still leaves 16 usable results.
#
#   bash scripts/phase7_pod.sh

set -euo pipefail

EPOCHS=20
SEEDS=(0 1 2)
OUT_DIR="results/pod_phase7"
PY="${PY:-python}"
ONLY=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --epochs) EPOCHS="$2"; shift 2 ;;
    --seeds)  IFS=, read -r -a SEEDS <<< "$2"; shift 2 ;;
    --out)    OUT_DIR="$2"; shift 2 ;;
    --only)   ONLY="$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }

say "0  environment"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
$PY - <<'PY'
import shutil, torch
assert torch.cuda.is_available(), "no CUDA -- this needs a GPU pod"
p = torch.cuda.get_device_properties(0)
free = shutil.disk_usage(".").free / 1e9
print(f"{p.name}  {p.total_memory/1e9:.1f} GB VRAM, {free:.0f} GB free")
assert free > 60, f"PHOT's uncapped per-residue cache is 50 GB; only {free:.0f} GB free"
PY
mkdir -p "$OUT_DIR"

run_arm() {   # assay, arm name, max_transitions, train batch, extra flags...
  local assay="$1" arm="$2" cap="$3" tb="$4"; shift 4
  for s in "${SEEDS[@]}"; do
    local out="$OUT_DIR/${assay}__${arm}__seed${s}.json"
    if [[ -f "$out" ]]; then echo "  have $out"; continue; fi
    say "$assay / $arm / seed $s"
    # NOT piped through `tail`: the per-epoch lines are the only progress signal a
    # detached run has, and without them a slow run and a stuck one look identical.
    # Measured the hard way on the first PHOT arm, which ran 25 minutes with no output.
    $PY -I scripts/train_wm_b.py --assay "$assay" --epochs "$EPOCHS" \
        --batch "$tb" --max-transitions "$cap" --seed "$s" "$@" \
        --out "$out" 2>&1
  done
}

# ---- D7PM05: SIGReg, the inverse head, the EMA target ----------------------
# 60,000 is Phase 3's cap and is above D7PM05's 20,513, so every transition is used
# and the seed moves the model and the train/validation split but NOT which
# transitions exist. (0 would also mean uncapped now, but an explicit cap above the
# total says the same thing without depending on that.)
if [[ -z "$ONLY" || "$ONLY" == "d7pm05" ]]; then
  A=D7PM05_CLYGR_Somermeyer_2022
  say "$A — encode per-residue, uncapped (7.2 GB)"
  $PY -I scripts/encode_residue_states.py --assay "$A" --max-transitions 0 \
      --batch-size 96 2>&1 | tail -3

  run_arm "$A" registered  60000 64 --state residue
  run_arm "$A" sigreg_off  60000 64 --state residue --sigreg 0
  run_arm "$A" contrastive 60000 64 --state residue --sigreg 0 --contrastive 1.0
  run_arm "$A" inverse_off 60000 64 --state residue --inverse-weight 0
  run_arm "$A" ema         60000 64 --state residue --ema-decay 0.996

  rm -f data/processed/residue_cache/*__"$A".npy
  echo "freed $A's per-residue cache"
fi

# ---- H1's order<=2 pool, so the split seed can move at all -----------------
# Step 7.2 needs >= 3 seeds on H1's headline. `h1_split` samples 300 training points
# from the order<=2 pool, and the cache holds only the draw seed 0 made, so every other
# seed died on a KeyError. Encoding the pool makes the seed a parameter. The four assays
# the leakage firewall bans are NOT widened -- the workload drops them and says so, and
# their draw stays frozen.
if [[ -z "$ONLY" || "$ONLY" == "h1reseed" ]]; then
  say "H1 order<=2 pool — pooled encode (21.4M residues over 7 assays)"
  $PY -I scripts/encode_corpus.py --workload h1-reseed --pooled --batch-size 96 \
      2>&1 | tail -6
  du -sh data/processed/pooled_cache
fi

# ---- PHOT: the pooled / per-residue pair -----------------------------------
# The encode is UNCAPPED so that both arms draw from the same 1,231,742-transition
# index; training is capped at 20,000 for both, with the same seed, so the two arms
# see the same transitions.
if [[ -z "$ONLY" || "$ONLY" == "phot" ]]; then
  A=PHOT_CHLRE_Chen_2023
  say "$A — encode per-residue, uncapped (50 GB)"
  $PY -I scripts/encode_residue_states.py --assay "$A" --max-transitions 0 \
      --batch-size 192 2>&1 | tail -3

  # Only the per-residue arm runs here; its pooled partner runs at home, where the
  # 394 MB pooled cache already is. Both are pinned to 20,000 transitions -- the
  # variable Phase 3 showed this metric tracks (0.22/0.34/1.10 at 3,769/20,142/60,000)
  # -- and with the cache complete on both sides they draw the same 20,000.
  run_arm "$A" registered_residue 20000 128 --state residue

  rm -f data/processed/residue_cache/*__"$A".npy
  echo "freed $A's per-residue cache"
fi

say "done"
ls -la "$OUT_DIR"/*.json | wc -l
tar -czf /workspace/phase7_results.tar.gz "$OUT_DIR" \
    data/processed/pooled_cache 2>/dev/null || \
  tar -czf /workspace/phase7_results.tar.gz "$OUT_DIR"
ls -la /workspace/phase7_results.tar.gz
echo DONE
