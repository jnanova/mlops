# Lab 12: packets taken apart. pcap.c and pkt.c have the steps; pkt_util.c, mkpcap.py, sample.pcap, pktview, flows
# and livecap are given.
SRCS  := pcap.c pkt.c pkt_util.c
PROGS := pktview flows livecap
TESTS := test_pkt
include ../common/lab.mk

# sample.pcap is given; mkpcap.py makes it again if it is changed.
sample.pcap: mkpcap.py
	python3 mkpcap.py sample.pcap

# The experiment: the frames of sample.pcap, one to a line, and its flows (no sudo needed); then run.sh (with sudo)
# captures in h1 with livecap while h1 pings h2, fetches a page from it and sends it a datagram, and compares what
# livecap wrote with what tcpdump reads.
run: all linkem
	./pktview sample.pcap
	./flows sample.pcap
	@mkdir -p out/www
	@sudo sh run.sh
