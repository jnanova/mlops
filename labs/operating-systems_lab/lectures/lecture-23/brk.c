/* brk.c: how the heap's end moves, and where a large block goes */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(void) {
    char *b0 = sbrk(0);                 /* the end of the heap before any malloc */
    char *a = malloc(100);
    char *b1 = sbrk(0);
    char *big = malloc(1 << 20);        /* 1 MiB: above the threshold of 128 KiB */
    char *b2 = sbrk(0);
    printf("the first malloc(100) moved the break by %td KiB\n", (b1 - b0) >> 10);
    printf("the block of 100 bytes is %td bytes above the old break\n", a - b0);
    printf("malloc(1 MiB) moved the break by %td bytes; the block is %s the heap\n", b2 - b1,
           big > b2 + (1L << 30) || big < b0 ? "far away from" : "inside");
    free(big);
    free(a);
    return 0;
}
