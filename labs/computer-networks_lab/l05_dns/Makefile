# Lab 5: a DNS resolver. dns.c has the steps; dns_util.c, resolve, dnsq and the server dnsd.py are given.
SRCS  := dns.c dns_util.c
PROGS := resolve dnsq
TESTS := test_dns
include ../common/lab.mk

# The experiment, on the loopback interface (no sudo needed): run.sh starts the three servers of the lab, the root
# (127.0.0.11), test. (127.0.0.12) and food.test (127.0.0.13), all on port 5300; asks two of them with dnsq, showing
# the bytes; then resolves a list of names with resolve, which starts at the root and keeps a cache.
run: all
	@sh run.sh
