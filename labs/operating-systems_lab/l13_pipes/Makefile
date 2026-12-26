# Lab 13: pipes. pipes.c has the steps; gradecount_par counts the grades with K processes; pipebw measures a pipe.
SRCS  := pipes.c
PROGS := gradecount_par pipebw
TESTS := test_pipes
DATA_NEEDED := 1
include ../common/lab.mk

run: $(PROGS) $(DATA)/products.csv
	@mkdir -p out
	./gradecount_par 1
	./gradecount_par 4
	@echo "the shell's way, cut | sort | uniq -c, takes field 12 of every line, quoted commas or not:"
	cut -d, -f12 $(DATA)/products.csv | sort | uniq -c | sort -rn | head -8
	./pipebw
	python3 plot_pipes.py out/pipebw.csv out/pipebw.png
