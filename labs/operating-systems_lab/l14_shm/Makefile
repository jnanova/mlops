# Lab 14: shared memory, and a data loader made of processes. shm.c has the steps; loader trains the model with
# worker processes; ringbench compares a pipe with the shared ring.
SRCS  := shm.c
PROGS := loader ringbench
TESTS := test_shm
LIBS  := -pthread
DATA_NEEDED := 1
include ../common/lab.mk

run: $(PROGS) $(DATA)/products.csv
	@mkdir -p out
	./loader 3 out/loss.csv
	./ringbench
	python3 plot_shm.py out
