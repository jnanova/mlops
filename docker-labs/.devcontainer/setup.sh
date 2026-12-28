#!/usr/bin/env bash
# Runs once, when the workspace is made: the command lab, and the tools.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
sudo ln -sf "$here/lab" /usr/local/bin/lab
mkdir -p ~/mlops
grep -q 'lab hello' ~/.bashrc || cat >> ~/.bashrc <<'BASH'
# After "lab 7" the terminal is in the folder of the project.
lab() {
    command lab "$@"
    local result=$?
    case "${1:-}" in [0-9]* | restart | start) [ ! -d ~/mlops/credit-default-mlops ] || cd ~/mlops/credit-default-mlops ;; esac
    return $result
}
lab hello
[ ! -d ~/mlops/credit-default-mlops ] || cd ~/mlops/credit-default-mlops
BASH
sudo apt-get update
sudo apt-get install -y --no-install-recommends python3 python3-venv python3-pip git nano curl
sudo rm -rf /var/lib/apt/lists/*
