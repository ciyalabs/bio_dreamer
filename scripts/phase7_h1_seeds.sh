#!/usr/bin/env bash
# phase7_h1_seeds.sh — H1's headline at several split seeds, for Step 7.2.
#
# H1's verdict rested on split seed 0 because no other seed would run: `h1_split` draws
# 300 training points from the order<=2 pool and only that one draw was encoded, so
# seeds 1-4 died on a KeyError. With the pool encoded (`encode_corpus.py --workload
# h1-reseed`), the seed is a free parameter and this measures the spread.
#
# The four assays the leakage firewall bans were NOT widened, so their training draw is
# whatever is already cached and does not move with the seed. The spread this reports is
# therefore a LOWER bound on H1's split-to-split variance.
#
#   bash scripts/phase7_h1_seeds.sh [--seeds 0,1,2,3,4]

set -euo pipefail
SEEDS=(0 1 2 3 4)
PY="${PY:-.venv/bin/python}"
OUT=data/processed/h1_seeds
while [[ $# -gt 0 ]]; do
  case "$1" in
    --seeds) IFS=, read -r -a SEEDS <<< "$2"; shift 2 ;;
    --out)   OUT="$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
mkdir -p "$OUT"

GP=data/processed/gp_reward_zs-msa-transformer_structkern.json
PRED=data/processed/gp_predictions_zs-msa-transformer_structkern.npz
# the committed seed-0 pair is restored at the end: this script must not leave H1's
# published artifact replaced by whichever seed happened to run last
cp "$GP" "$OUT/.committed_gp.json"
cp "$PRED" "$OUT/.committed_pred.npz"
trap 'cp "$OUT/.committed_gp.json" "$GP"; cp "$OUT/.committed_pred.npz" "$PRED"' EXIT

for s in "${SEEDS[@]}"; do
  echo "== split seed $s"
  $PY -I scripts/gp_reward.py --zs-backbone msa-transformer --structure-kernel \
      --seed "$s" 2>&1 | tail -2
  cp "$GP" "$OUT/seed$s.json"
  $PY -I scripts/h1_verdict_gp.py --source "$OUT/seed$s.json" \
      --out "$OUT/verdict_seed$s.json" 2>&1 | tail -2
done
echo "H1_SEEDS_DONE"
