/* where.c: where things live in the address space of a process (given; it calls region_of, step 7.2).
 *     ./where          prints the address of eight kinds of things and the region of /proc/self/maps that holds it */
#include "vm.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int initialised = 401;                  /* a global with a value: in the data segment */
int zeroed;                             /* a global without one: in the bss */
static const char message[] = "hello";  /* read-only data */

static void show(const char *what, const void *addr) {
    struct region r;
    if (region_of(addr, &r) == 1) {
        const char *base = strrchr(r.path, '/');
        printf("%-28s %14p  %s  %s\n", what, addr, r.perms,
               r.path[0] == '\0' ? "(anonymous memory)" : base ? base + 1 : r.path);
    } else
        printf("%-28s %14p  (in no region)\n", what, addr);
}

int main(void) {
    int local = 0;
    char *small = malloc(100), *big = malloc(64 << 20);
    printf("%-28s %14s  %s  %s\n", "what", "address", "perm", "region");
    show("main (code)", (void *)main);
    show("printf (code of libc)", (void *)printf);
    show("a string constant", message);
    show("a global with a value", &initialised);
    show("a global without one", &zeroed);
    show("malloc(100)", small);
    show("malloc(64 MiB)", big);
    show("a local variable", &local);
    show("address 0 (NULL)", NULL);
    free(small);
    free(big);
    return 0;
}
