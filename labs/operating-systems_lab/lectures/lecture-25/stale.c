/* stale.c: a pointer used after its block was freed and a block of the same size was allocated */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    char *a = malloc(64);
    strcpy(a, "old data");
    free(a);
    char *b = malloc(64);               /* the same size: the allocator may give back the same block */
    strcpy(b, "new data");
    printf("a reads \"%s\"; b is %s a\n", a, a == b ? "the same block as" : "a different block from");
    free(b);
    return 0;
}
