# Lab 9: locality and libraries. locality.c has the steps 9.1 to 9.5; mcount.c (steps 9.6 and 9.7) becomes
# libmcount.so, which counts the malloc and free calls of any program; score_*.c become the libraries that rank
# loads at run time; cachebench runs the timing experiments.
SRCS  := locality.c
PROGS := rank allocs cachebench
TESTS := test_locality
LIBS  := -ldl
DATA_NEEDED := 1
SOS   := libscore_sugar.so libscore_protein.so libmcount.so
include ../common/lab.mk

all test asan valgrind: $(SOS)

lib%.so: %.c $(HDRS)
	@$(if $(Q),echo "  CC -shared $@")
	$(Q)$(CC) $(CFLAGS) -shared -fPIC -o $@ $<

run: $(PROGS) $(SOS) $(DATA)/products.csv
	@mkdir -p out
	./rank ./libscore_sugar.so
	./rank ./libscore_protein.so
	LD_PRELOAD=./libmcount.so ls -l /usr/bin > /dev/null
	LD_PRELOAD=./libmcount.so python3 -c pass
	./cachebench
	python3 plot_locality.py out
