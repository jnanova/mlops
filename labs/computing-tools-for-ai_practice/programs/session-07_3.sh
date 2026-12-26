#!/usr/bin/env bash
# check_file.sh FILE: say whether FILE is missing, empty or holds data
f="$1"
if [[ ! -e "$f" ]]; then
    echo "$f: does not exist"
elif [[ ! -s "$f" ]]; then
    echo "$f: empty"
else
    echo "$f: $(wc -c < "$f") bytes"
fi
