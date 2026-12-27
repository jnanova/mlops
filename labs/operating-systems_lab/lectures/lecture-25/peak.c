/* peak.c: resident size now, and the peak so far, around a temporary buffer of 512 MiB */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>

static void show(const char *when) {
    char line[128];
    long rss = 0, hwm = 0;
    FILE *f = fopen("/proc/self/status", "r");
    while (fgets(line, sizeof line, f)) {
        sscanf(line, "VmRSS: %ld", &rss);
        sscanf(line, "VmHWM: %ld", &hwm);
    }
    fclose(f);
    struct rusage u;
    getrusage(RUSAGE_SELF, &u);
    printf("%-26s resident %4ld MiB, peak %4ld MiB (ru_maxrss %4ld MiB)\n", when, rss >> 10, hwm >> 10,
           u.ru_maxrss >> 10);
}

char *volatile keep;

int main(void) {
    show("at the start");
    char *p = malloc(512UL << 20);
    keep = p;
    memset(p, 1, 512UL << 20);
    show("with 512 MiB in use");
    free(p);
    show("after free");
    return 0;
}
