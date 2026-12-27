/* frag.c: free every other block, then ask for blocks twice as large */
#include <malloc.h>
#include <stdio.h>
#include <stdlib.h>

static void show(const char *when) {
    struct mallinfo2 m = mallinfo2();   /* arena: heap size; fordblks: free bytes inside it */
    printf("%-38s heap %5zu KiB, free in it %5zu KiB\n", when, m.arena >> 10, m.fordblks >> 10);
}

int main(void) {
    enum { N = 1000 };
    static char *small[N], *large[N / 2];
    show("at the start");
    for (int i = 0; i < N; i++)
        small[i] = malloc(1000);
    show("1000 blocks of 1000 bytes");
    for (int i = 0; i < N; i += 2)
        free(small[i]);                 /* every other one: 500 holes of about 1 KiB */
    show("every other one freed");
    for (int i = 0; i < N / 2; i++)
        large[i] = malloc(2000);        /* none fits in a hole */
    show("500 blocks of 2000 bytes");
    for (int i = 1; i < N; i += 2)
        free(small[i]);
    for (int i = 0; i < N / 2; i++)
        free(large[i]);
    show("all freed");
    return 0;
}
