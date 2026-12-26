# lab.mk: the make rules shared by every session folder of the lab. A session's Makefile sets
#     MODS  := the modules of the session: module m has m.py and its tests test_m.py
#     RUNS  := the scripts that show the session's results (they print, and save figures in out/)  (may be empty)
#     MORE_CLEAN := other files that make clean removes                                            (may be empty)
# and then includes this file. The targets:
#     make test     run the tests of every module     make run     run the scripts of RUNS
#     make check    test, then run                       make clean   remove out/ and what Python has cached
PY ?= python3
.PHONY: all test run check clean
all: test

test:
	@st=0; for m in $(MODS); do $(PY) test_$$m.py || st=1; done; exit $$st

run:
	@mkdir -p out
	@for s in $(RUNS); do $(PY) $$s || exit 1; done

check: test run

clean:
	@rm -rf out __pycache__ $(MORE_CLEAN)
