# Lab 4: processes. procs.c runs programs as child processes; launch runs a learning-rate sweep with at most K
# jobs at a time; train is the stand-in for a training run; dupbuf shows why a program flushes before fork;
# zombie leaves a zombie for ps to show.
SRCS  := procs.c
PROGS := train launch dupbuf zombie
TESTS := test_procs
include ../common/lab.mk

run: $(PROGS)
	@mkdir -p out
	./launch 1
	./launch 2
	./launch 4
	python3 plot_timeline.py out/timeline_1.csv out/timeline_2.csv out/timeline_4.csv out/timeline.png
	./dupbuf --plain > out/dup_plain.txt; echo "with a plain fork:"; cat out/dup_plain.txt
	./dupbuf > out/dup_fixed.txt; echo "with fork_flushed:"; cat out/dup_fixed.txt
	./zombie & sleep 0.5; ps -o pid,ppid,stat,comm --ppid $$!; wait
