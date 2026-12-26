# Lab 14: the network of distributed training. coll.c has the steps; coll_util.c, arbench, dptrain and fabric.sh
# are given.
SRCS  := coll.c coll_util.c
PROGS := arbench dptrain
TESTS := test_coll
include ../common/lab.mk

# The experiment: run.sh (with sudo) joins four ranks, each a network namespace, through a switch (a Linux bridge),
# every link 100 Mbit/s each way; then it times the two all-reduces, and trains on the products with 4 ranks.
run: all
	@mkdir -p out
	@sudo sh run.sh
