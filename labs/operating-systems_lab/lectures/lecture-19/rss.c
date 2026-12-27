/* rss.c: virtual and resident size, after malloc of 1 GiB, after touching 256 MiB of it, after free */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void sizes(const char *when) {
    char line[128];
    long vm = 0, rss = 0;
    FILE *f = fopen("/proc/self/status", "r");
    while (fgets(line, sizeof line, f)) {
        sscanf(line, "VmSize: %ld", &vm);
        sscanf(line, "VmRSS: %ld", &rss);
    }
    fclose(f);
    printf("%-28s virtual %5ld MiB   resident %5ld MiB\n", when, vm >> 10, rss >> 10);
}

char *volatile keep;                    /* the block is stored here, so that the compiler cannot drop it */

int main(void) {
    sizes("at the start");
    char *p = malloc(1UL << 30);
    keep = p;
    sizes("after malloc(1 GiB)");
    memset(p, 1, 256UL << 20);
    sizes("after touching 256 MiB");
    free(p);
    sizes("after free");
    return 0;
}
