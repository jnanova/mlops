# Lab 3: binary records, directories and atomic saves. csv2bin converts the products table to records; getrec reads
# one record by its number; layout prints the layout of the structures; dirsize adds up the files under a folder.
SRCS  := records.c
PROGS := csv2bin getrec layout dirsize
TESTS := test_records
DATA_NEEDED := 1
include ../common/lab.mk

run: $(PROGS) $(DATA)/products.csv
	@mkdir -p out
	./csv2bin $(DATA)/products.csv out/products.bin out/products.names
	cmp out/products.bin $(DATA)/products.bin && cmp out/products.names $(DATA)/products.names && echo "the same as data/products.bin and data/products.names"
	./getrec out/products.bin out/products.names 324
	./layout
	./dirsize ..
