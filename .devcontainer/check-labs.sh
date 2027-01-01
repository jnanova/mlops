#!/usr/bin/env bash
# Runs inside a workspace. It prepares every lab of the course and starts its tests.
# A step that the student still has to write is expected. A missing program, package or file is a fault.
set -uo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
course=${1:?usage: check-labs.sh COURSE}
faults=0
total=0
for config in "$repo/.devcontainer/$course"-{lab,session}-*/devcontainer.json; do
    [ -f "$config" ] || continue
    total=$((total + 1))
    name=$(basename "$(dirname "$config")")
    dir=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["containerEnv"]["LAB_DIR"])' "$config")
    prepare=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["containerEnv"].get("LAB_PREPARE", ""))' "$config")
    cd "$repo/$dir" || { echo "FAULT $name: no folder $dir"; faults=$((faults + 1)); continue; }
    if [ -n "$prepare" ] && ! out=$(timeout 300 bash -c "$prepare" 2>&1); then
        echo "FAULT $name: could not prepare"; echo "$out" | tail -5; faults=$((faults + 1)); continue
    fi
    if [ -f check.py ]; then tests="python3 check.py"
    elif [ -x check ]; then tests=./check
    elif [ -f check_project.py ] && [ ! -f Makefile ]; then tests="python3 check_project.py template"
    elif [ ! -f Makefile ]; then echo "ok    $name (no tests)"; continue
    elif grep -qsE '^test:' Makefile ../common/lab.mk; then tests="make test"
    else tests="make sim"; fi
    out=$(timeout 240 $tests 2>&1)
    if [ $? -eq 124 ]; then
        echo "slow  $name: the tests need more than 4 minutes"
    elif echo "$out" | grep -E 'ModuleNotFoundError|ImportError|command not found|not found$|cannot find|No such file|No rule to make' ; then
        echo "FAULT $name"; echo "$out" | tail -5; faults=$((faults + 1))
    else
        echo "ok    $name: $(echo "$out" | grep -v '^$' | tail -1 | cut -c1-110)"
    fi
done
echo "$course: $total labs, $faults faults"
[ "$faults" -eq 0 ]
