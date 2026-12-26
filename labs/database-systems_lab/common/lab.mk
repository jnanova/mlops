# lab.mk: the make rules shared by every lab folder. A lab's Makefile sets
#     MODS  := the modules of the lab: module m has its tests in test_m.py
#     RUNS  := the scripts that show the lab's results (they print, and save figures in out/)   (may be empty)
#     NEEDS := the schemas the lab uses: release, food, shop, vector (see ../common/db.py)
#     MORE_CLEAN := other files that make clean removes                                         (may be empty)
# and then includes this file. The targets:
#     make test    run the tests of every module         make run     run the scripts of RUNS
#     make check   test, then run                          make clean   remove out/ and what Python has cached
#     make sql F=FILE.sql   run a file of SQL with psql    make sql Q="SELECT ..."   run one statement
#     make psql    an interactive psql on your database    make status / make stop   the server
# Every target first starts your server if it is not running (../common/db.py start).
PY ?= python3
DB := $(PY) ../common/db.py
.PHONY: all test run check clean sql psql status stop
all: test

test:
	@$(DB) start $(NEEDS)
	@st=0; for m in $(MODS); do $(PY) test_$$m.py || st=1; done; exit $$st

run:
	@$(DB) start $(NEEDS)
	@mkdir -p out
	@for s in $(RUNS); do $(PY) $$s || exit 1; done

check: test run

sql:
	@$(DB) start $(NEEDS)
	@$(DB) psql -q $(if $(F),-f $(F),-c "$(Q)")

psql:
	@$(DB) start $(NEEDS)
	@$(DB) psql

status:
	@$(DB) status

stop:
	@$(DB) stop

clean:
	@rm -rf out __pycache__ $(MORE_CLEAN)
