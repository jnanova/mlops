/* spacing.c: how far apart consecutive blocks are, and how much of each can be used */
#include <malloc.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    size_t sizes[] = {1, 8, 24, 25, 40, 100, 1000};
    printf("%6s %12s %10s %8s\n", "asked", "usable size", "spacing", "aligned");
    for (int i = 0; i < 7; i++) {
        char *a = malloc(sizes[i]), *b = malloc(sizes[i]);
        printf("%6zu %12zu %10td %8s\n", sizes[i], malloc_usable_size(a), b - a,
               (uintptr_t)a % 16 == 0 ? "yes" : "no");
        free(b);
        free(a);
    }
    return 0;
}
