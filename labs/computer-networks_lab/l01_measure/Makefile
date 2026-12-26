# Lab 1: measuring a network. measure.c has the steps; serve, fetch and layers are given.
SRCS  := measure.c pcaplite.c
PROGS := serve fetch layers
TESTS := test_measure
include ../common/lab.mk

# The experiment (needs sudo: it builds the hosts h1 and h2 as network namespaces, joined by linkem):
# 10 Mbit/s, 20 ms each way (a round trip of 40 ms), a queue of 100 frames.
run: all linkem
	@sudo ../common/net2.sh up --rate 10 --delay 20 --queue 100
	@mkdir -p out
	sudo ip netns exec h1 ping -c 5 -i 0.3 10.0.0.2
	@sudo ip netns exec h2 ./serve 5001 >/dev/null 2>&1 & sleep 0.3
	@sudo ip netns exec h1 tcpdump -i eth0 -s 128 -w out/fetch.pcap -U tcp port 5001 >/dev/null 2>&1 & sleep 0.5
	sudo ip netns exec h1 ./fetch 10.0.0.2 5001 10 40 10000 100000 1000000 10000000
	@sleep 0.5; sudo pkill -x tcpdump || true; sudo pkill -x serve || true; sleep 0.3
	@sudo ../common/net2.sh down
	./layers out/fetch.pcap 12
