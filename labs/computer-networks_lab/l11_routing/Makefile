# Lab 11: routing algorithms. route.c has the steps; route_util.c, paths, dvsim, lsflood and the topologies in topo/
# are given.
SRCS  := route.c route_util.c
PROGS := paths dvsim lsflood
TESTS := test_route
include ../common/lab.mk

# The experiment (no sudo needed): the forwarding table of Bengaluru; flooding the LSAs of the 16 cities, before and
# after a link fails; then a distance-vector protocol on three routers in a line when a link fails, without and with
# poisoned reverse, and on the 16 cities, counting hops as RIP does.
run: all
	./paths topo/india.topo Bengaluru
	./lsflood topo/india.topo -f Pune:Bengaluru
	./dvsim topo/chain.topo C -f B:C
	./dvsim topo/chain.topo C -f B:C -p
	./dvsim topo/india.topo Kochi -f Bengaluru:Kochi -p -h
