#!/usr/bin/env bash
# counts.sh FREQ_CSV: for each licence, the number of word tokens, of word types, of types that occur
# only once, and the type-token ratio (types / tokens); the longest text first.
# Output columns: licence,tokens,types,once,type_token_ratio
set -euo pipefail
freq="${1:?usage: counts.sh FREQ_CSV}"
echo "licence,tokens,types,once,type_token_ratio"
awk -F, 'NR > 1 { tokens[$1] += $4; types[$1]++; if ($4 == 1) once[$1]++ }
         END { for (l in tokens)
                 printf "%s,%d,%d,%d,%.3f\n", l, tokens[l], types[l], once[l], types[l] / tokens[l] }' "$freq" |
  sort -t, -k2,2nr
