# Session 28: where the time goes: profiling with callgrind and cProfile, and Kruskal's algorithm with counting sort
MODS       := fast
BENCHES    := fast
EXTRA      := ../s14_heap/heap.c ../s16_dsu/dsu.c ../s18_lsort/lsort.c ../s25_graph/graph.c ../s27_mst/mst.c
MORE_CLEAN := prof_mst callgrind.out callgrind.out.*
include ../common/lab.mk
INC      := -I../s14_heap -I../s16_dsu -I../s18_lsort -I../s25_graph -I../s27_mst
CFLAGS   += $(INC)
SANFLAGS += $(INC)

# make profile: Kruskal's algorithm (with qsort) and Prim's algorithm under callgrind, and the functions that cost
# most; make profile-fast: the same with Kruskal's algorithm on counting sort. make pyprofile and make
# pyprofile-fast do the same in Python with cProfile (the fast run also uses Prim's algorithm with heapq).
.PHONY: profile profile-fast pyprofile pyprofile-fast
prof_mst: prof_mst.c fast.c $(EXTRA) $(LIBC) $(HDRS)
	@$(if $(Q),echo "  CC       $@")
	$(Q)$(CC) $(CFLAGS) -o $@ prof_mst.c fast.c $(EXTRA) $(LIBC) $(LDLIBS)

profile: prof_mst
	$(Q)valgrind --tool=callgrind --callgrind-out-file=callgrind.out ./prof_mst qsort 2>/dev/null
	$(Q)$(PY) top_calls.py callgrind.out

profile-fast: prof_mst
	$(Q)valgrind --tool=callgrind --callgrind-out-file=callgrind.out ./prof_mst counting 2>/dev/null
	$(Q)$(PY) top_calls.py callgrind.out

pyprofile:
	$(Q)$(PY) prof_mst.py

pyprofile-fast:
	$(Q)$(PY) prof_mst.py fast
