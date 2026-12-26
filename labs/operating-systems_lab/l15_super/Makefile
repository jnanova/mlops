# Lab 15: a supervisor. super.c has the steps; hbworker is the worker; supervisor runs five workers, each with
# its own trouble, and shuts them down.
SRCS  := super.c
PROGS := hbworker supervisor
TESTS := test_super
include ../common/lab.mk

run: $(PROGS)
	@mkdir -p out
	./supervisor out/events.csv
	python3 plot_super.py out/events.csv out/supervisor.png
