# Session 19: quickselect, percentiles without sorting, and (an extension) the median of medians
MODS    := qselect mom
BENCHES := qselect mom
EXTRA   := ../s14_heap/heap.c
include ../common/lab.mk
CFLAGS   += -I../s14_heap
SANFLAGS += -I../s14_heap
bench_mom: EXTRA += qselect.c                # bench_mom also links quickselect, to compare the two
bench_mom: qselect.c
