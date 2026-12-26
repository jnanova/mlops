# Lab 8: TCP observed and tuned. tcpstat.c has the steps; tcpstat_util.c, bulk, nagle and plot8.py are given.
SRCS    := tcpstat.c tcpstat_util.c
PROGS   := bulk nagle
TESTS   := test_tcpstat
LIBS    := -pthread
include ../common/lab.mk

# The experiment (needs sudo: hosts h1 and h2 as network namespaces, joined by linkem): 20 Mbit/s, 20 ms each way
# (a round trip of 40 ms), a queue of 100 frames. run.sh captures a handshake, sends 30 MB with each congestion
# control, then with small receive buffers, and times requests written in two pieces; plot8.py draws the samples.
run: all linkem
	@mkdir -p out
	@sudo sh run.sh
	@python3 plot8.py out/cubic.csv out/reno.csv out/bbr.csv || true
