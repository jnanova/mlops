#!/usr/bin/env bash
# strict.sh CLASS: fragile.sh with strict mode
set -euo pipefail
class=$1
mkdir -p work
cp ../data/leaves/$clas/*.png work/
echo "copied $(ls work | wc -l) images of class $class"
