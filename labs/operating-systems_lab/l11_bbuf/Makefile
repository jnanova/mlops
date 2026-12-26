# Lab 11: the bounded buffer. bbuf.c has the steps; bbbench runs the experiments.
SRCS  := bbuf.c
PROGS := bbbench
TESTS := test_bbuf
LIBS  := -pthread
THREADS := 1
DATA_NEEDED := 1
include ../common/lab.mk

run: $(PROGS) $(DATA)/products.csv
	./bbbench
	python3 plot_bbuf.py out
