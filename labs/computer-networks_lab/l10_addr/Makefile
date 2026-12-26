# Lab 10: addresses and forwarding. lpm.c has the steps; lpm_util.c, lpmbench, router.sh and nat.nft are given.
SRCS  := lpm.c lpm_util.c
PROGS := lpmbench
TESTS := test_lpm
include ../common/lab.mk

# The experiment: lpmbench times the trie against a linear search on a table of 100,000 routes (no sudo needed);
# then run.sh (with sudo) builds a router between two networks out of network namespaces, sends pings through it,
# turns forwarding on, and puts a NAT in front of the inside network.
run: all
	./lpmbench 100000 1000000
	@mkdir -p out
	@sudo sh run.sh
