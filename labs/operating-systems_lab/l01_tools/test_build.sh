#!/bin/sh
# test_build.sh: checks the rules of the Makefile (step 1.1): a clean build, nothing to do when nothing has
# changed, and only the objects that include a header made again when the header changes.
make -s clean
if ! make -s gradecount >/dev/null 2>build.log; then cat build.log; rm -f build.log; echo "test_build: make gradecount failed"; exit 1; fi
rm -f build.log
fail() { echo "test_build: $1"; exit 1; }
[ -x gradecount ] || fail "make did not build the program gradecount"
[ -f main.o ] && [ -f fields.o ] && [ -f stats.o ] || fail "gradecount must be linked from main.o, fields.o and stats.o"
[ -f main.d ] && [ -f fields.d ] && [ -f stats.d ] || fail "no dependency files (.d): compile with -MMD -MP"
make -q gradecount || fail "make wants to build again although nothing has changed"
touch fields.h
plan=$(make -n gradecount)
echo "$plan" | grep -q 'fields\.c' || fail "after touching fields.h, make must compile fields.c again"
echo "$plan" | grep -q 'main\.c' || fail "after touching fields.h, make must compile main.c again (it includes fields.h)"
echo "$plan" | grep -q 'stats\.c' && fail "after touching fields.h, stats.c must not be compiled again"
make -s gradecount >/dev/null
echo "test_build: 6 checks passed, 0 failed"
