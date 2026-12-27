#!/usr/bin/env bash
# Runs inside a workspace of Computing Tools for AI. It checks the data, the tools and the practice server of the sessions.
set -euo pipefail
check() { if out=$(bash -o pipefail -c "$2" 2>&1); then echo "ok    $1"; else echo "FAULT $1"; echo "$out" | tail -8; faults=1; fi; }
faults=0
export work login password
work=$(mktemp -d)
login=$(awk '/^Login/ {print $2}' ~/aiserver-slip.txt)
password=$(awk '/^Password/ {print $2}' ~/aiserver-slip.txt)
sudo apt-get update -qq > /dev/null && sudo apt-get install -y -qq sshpass > /dev/null

check "the data is complete"          'cd ~/course/data && sha256sum -c --quiet SHA256SUMS && [ "$(find leaves -name "*.png" | wc -l)" -gt 200 ]'
check "every program is there"        'for p in tree unzip jq dos2unix pandoc rsync tmux vim nano gcc make latexmk pdftotext openssl bc file jupyter nbstripout; do command -v $p > /dev/null || { echo "$p is missing"; exit 1; }; done'
check "manual pages"                  'man ls | head -3 | grep -q LS'
check "awk is mawk, as in the notes"  'awk -W version 2>&1 | grep -q mawk'
check "the project of the last weeks" 'cp -r ~/course/data/pipeline "$work/" && cd "$work/pipeline" && make && test -s results/summary.csv'
check "a report in LaTeX"             'cp -r ~/course/data/latex "$work/" && cd "$work/latex" && cp report_template.tex report.tex && latexmk -pdf -interaction=nonstopmode report.tex && pdftotext report.pdf - | head -3'
check "the notebooks"                 'cp -r ~/course/data "$work/data" && cd "$work/data/notebooks" && jupyter nbconvert --to notebook --execute activations.ipynb --output run.ipynb && test -s run.ipynb'
check "log in to the server"          'mkdir -p ~/.ssh && ssh-keyscan aiserver 2> /dev/null > "$work/known" && [ "$(ssh-keygen -lf "$work/known" | awk "/ED25519/ {print \$2}")" = "$(awk "/^Fingerprint/ {print \$2}" ~/aiserver-slip.txt)" ] && [ "$(sshpass -p "$password" ssh -o UserKnownHostsFile="$work/known" "$login@aiserver" hostname)" = aiserver ]'
check "a key, rsync and git on it"    'ssh-keygen -q -t ed25519 -N "" -f "$work/key" && sshpass -p "$password" ssh-copy-id -i "$work/key" -o UserKnownHostsFile="$work/known" "$login@aiserver" && export RSYNC_RSH="ssh -i $work/key -o UserKnownHostsFile=$work/known" && rsync -a ~/course/data "$login@aiserver:course/" && $RSYNC_RSH "$login@aiserver" "cd course/data && sha256sum -c --quiet SHA256SUMS && git init -q --bare -b main ~/git/try.git && jupyter --version > /dev/null"'
exit "$faults"
