#!/usr/bin/env bash
# train.sh: run the simulated training job with the settings in
# config.ini, and print its result
lr=$(awk -F' = ' '$1 == "learning_rate" {print $2}' config.ini)
epochs=$(awk -F' = ' '$1 == "epochs" {print $2}' config.ini)
seed=$(awk -F' = ' '$1 == "seed" {print $2}' config.ini)
python3 ~/course/data/scripts/train_sim.py \
  --lr "$lr" --epochs "$epochs" --seed "$seed" --delay 0 |
  tail -n 1 | cut -d' ' -f4-
