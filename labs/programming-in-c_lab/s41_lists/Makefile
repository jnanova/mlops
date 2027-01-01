CC = gcc
CFLAGS = -std=c11 -Wall -Wextra -g -fsanitize=address,undefined

numbers: numbers.o list.o
	$(CC) $(CFLAGS) $^ -o $@

%.o: %.c list.h
	$(CC) $(CFLAGS) -c $<

.PHONY: clean
clean:
	rm -f *.o numbers
