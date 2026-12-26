# Lab 4: an HTTP/1.1 server. http.c has the steps; http_util.c and httpd are given; www holds the files it serves.
SRCS    := http.c http_util.c
PROGS   := httpd
TESTS   := test_http
LIBS    := -pthread
THREADS := 1
include ../common/lab.mk

# The experiment, on the loopback interface (no sudo needed): run.sh starts the server on port 8080 and asks it with
# curl for two files on one connection, for a file it already has (304), for a product as JSON, for a file outside
# www (403) and for a stream of tokens; then it types a request by hand.
run: all
	@sh run.sh
