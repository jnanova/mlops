# Lab 2: UDP. udp.c has the steps; relay, sensor, collect, lookupd and lookup are given.
SRCS  := udp.c
PROGS := relay sensor collect lookupd lookup
TESTS := test_udp
include ../common/lab.mk

# The experiment, on the loopback interface (no sudo needed). The relay on port 6001 loses 10% of the datagrams,
# duplicates 2% and reorders 3%, in each direction; the servers listen on 6000 (collect) and 6002 (lookupd).
run: all
	@./collect 6000 > out_collect.txt & sleep 0.2
	@./relay 6001 127.0.0.1 6000 --loss 10 --dup 2 --reorder 3 --seed 1 2> out_relay.txt & sleep 0.2
	./sensor 127.0.0.1 6001 2000 1000
	@sleep 1.3; cat out_collect.txt; pkill -x relay; sleep 0.2; cat out_relay.txt
	@./lookupd 6002 > /dev/null & sleep 0.2
	@./relay 6003 127.0.0.1 6002 --loss 30 --seed 4 2> out_relay.txt & sleep 0.2
	./lookup 127.0.0.1 6003 8901058000290 8904004400762 7622201149406 8901207025372 8701491372196 0000000000000
	@pkill -x relay; pkill -x lookupd; sleep 0.2; cat out_relay.txt; rm -f out_collect.txt out_relay.txt

MORE_CLEAN := out_collect.txt out_relay.txt
