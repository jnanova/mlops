# Lab 10: threads. thr.c has the steps; race shows a data race (make tsan_race for ThreadSanitizer's report);
# knnbench measures the speed-up of k-nearest neighbours on threads and the cost of the counters.
SRCS  := thr.c
PROGS := race knnbench
TESTS := test_threads
LIBS  := -pthread
THREADS := 1
DATA_NEEDED := 1
MORE_CLEAN := tsan_race
include ../common/lab.mk

run: $(PROGS) $(DATA)/products.csv
	./race
	./knnbench
	python3 plot_speedup.py out/speedup.csv out/speedup.png
