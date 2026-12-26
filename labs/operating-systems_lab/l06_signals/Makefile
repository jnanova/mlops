# Lab 6: signals. sig.c has the steps; trainer can be stopped and resumed; timeout_run runs a program with a
# time limit; stubborn ignores SIGTERM; nqueue shows which signals queue.
SRCS  := sig.c
PROGS := trainer timeout_run stubborn nqueue
TESTS := test_sig
include ../common/lab.mk

run: $(PROGS)
	@mkdir -p out
	@rm -f out/ckpt.bin
	./trainer out/ckpt.bin 50 & sleep 0.4; kill -INT $$!; wait $$! || true
	./trainer out/ckpt.bin 50
	./timeout_run 0.3 0.5 sleep 5 || true
	./timeout_run 0.3 0.5 ./stubborn --polite || true
	./timeout_run 0.3 0.5 ./stubborn || true
	./nqueue
