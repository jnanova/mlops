/* poolbench.c: the experiments of Lab 12 (given). Writes out/pool.csv and out/sharing.csv.
 *   1. c = a b for n = 768 on a pool of 1 to 8 threads, tasks of 16 rows.
 *   2. Up to four threads count in their own counters: packed into one cache line, or one line each (struct slot). */
#include "pool.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <sys/stat.h>

int main(void) {
    mkdir("out", 0755);
    FILE *f = fopen("out/pool.csv", "w"), *g = fopen("out/sharing.csv", "w");
    if (f == NULL || g == NULL)
        die("poolbench: out/");
    int n = 768;
    double *a = malloc((size_t)n * n * sizeof *a), *b = malloc((size_t)n * n * sizeof *b),
           *c = malloc((size_t)n * n * sizeof *c);
    for (int i = 0; i < n * n; i++) {
        a[i] = i % 7;
        b[i] = i % 5;
    }
    fprintf(f, "threads,seconds,gflops\n");
    printf("c = a b, n = %d, tasks of 16 rows:\n", n);
    for (int t = 1; t <= 8; t++) {
        struct pool p;
        pool_init(&p, t);
        double best = 1e9;
        for (int rep = 0; rep < 3; rep++) {
            double t0 = now_sec();
            matmul_pool(&p, n, a, b, c, 16);
            double s = now_sec() - t0;
            best = s < best ? s : best;
        }
        pool_destroy(&p);
        printf("  %d threads: %6.1f ms, %5.2f GFLOP/s\n", t, best * 1e3, 2.0 * n * n * n / best / 1e9);
        fprintf(f, "%d,%.5f,%.4f\n", t, best, 2.0 * n * n * n / best / 1e9);
    }
    fprintf(g, "layout,threads,seconds\n");
    printf("\nfour counters, 5 million atomic additions each:\n");
    static long packed[8];
    static struct slot slots[8];
    for (int t = 1; t <= 4; t++) {
        double t0 = now_sec();
        count_packed(packed, t, 5000000);
        double s1 = now_sec() - t0;
        t0 = now_sec();
        count_slots(slots, t, 5000000);
        double s2 = now_sec() - t0;
        printf("  %d threads: packed in one line %6.1f ms, a line each %6.1f ms\n", t, s1 * 1e3, s2 * 1e3);
        fprintf(g, "packed,%d,%.5f\nslots,%d,%.5f\n", t, s1, t, s2);
    }
    fclose(f);
    fclose(g);
    free(a);
    free(b);
    free(c);
    return 0;
}
