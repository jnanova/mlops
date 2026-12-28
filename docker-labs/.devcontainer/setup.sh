#!/usr/bin/env bash
# Runs once, when the workspace is made: the tools, and the saved work of the student.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
sudo apt-get update
sudo apt-get install -y --no-install-recommends python3 python3-venv python3-pip git nano curl
sudo rm -rf /var/lib/apt/lists/*
sudo ln -sf "$here/lab" /usr/local/bin/lab
mkdir -p ~/mlops
grep -q 'lab hello' ~/.bashrc || cat >> ~/.bashrc <<'BASH'
lab hello
[ ! -d ~/mlops/credit-default-mlops ] || cd ~/mlops/credit-default-mlops
BASH
# The password helper of the workspace knows only this repository. In the project, Git asks for the token (Lab 11).
printf '[credential]\n\thelper =\n' > ~/.gitconfig-project
printf '[includeIf "gitdir:~/mlops/"]\n\tpath = ~/.gitconfig-project\n' > ~/.gitconfig-first
[ ! -f ~/.gitconfig ] || cat ~/.gitconfig >> ~/.gitconfig-first
mv ~/.gitconfig-first ~/.gitconfig
lab back
