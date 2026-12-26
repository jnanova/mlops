# lab.mk: the make rules shared by every session folder of the lab. A session's Makefile sets
#     MODS    := the modules of the session: module m has m.c (and m.h), test_m.c, m.py and test_m.py
#     BENCHES := the benchmarks: bench_b.c is linked with b.c; bench_b.py is run with Python   (may be empty)
#     MORE_CLEAN := other files that make clean removes                                        (may be empty)
#     EXTRA   := other .c files to link into every program                                    (may be empty)
# and then includes this file. The targets:
#     make test       build and run the C tests           make pytest     run the Python tests
#     make asan       the C tests with AddressSanitizer and UndefinedBehaviorSanitizer
#     make valgrind   the C tests under valgrind (memory errors and leaks)
#     make bench      the C benchmarks                    make pybench    the Python benchmarks
#     make check      test, asan and pytest               make clean      remove what make has built
# make prints one short line for each program it builds; make V=1 prints the full compiler commands.
CC      := gcc
COMMON  := ../common
CFLAGS  := -std=c11 -O2 -g -Wall -Wextra -Werror -D_POSIX_C_SOURCE=200809L -I$(COMMON)
SANFLAGS := -std=c11 -O1 -g -Wall -Wextra -Werror -fsanitize=address,undefined -fno-omit-frame-pointer \
            -fno-sanitize-recover=all -D_POSIX_C_SOURCE=200809L -I$(COMMON)
LDLIBS  := -lm
PY      ?= python3
ifeq ($(V),1)
  Q :=
else
  Q := @
endif
HDRS    := $(wildcard *.h) $(wildcard $(COMMON)/*.h)
LIBC    := $(COMMON)/labcommon.c

TESTS   := $(MODS:%=test_%)
ATESTS  := $(MODS:%=asan_%)
BENCHX  := $(BENCHES:%=bench_%)

.PHONY: all test asan valgrind pytest bench pybench check clean
all: $(TESTS)

test_%: test_%.c %.c $(EXTRA) $(LIBC) $(HDRS)
	@$(if $(Q),echo "  CC       $@")
	$(Q)$(CC) $(CFLAGS) -o $@ test_$*.c $*.c $(EXTRA) $(LIBC) $(LDLIBS)

asan_%: test_%.c %.c $(EXTRA) $(LIBC) $(HDRS)
	@$(if $(Q),echo "  CC+ASAN  $@")
	$(Q)$(CC) $(SANFLAGS) -o $@ test_$*.c $*.c $(EXTRA) $(LIBC) $(LDLIBS)

bench_%: bench_%.c %.c $(EXTRA) $(LIBC) $(HDRS)
	@$(if $(Q),echo "  CC       $@")
	$(Q)$(CC) $(CFLAGS) -o $@ bench_$*.c $*.c $(EXTRA) $(LIBC) $(LDLIBS)

test: $(TESTS)
	@for t in $(TESTS); do ./$$t || exit 1; done

asan: $(ATESTS)
	@for t in $(ATESTS); do ./$$t || exit 1; done

valgrind: $(TESTS)
	@for t in $(TESTS); do valgrind -q --leak-check=full --error-exitcode=1 ./$$t || exit 1; done

pytest:
	@for m in $(MODS); do $(PY) test_$$m.py || exit 1; done

bench: $(BENCHX)
	@for b in $(BENCHX); do ./$$b || exit 1; done

pybench:
	@for b in $(BENCHES); do $(PY) bench_$$b.py || exit 1; done

check: test asan pytest

clean:
	$(Q)rm -f $(TESTS) $(ATESTS) $(BENCHX) *.o $(MORE_CLEAN)
	$(Q)rm -rf __pycache__
