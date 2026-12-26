# Lab 3: a product-lookup server over TCP. tcp.c has the steps; answer.c, lookupsrv and loadgen are given.
SRCS    := tcp.c answer.c
PROGS   := lookupsrv loadgen
TESTS   := test_tcp
LIBS    := -pthread
THREADS := 1
include ../common/lab.mk

# The experiment, on the loopback interface (no sudo needed): each design of the server with 1, 8 and 64 clients,
# each client sending 2,000 requests (iterative: 200, since its clients wait for one another).
run: all
	@for d in iterative threads epoll; do \
	    ./lookupsrv 7000 $$d & pid=$$!; sleep 0.3; echo "== $$d"; \
	    for c in 1 8 64; do r=2000; [ $$d = iterative ] && r=200; ./loadgen 127.0.0.1 7000 $$c $$r; done; \
	    kill $$pid; wait $$pid 2>/dev/null; done; true
