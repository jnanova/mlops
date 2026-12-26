# Makefile of the licence study: "make" rebuilds every result from the raw texts in data/raw.
RAW   ?= data/raw
TEXTS := $(wildcard $(RAW)/*.txt)

.PHONY: all

all: results/counts.csv

results/frequencies.csv: src/frequencies.sh $(TEXTS)
	mkdir -p results
	bash src/frequencies.sh $(RAW) > $@

results/counts.csv: src/counts.sh results/frequencies.csv
	bash src/counts.sh results/frequencies.csv > $@
