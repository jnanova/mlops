/* knnbench.c: the speed-up of knn_parallel and the cost of the counters (given). Writes out/speedup.csv. */
#include "thr.h"
#include "labutil.h"
#include <stdio.h>
#include <sys/stat.h>
#include <unistd.h>

int main(void) {
    struct dataset ds;
    if (load_dataset("../data/products.bin", &ds) < 0)
        die("knnbench: ../data/products.bin (make data)");
    long cores = sysconf(_SC_NPROCESSORS_ONLN);
    mkdir("out", 0755);
    FILE *f = fopen("out/speedup.csv", "w");
    if (f == NULL)
        die("knnbench: out/speedup.csv");
    fprintf(f, "threads,seconds,speedup\n");
    printf("%ld cores. k-nearest neighbours (k = 5) for %d products, leave one out:\n", cores, ds.n);
    int tmax = 2 * cores < 16 ? (int)(2 * cores) : 16;
    double best[17];
    long right[17];
    for (int t = 1; t <= tmax; t++)
        best[t] = 1e9;
    /* Fifteen rounds, each timing every number of threads once; for each, the best of its fifteen runs. Taking the
     * rounds in turn (and not seven runs of 1 thread, then seven of 2, ...) spreads any slow spell of the machine
     * over all the numbers of threads, instead of letting it fall on one of them. */
    for (int rep = 0; rep < 15; rep++)
        for (int t = 1; t <= tmax; t++) {
            double t0 = now_sec();
            right[t] = knn_parallel(&ds, 5, t);
            double s = now_sec() - t0;
            best[t] = s < best[t] ? s : best[t];
        }
    for (int t = 1; t <= tmax; t++) {
        printf("  %2d threads: %.3f s, speed-up %.2f, %ld correct\n", t, best[t], best[1] / best[t], right[t]);
        fprintf(f, "%d,%.5f,%.4f\n", t, best[t], best[1] / best[t]);
    }
    fclose(f);
    printf("\n4 threads, each adding 1 a million times to one counter:\n");
    double t0 = now_sec();
    long c = count_mutex(4, 1000000);
    double tm = now_sec() - t0;
    t0 = now_sec();
    long a = count_atomic(4, 1000000);
    double ta = now_sec() - t0;
    t0 = now_sec();
    long l = count_local(4, 1000000);
    double tl = now_sec() - t0;
    t0 = now_sec();
    long r = count_racy(4, 1000000);
    double tr = now_sec() - t0;
    printf("  a mutex for every addition  %8.1f ms   total %ld\n", tm * 1e3, c);
    printf("  an atomic fetch-and-add     %8.1f ms   total %ld\n", ta * 1e3, a);
    printf("  a local count, added once   %8.1f ms   total %ld\n", tl * 1e3, l);
    printf("  no lock at all (a race)     %8.1f ms   total %ld  <- wrong\n", tr * 1e3, r);
    free_dataset(&ds);
    return 0;
}
