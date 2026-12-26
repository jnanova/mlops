/* cow.c: copy-on-write after fork (given; it calls cow_faults, step 7.4).
 *     ./cow     a parent fills 64 MiB; a child reads it all, then another child writes it all */
#include "vm.h"
#include <stdio.h>

int main(void) {
    size_t bytes = 64 << 20;
    int seen;
    long r = cow_faults(bytes, 0, &seen);
    printf("a child READS  %zu pages of its parent's memory: %6ld page faults\n", bytes / 4096, r);
    long w = cow_faults(bytes, 1, &seen);
    printf("a child WRITES %zu pages of its parent's memory: %6ld page faults (each page copied)\n",
           bytes / 4096, w);
    printf("the parent's first byte afterwards: %d (the child wrote 42 into its own copy)\n", seen);
    return 0;
}
