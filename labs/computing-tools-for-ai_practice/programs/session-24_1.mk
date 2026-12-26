# Makefile for the stats program (first version)

stats: main.o stats.o
	gcc -o stats main.o stats.o -lm

main.o: main.c stats.h
	gcc -Wall -c main.c

stats.o: stats.c stats.h
	gcc -Wall -c stats.c
