#!/usr/bin/env bash
# run_job.sh LR SEED: run the simulated training job, and save its
# result in runs/ with the version of the code that produced it
set -euo pipefail
lr="${1:-0.01}"
seed="${2:-1}"
epochs=20
cd "$(dirname "$0")"
version=$(git describe --always --dirty)
mkdir -p runs
out="runs/lr${lr}_seed${seed}_${version}.txt"
{
  echo "commit: $(git rev-parse HEAD)"
  echo "version: $version"
  echo "settings: lr $lr, epochs $epochs, seed $seed"
  python3 ~/course/data/scripts/train_sim.py \
    --lr "$lr" --epochs "$epochs" --seed "$seed" --delay 0 |
    tail -n 1 | cut -d' ' -f4-
} > "$out"
echo "saved $out"
