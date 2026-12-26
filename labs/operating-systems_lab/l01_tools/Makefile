# Lab 1: the program gradecount, in three source files, built with make.
#     make            build gradecount and its two test programs
#     make test       run the tests: the fields, the statistics, the rules of this Makefile, and a bad input file
#     make run        count the products of the table by Nutri-Score grade
#     make valgrind   run gradecount on the table under Valgrind's memcheck
#     make asan       build gradecount with AddressSanitizer and UndefinedBehaviorSanitizer and run it on the table
#     make check      make test and make asan
#     make data       unpack the products table in ../data and check it
#     make clean      remove what make has built
CC      := gcc
CFLAGS  := -std=c11 -O2 -g -Wall -Wextra -Werror -D_GNU_SOURCE
OBJS    := main.o fields.o stats.o
DEPS    := $(OBJS:.o=.d) test_fields.d test_stats.d
DATA    := ../data
TABLE   := $(DATA)/products.csv

.PHONY: all test run valgrind asan check data clean
all: gradecount test_fields test_stats

# TODO 1.1: Link gradecount from its objects; a pattern rule that makes each object with -MMD -MP; include the .d files
gradecount:
	@echo "TODO 1.1 in Makefile: this step is not written yet" >&2; exit 3

test_fields: test_fields.o fields.o
	$(CC) $(CFLAGS) -o $@ $^

test_stats: test_stats.o stats.o
	$(CC) $(CFLAGS) -o $@ $^

test: $(TABLE)
	@sh test_build.sh
	@$(MAKE) -s test_fields test_stats
	@./test_fields
	@./test_stats count
	@sh test_bad.sh
	@./test_stats leak

run: gradecount $(TABLE)
	@./gradecount $(TABLE)

valgrind: gradecount $(TABLE)
	valgrind --leak-check=full --error-exitcode=1 ./gradecount $(TABLE)

asan: $(TABLE)
	$(CC) $(CFLAGS) -O1 -fsanitize=address,undefined -fno-omit-frame-pointer -o gradecount_asan main.c fields.c stats.c
	./gradecount_asan $(TABLE) > /dev/null && echo "gradecount_asan: no errors and no leaks"

check: test asan

data: $(TABLE)

$(TABLE): $(DATA)/products_r1.csv.gz
	@echo "  GUNZIP   products_r1.csv.gz"
	@gunzip -c $< > $@.tmp && mv $@.tmp $@
	@cd $(DATA) && sha256sum -c --quiet SHA256SUMS && echo "  CHECKED  data: products.csv, products.bin, products.names"

clean:
	rm -f gradecount gradecount_asan test_fields test_stats *.o *.d core core.*
