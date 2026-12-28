#!/usr/bin/env bash
# Prepare the project of one MLOps lab: the project as it stands at the end of the lab before it.
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
n=${MLOPS_LAB:?}
project=~/mlops/credit-default-mlops
export MLFLOW_DISABLE_TELEMETRY=true
mkdir -p ~/mlops
if [ "$n" -eq 1 ]; then
    echo "Lab 1 starts with an empty folder. The workspace is ready."
    exit 0
fi
if [ -d "$project" ]; then
    echo "The project is already here."
    exit 0
fi

before=$((n - 1))
cp -r "$repo/week-$(printf %02d "$before")/lab${before}_project" "$project"
cd "$project"
for name in gitignore dockerignore; do
    if [ -f "$name.txt" ]; then mv "$name.txt" ".$name"; fi
done
if ! ls data/raw/*.xls > /dev/null 2>&1; then
    mkdir -p data/raw
    curl -sSfL --retry 3 -o /tmp/data.zip https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip
    python3 -m zipfile -e /tmp/data.zip data/raw/
    echo "30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933  data/raw/default of credit card clients.xls" | sha256sum -c
fi

python3 -m venv .venv
# shellcheck disable=SC1091
. .venv/bin/activate
pip install --quiet -r requirements-lock.txt
if [ "$n" -eq 3 ]; then
    python src/zoo.py > /dev/null
    python src/nn_model.py > /dev/null
fi
if [ "$n" -ge 4 ]; then
    # The runs of Lab 3, and its champion
    for model in logistic_regression random_forest gradient_boosting gradient_boosting_slow gradient_boosting_small; do
        python src/train.py "model_settings/$model.yaml" > /dev/null 2>&1
    done
    run=$(python - 2> /dev/null <<'PY'
import mlflow
import yaml

config = yaml.safe_load(open("config.yaml"))["mlflow"]
mlflow.set_tracking_uri(config["tracking_uri"])
runs = mlflow.search_runs(experiment_names=[config["experiment"]])
print(runs[runs["tags.mlflow.runName"] == "gradient_boosting_small"]["run_id"].iloc[0])
PY
)
    python src/register.py "$run"
fi

git init --quiet --initial-branch=main
git add -A
git -c user.name="Lab workspace" -c user.email="lab@localhost" commit --quiet -m "The project at the end of Lab $before"
echo "The workspace is ready. The project is in ~/mlops/credit-default-mlops."
