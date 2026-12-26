/* allocs.c: exactly 1000 calls to malloc and 1000 to free, and no stdio (given; the test of step 9.6 runs it
 * with LD_PRELOAD=./libmcount.so). */
#include <stdlib.h>
#include <unistd.h>

int main(void) {
    static void *p[1000];
    for (int i = 0; i < 1000; i++)
        p[i] = malloc((size_t)(16 + i));
    for (int i = 0; i < 1000; i++)
        free(p[i]);
    return write(1, "allocs: done\n", 13) == 13 ? 0 : 1;
}
