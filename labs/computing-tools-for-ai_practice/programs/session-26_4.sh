#!/usr/bin/env bash
# environment.sh: print a record of the computer and the software that made the results (Session 26).
set -euo pipefail
echo "date:     $(date '+%Y-%m-%d %H:%M %Z')"
echo "computer: $(hostname), $(grep PRETTY_NAME /etc/os-release | cut -d'"' -f2)"
echo "code:     $(git describe --tags --always --dirty 2> /dev/null || echo 'not a Git repository')"
echo "make:     $(make --version | head -n 1)"
echo "python:   $(python3 --version)"
echo "latex:    $(pdflatex --version | head -n 1)"
echo "Python packages:"
python3 -m pip freeze | grep -i -E '^(numpy|matplotlib|nbconvert|ipykernel)=='
