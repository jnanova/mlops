# make NAME builds the program NAME from NAME.c. Then start it with ./NAME
CC := gcc
CFLAGS := -std=c11 -O2 -g -Wall -Wextra -D_GNU_SOURCE -pthread -I../common
LDLIBS := -lm -lssl -lcrypto

%: %.c
	$(CC) $(CFLAGS) -o $@ $< $$(grep -q '^#include "' $< && grep -L '^int main' ../common/*.c) $(LDLIBS)
