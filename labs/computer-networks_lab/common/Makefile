# The common folder: make builds linkem, the link emulator (net2.sh builds it when it is missing).
CC     := gcc
CFLAGS := -std=c11 -O2 -g -Wall -Wextra -Werror -D_GNU_SOURCE
linkem: linkem.c
	$(CC) $(CFLAGS) -o $@ $< -lm
clean:
	rm -f linkem
