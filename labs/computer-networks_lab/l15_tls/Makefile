# Lab 15: TLS 1.3. tls.c has the steps; tls_util.c, tlsd, tlsget, mkcerts.sh and firewall.nft are given.
SRCS  := tls.c tls_util.c
PROGS := tlsd tlsget
TESTS := test_tls
LIBS  := -lssl -lcrypto
include ../common/lab.mk

# The keys and certificates of mkcerts.sh, in out/certs (make clean removes them; the next make makes new ones).
all test asan valgrind: out/certs/ca.crt
out/certs/ca.crt: mkcerts.sh
	@sh mkcerts.sh out/certs > /dev/null && echo "  CERTS    out/certs"

# The experiment: run.sh (with sudo) runs tlsd on h2 and tlsget on h1, over a link with a round trip of 40 ms:
# full and resumed handshakes timed, what tcpdump can read of a handshake, mutual TLS, and a firewall on h2.
run: all linkem
	@sudo sh run.sh
