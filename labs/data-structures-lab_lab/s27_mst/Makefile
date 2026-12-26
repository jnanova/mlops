# Session 27: minimum spanning trees: Kruskal's algorithm with the disjoint sets of Session 16 and Prim's algorithm
# with the heap of Session 14, on the graphs of Session 25; and (an extension) the Floyd-Warshall algorithm
MODS    := mst floyd
BENCHES := mst floyd
EXTRA   := ../s14_heap/heap.c ../s16_dsu/dsu.c ../s25_graph/graph.c
include ../common/lab.mk
CFLAGS   += -I../s14_heap -I../s16_dsu -I../s25_graph -I../s26_paths
SANFLAGS += -I../s14_heap -I../s16_dsu -I../s25_graph -I../s26_paths
bench_mst bench_floyd: EXTRA += ../s26_paths/paths.c    # both benchmarks compare with Dijkstra's algorithm
bench_mst bench_floyd: ../s26_paths/paths.c
