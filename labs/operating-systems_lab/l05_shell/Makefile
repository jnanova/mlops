# Lab 5: a small shell. shell.c has the parts; msh.c is the loop that reads and runs command lines.
SRCS  := shell.c
PROGS := msh
TESTS := test_shell
include ../common/lab.mk

run: msh
	printf 'echo the shell works > out.txt\ncat < out.txt\nls -l out.txt\nsleep 0.2 &\necho after the background job\nexit\n' | ./msh
	@rm -f out.txt
