#!/usr/bin/env bash
# check_labels.sh: list the names in leaves_labels.csv that are not in leaves/
labels=../data/leaves_labels.csv
dir=../data/leaves
missing=0
while IFS=, read -r name label; do
    if [[ "$name" == filename ]]; then
        continue                      # skip the header line
    fi
    if [[ ! -e "$dir/$name" ]]; then
        echo "listed but missing: $name ($label)"
        missing=$(( missing + 1 ))
    fi
done < "$labels"
echo "$missing names are missing"
