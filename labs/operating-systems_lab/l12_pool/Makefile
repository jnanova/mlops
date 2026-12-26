# Lab 12: a thread pool, and deadlock. pool.c and pool.h have the steps; deadlock shows a deadlock and its cure;
# poolbench runs the experiments.
SRCS  := pool.c
PROGS := deadlock poolbench
TESTS := test_pool
LIBS  := -pthread
THREADS := 1
include ../common/lab.mk

run: $(PROGS)
	./deadlock || true
	./deadlock ordered
	./poolbench
	python3 plot_pool.py out
