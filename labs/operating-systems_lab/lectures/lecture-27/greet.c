/* greet.c: a small shared library */
#include <stdio.h>

static int calls = 0;                   /* the library's own data: each process gets its own copy */

void greet(const char *name) {
    printf("hello, %s (call %d of this library in this process)\n", name, ++calls);
}

int greet_calls(void) { return calls; }
