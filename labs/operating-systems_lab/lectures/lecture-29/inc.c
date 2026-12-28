/* inc.c: one addition to a shared counter, plain and atomic (compiled to assembly, not run) */
#include <stdatomic.h>

long counter;
atomic_long acounter;

void add_plain(void) {
    counter++;
}

void add_atomic(void) {
    atomic_fetch_add(&acounter, 1);
}
