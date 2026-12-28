#!/usr/bin/env bash
# Runs once, after setup.sh: the passwords of Git, and the saved work of the student.
set -euo pipefail
# The password helper of the workspace knows only this repository. In the project, Git asks for the token (Lab 11).
printf '[credential]\n\thelper =\n' > ~/.gitconfig-project
printf '[includeIf "gitdir:~/mlops/"]\n\tpath = ~/.gitconfig-project\n' > ~/.gitconfig-first
[ ! -f ~/.gitconfig ] || cat ~/.gitconfig >> ~/.gitconfig-first
mv ~/.gitconfig-first ~/.gitconfig
lab back || true
