# Lab 6: calls that fail. calls.c has the steps; tail.c (the server), tailsrv and caller are given.
SRCS    := calls.c tail.c
PROGS   := tailsrv caller
TESTS   := test_calls
LIBS    := -pthread
THREADS := 1
include ../common/lab.mk

# The experiment, on the loopback interface (no sudo needed): run.sh starts two servers whose replies are mostly
# fast and sometimes slow, and calls them 2000 times, 8 calls at a time, in each of the four ways of caller.
run: all
	@sh run.sh
