# Makefile: the same program with variables and a pattern rule.    make   make test   make clean
CC = gcc
CFLAGS = -std=c11 -Wall -Wextra -g
LDLIBS = -lm

# TODO 40.2: the rule for report with $^ and $@, one pattern rule for all .o files, and the line with stats.h
report:
	@echo nothing is built yet

.PHONY: test clean

test: report
	./report ../data/temperatures.txt

clean:
	rm -f *.o report
