# Makefile for the stats program (second version): variables, a pattern rule and phony targets

CC     = gcc
CFLAGS = -Wall -Wextra -O2
LDLIBS = -lm
OBJS   = main.o stats.o

.PHONY: all test clean

all: stats

stats: $(OBJS)
	$(CC) -o $@ $^ $(LDLIBS)

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

main.o stats.o: stats.h

test: stats
	./stats < numbers.txt | diff - expected_output.txt
	@echo "test passed"

clean:
	rm -f stats $(OBJS)
