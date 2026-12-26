# Lab 13: the link layer. link.c has the steps; link_util.c, crcdemo, swd, arpq and lan.sh are given.
SRCS  := link.c link_util.c
PROGS := crcdemo swd arpq
TESTS := test_link
include ../common/lab.mk

# The experiment: crcdemo measures the two CRCs and the errors the FCS catches (no sudo needed); then run.sh (with
# sudo) builds a switched LAN of four hosts out of network namespaces, with swd as the switch, and watches it learn,
# keep two VLANs apart, and forget.
run: all
	./crcdemo
	@mkdir -p out
	@sudo sh run.sh
