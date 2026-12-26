#!/usr/bin/env bash
# shared_words.sh FREQ_CSV: a LaTeX command \sharedwords that gives the number of word types
# that occur in every licence of FREQ_CSV.
set -euo pipefail
freq="${1:?usage: shared_words.sh FREQ_CSV}"
awk -F, 'NR > 1 { n[$3]++; licences[$1] = 1 }
         END { for (l in licences) k++
               for (w in n) if (n[w] == k) shared++
               printf "\\newcommand{\\sharedwords}{%d}\n", shared }' "$freq"
