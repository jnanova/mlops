# Lab 7: reliable transfer over UDP. rdt.c has the steps; rdt_util.c, the channel (channel.c, chan) and the
# programs rdtsend and rdtrecv are given.
SRCS       := rdt.c rdt_util.c channel.c
PROGS      := chan rdtsend rdtrecv
TESTS      := test_rdt
MORE_CLEAN := received.bin
include ../common/lab.mk

# The experiment, on the loopback interface (no sudo needed): run.sh sends ../data/products.bin (678,400 bytes)
# through the channel, at 10 Mbit/s with 5 ms each way, with windows of 1 to 64 packets; then again with 2% lost.
run: all
	@sh run.sh
