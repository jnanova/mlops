/* ringbench.c: batches from a child to its parent, through a pipe and through the shared ring (given).
 * Writes out/ringbench.csv. */
#include "shm.h"
#include "labutil.h"
#include <stdio.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

#define N 200000

int main(void) {
    mkdir("out", 0755);
    FILE *f = fopen("out/ringbench.csv", "w");
    if (f == NULL)
        die("ringbench: out/ringbench.csv");
    fprintf(f, "how,cap,mb_per_s\n");
    struct batch b = {.n = BATCH};
    double mb = (double)N * sizeof b / 1e6;
    int p[2];
    if (pipe(p) < 0)
        die("pipe");
    double t0 = now_sec();
    if (fork() == 0) {
        close(p[0]);
        for (int i = 0; i < N; i++)
            io_write_all(p[1], &b, sizeof b);
        _exit(0);
    }
    close(p[1]);
    for (int i = 0; i < N; i++)
        io_read_full(p[0], &b, sizeof b);
    wait(NULL);
    double t = now_sec() - t0;
    printf("%d batches of %zu bytes (%.0f MB):\n  %-24s %7.1f MB/s\n", N, sizeof b, mb, "a pipe:", mb / t);
    fprintf(f, "pipe,0,%.3f\n", mb / t);
    for (int cap = 1; cap <= 64; cap *= 4) {
        struct ring *r = ring_create(cap);
        t0 = now_sec();
        if (fork() == 0) {
            for (int i = 0; i < N; i++)
                ring_put(r, &b);
            _exit(0);
        }
        for (int i = 0; i < N; i++)
            ring_get(r, &b);
        wait(NULL);
        t = now_sec() - t0;
        char what[32];
        snprintf(what, sizeof what, "the ring, %d slot%s:", cap, cap > 1 ? "s" : "");
        printf("  %-24s %7.1f MB/s\n", what, mb / t);
        fprintf(f, "ring,%d,%.3f\n", cap, mb / t);
        ring_destroy(r);
    }
    fclose(f);
    return 0;
}
