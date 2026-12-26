# Lab 7: the address space. where shows where things live; faults counts page faults; cow shows copy-on-write;
# mapsum reads the products through mmap.
SRCS  := vm.c
PROGS := where faults cow mapsum
TESTS := test_vm
DATA_NEEDED := 1
include ../common/lab.mk

run: $(PROGS) $(DATA)/products.csv
	@mkdir -p out
	./where
	./faults out/faults.csv
	python3 plot_faults.py out/faults.csv out/faults.png
	./cow
	./mapsum $(DATA)/products.bin
