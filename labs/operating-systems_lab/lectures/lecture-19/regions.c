/* regions.c: the lines of /proc/self/maps, with the file names shortened */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void *volatile keep[2];                 /* the blocks are stored here, so that the compiler cannot drop them */

int main(void) {
    void *small = malloc(100), *big = malloc(64 << 20);     /* the heap, and an anonymous mapping */
    keep[0] = small, keep[1] = big;
    FILE *f = fopen("/proc/self/maps", "r");
    char line[512];
    while (fgets(line, sizeof line, f)) {
        unsigned long lo, hi;
        char perm[8], path[400] = "";
        if (sscanf(line, "%lx-%lx %7s %*s %*s %*s %399[^\n]", &lo, &hi, perm, path) < 3)
            continue;
        const char *name = strrchr(path, '/') ? strrchr(path, '/') + 1 : path;
        printf("%012lx-%012lx %s %8lu KiB  %s\n", lo, hi, perm, (hi - lo) >> 10, *name ? name : "(anonymous)");
    }
    fclose(f);
    free(small), free(big);
    return 0;
}
