#!/usr/bin/env bash
# frequencies.sh RAW_DIR: how often each word occurs in each licence text RAW_DIR/*.txt, most common first.
# A word is a run of letters, changed to lower case (Session 5). Words with the same count are in
# alphabetical order. Output columns: licence,rank,word,count
set -euo pipefail
raw="${1:?usage: frequencies.sh RAW_DIR}"
export LC_ALL=C                          # the same sort order on every computer
echo "licence,rank,word,count"
for f in "$raw"/*.txt; do
  name=$(basename "$f" .txt)
  tr -cs 'A-Za-z' '\n' < "$f" | tr 'A-Z' 'a-z' | grep -v '^$' |
    sort | uniq -c | sort -k1,1nr -k2,2 |
    awk -v name="$name" '{ print name "," NR "," $2 "," $1 }'
done
