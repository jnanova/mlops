# Lab 2: files with system calls. fcopy copies a file with read and write; ftail prints the last lines of a file;
# bench_copy times the copy for buffer sizes from 1 byte to 1 MiB.
SRCS  := fileio.c
PROGS := fcopy ftail bench_copy
TESTS := test_fileio
DATA_NEEDED := 1
MORE_CLEAN := copy.csv
include ../common/lab.mk

run: $(PROGS) $(DATA)/products.csv
	@mkdir -p out
	./fcopy $(DATA)/products.csv out/copy.csv
	cmp $(DATA)/products.csv out/copy.csv && echo "the copy is the same, byte for byte"
	./ftail -n 3 $(DATA)/products.csv | cut -c 1-60
	./bench_copy $(DATA)/products.csv out/copy_times.csv
	python3 plot_copy.py out/copy_times.csv out/copy_times.png
