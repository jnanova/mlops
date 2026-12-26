# lab.mk: the make rules shared by the lab folders of Computer Networks (every lab).
# A lab's Makefile sets
#     SRCS    := the lab's own .c files that have no main (the modules with the steps)
#     PROGS   := the lab's programs: program p is built from p.c, $(SRCS) and the common files
#     TESTS   := the test programs, run in this order: test_x is built from test_x.c, $(SRCS) and the common files
#     LIBS    := extra libraries, for example -pthread or -lssl -lcrypto                            (may be empty)
#     THREADS := 1 if the lab uses threads: then make tsan runs the tests under ThreadSanitizer       (may be empty)
# and then includes this file. It may also add a rule "run:" with the lab's experiment (most need sudo, since they
# build hosts out of network namespaces). The targets:
#     make          build the programs and the tests          make test      build and run the tests (no sudo needed)
#     make asan     the tests with AddressSanitizer and UndefinedBehaviorSanitizer
#     make valgrind the tests under Valgrind's memcheck      make tsan      the tests with ThreadSanitizer
#     make check    test, asan (and tsan if THREADS)         make clean     remove what make has built
#     make data     check the files of ../data against their checksums
# make prints one short line for each program it builds; make V=1 prints the full compiler commands.
CC       := gcc
COMMON   := ../common
DATA     := ../data
WARN     := -Wall -Wextra -Werror
CFLAGS   := -std=c11 -O2 -g $(WARN) -D_GNU_SOURCE -I$(COMMON)
SANFLAGS := -std=c11 -O1 -g $(WARN) -D_GNU_SOURCE -I$(COMMON) -fsanitize=address,undefined \
            -fno-omit-frame-pointer -fno-sanitize-recover=all
TSANFLAGS := -std=c11 -O1 -g $(WARN) -D_GNU_SOURCE -I$(COMMON) -fsanitize=thread
LDLIBS   := -lm $(LIBS)
CSRC     := $(COMMON)/labutil.c $(COMMON)/netutil.c $(COMMON)/products.c
HDRS     := $(wildcard *.h) $(wildcard $(COMMON)/*.h)
ifeq ($(V),1)
  Q :=
else
  Q := @
endif

ATESTS := $(TESTS:%=asan_%)
TTESTS := $(TESTS:%=tsan_%)

.PHONY: all test asan valgrind tsan check clean data run linkem
all: $(PROGS) $(TESTS)

$(PROGS) $(TESTS): %: %.c $(SRCS) $(CSRC) $(HDRS)
	@$(if $(Q),echo "  CC       $@")
	$(Q)$(CC) $(CFLAGS) -o $@ $< $(SRCS) $(CSRC) $(LDLIBS)

asan_%: %.c $(SRCS) $(CSRC) $(HDRS)
	@$(if $(Q),echo "  CC+ASAN  $@")
	$(Q)$(CC) $(SANFLAGS) -o $@ $< $(SRCS) $(CSRC) $(LDLIBS)

tsan_%: %.c $(SRCS) $(CSRC) $(HDRS)
	@$(if $(Q),echo "  CC+TSAN  $@")
	$(Q)$(CC) $(TSANFLAGS) -o $@ $< $(SRCS) $(CSRC) $(LDLIBS)

test: $(TESTS) $(PROGS)
	@for t in $(TESTS); do ./$$t || exit 1; done

asan: $(ATESTS) $(PROGS)
	@for t in $(ATESTS); do ./$$t || exit 1; done

valgrind: $(TESTS) $(PROGS)
	@for t in $(TESTS); do valgrind -q --leak-check=full --error-exitcode=1 ./$$t || exit 1; done

tsan: $(TTESTS) $(PROGS)
	@for t in $(TTESTS); do TSAN_OPTIONS=halt_on_error=1 ./$$t || exit 1; done

ifeq ($(THREADS),1)
check: test asan tsan
else
check: test asan
endif

data:
	$(Q)cd $(DATA) && sha256sum -c --quiet SHA256SUMS && echo "  CHECKED  data: products_r1.csv.gz, products.bin, products.names"

linkem: $(COMMON)/linkem

$(COMMON)/linkem: $(COMMON)/linkem.c
	@$(if $(Q),echo "  CC       linkem")
	$(Q)$(CC) $(CFLAGS) -o $@ $< -lm

clean:
	$(Q)rm -f $(PROGS) $(TESTS) $(ATESTS) $(TTESTS) $(MORE_CLEAN) core core.* *.o *.so
	$(Q)rm -rf out
