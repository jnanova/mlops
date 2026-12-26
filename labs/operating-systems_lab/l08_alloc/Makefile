# Lab 8: a heap allocator. alloc.c has the allocator; replay runs a trace of malloc, free and realloc calls with
# our allocator (first fit or best fit) or with the C library's; gentrace.py makes the traces from the products.
SRCS  := alloc.c
PROGS := replay
TESTS := test_alloc
DATA_NEEDED := 1
include ../common/lab.mk

TRACES := names grow random

run: $(PROGS) $(DATA)/products.csv
	@mkdir -p out
	python3 gentrace.py $(DATA)/products.csv out
	@: > out/replay.csv
	@for t in $(TRACES); do for p in first best libc; do \
	    ./replay $$p out/$$t.trace out/heap_$${t}_$$p.csv out/replay.csv || exit 1; done; done
	python3 plot_alloc.py out
