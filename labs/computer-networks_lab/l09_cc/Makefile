# Lab 9: congestion control and queues. cc.c has the steps; cc_util.c and the programs aimd, codeltrace, echod,
# pinger, flood and jainidx, and plot9.py, are given.
SRCS    := cc.c cc_util.c
PROGS   := aimd codeltrace echod pinger flood jainidx
TESTS   := test_cc
LIBS    := -pthread
include ../common/lab.mk

# The experiment (needs sudo for the parts with a link: hosts h1 and h2 as network namespaces, joined by linkem).
# run.sh runs the rules of 9.2 and the CoDel of 9.3 in simulation; then measures the delay a big queue adds under
# load, with and without CoDel in the link; then lets two TCP flows share a link; plot9.py draws the results.
run: all linkem
	@mkdir -p out
	@sudo sh run.sh
	@python3 plot9.py || true
