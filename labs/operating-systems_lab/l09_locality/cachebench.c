/* cachebench.c: the experiments of Lab 9 (given; it calls the steps). Writes out/stride.csv and out/matmul.csv.
 *     ./cachebench          about twenty seconds
 * Each time is the best of three runs: a run can only be slowed (by other programs, by the machine), never sped
 * up, so the shortest of three is the steadiest measure of the code itself. */
#include "locality.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <sys/stat.h>

static volatile double sink;            /* results go here, so that the compiler cannot drop the loops */
#define RUNS 3

/* Reads every element of a once, s elements apart (s passes, from offsets 0 to s - 1): always n reads.
 * Returns the nanoseconds a read, the best of RUNS. */
static double ns_stride(const int *a, size_t n, size_t s) {
    double best = 1e30;
    for (int r = 0; r < RUNS; r++) {
        double t0 = now_sec();
        long sum = 0;
        for (size_t o = 0; o < s; o++)
            for (size_t i = o; i < n; i += s)
                sum += a[i];
        sink = (double)sum;
        double t = now_sec() - t0;
        best = t < best ? t : best;
    }
    return best * 1e9 / (double)n;
}

static void strides(FILE *f) {
    size_t n = 16u << 20;               /* 16 Mi ints: 64 MiB, more than the caches of most machines */
    int *a = malloc(n * sizeof *a);
    for (size_t i = 0; i < n; i++)
        a[i] = (int)(i & 7);
    fprintf(f, "stride_bytes,ns_per_access\n");
    printf("stride (bytes)   ns an access\n");
    for (size_t s = 1; s <= 2048; s *= 2) {
        double ns = ns_stride(a, n, s);
        printf("%14zu %14.2f\n", s * sizeof *a, ns);
        fprintf(f, "%zu,%.4f\n", s * sizeof *a, ns);
    }
    printf("%14zu %14.2f   (a page and a line: not a power of two)\n", (size_t)4160, ns_stride(a, n, 4160 / sizeof *a));
    free(a);
}

static void rows_cols(void) {
    int r = 4096, c = 4096;
    float *m = malloc((size_t)r * c * sizeof *m);
    for (size_t i = 0; i < (size_t)r * c; i++)
        m[i] = 1.0f;
    double tr = 1e30, tc = 1e30;
    for (int k = 0; k < RUNS; k++) {
        double t0 = now_sec();
        sink = sum_rows(m, r, c);
        double t1 = now_sec();
        sink = sum_cols(m, r, c);
        double t2 = now_sec();
        tr = t1 - t0 < tr ? t1 - t0 : tr;
        tc = t2 - t1 < tc ? t2 - t1 : tc;
    }
    printf("\na 4096 x 4096 matrix of floats (64 MiB): row by row %.1f ms, column by column %.1f ms (%.1fx)\n",
           tr * 1e3, tc * 1e3, tc / tr);
    free(m);
}

static void aos_soa(void) {
    size_t n;
    struct product *p = prod_load("../data/products.bin", &n);
    if (p == NULL)
        die("cachebench: ../data/products.bin (run make data)");
    size_t big = n * 64;                /* the table 64 times: 43 MB, more than most caches */
    struct product *q = malloc(big * sizeof *q);
    for (size_t i = 0; i < big; i++)
        q[i] = p[i % n];
    struct soa s;
    if (to_soa(q, big, &s) < 0)
        die("cachebench: to_soa");
    double ta = 1e30, ts = 1e30, a = 0, b = 0;
    for (int k = 0; k < RUNS; k++) {
        double t0 = now_sec();
        a = mean_aos(q, big, N_SUGARS);
        double t1 = now_sec();
        b = mean_soa(&s, N_SUGARS);
        double t2 = now_sec();
        ta = t1 - t0 < ta ? t1 - t0 : ta;
        ts = t2 - t1 < ts ? t2 - t1 : ts;
    }
    printf("mean sugars of %zu records: array of structures %.1f ms, structure of arrays %.1f ms (%.1fx); "
           "means %.3f and %.3f\n", big, ta * 1e3, ts * 1e3, ta / ts, a, b);
    free_soa(&s);
    free(q);
    free(p);
}

static void matmul(FILE *f) {
    fprintf(f, "n,order,gflops\n");
    printf("\n%6s %10s %10s %12s   (GFLOP/s)\n", "n", "ijk", "ikj", "blocked 64");
    for (int n = 128; n <= 768; n += 128) {
        double *a = malloc((size_t)n * n * sizeof *a), *b = malloc((size_t)n * n * sizeof *b),
               *c = malloc((size_t)n * n * sizeof *c);
        for (int i = 0; i < n * n; i++) {
            a[i] = (double)(i % 7);
            b[i] = (double)(i % 5);
        }
        double g[3];
        for (int o = 0; o < 3; o++) {
            double best = 1e30;
            for (int k = 0; k < RUNS; k++) {
                double t0 = now_sec();
                if (o == 0)
                    matmul_ijk(n, a, b, c);
                else if (o == 1)
                    matmul_ikj(n, a, b, c);
                else
                    matmul_blocked(n, 64, a, b, c);
                double t = now_sec() - t0;
                best = t < best ? t : best;
            }
            g[o] = 2.0 * n * n * n / best / 1e9;
            sink = c[n + 1];
            fprintf(f, "%d,%s,%.4f\n", n, o == 0 ? "ijk" : o == 1 ? "ikj" : "blocked", g[o]);
        }
        printf("%6d %10.2f %10.2f %12.2f\n", n, g[0], g[1], g[2]);
        free(a);
        free(b);
        free(c);
    }
}

int main(void) {
    mkdir("out", 0755);
    FILE *fs = fopen("out/stride.csv", "w"), *fm = fopen("out/matmul.csv", "w");
    if (fs == NULL || fm == NULL)
        die("cachebench: out/");
    strides(fs);
    rows_cols();
    aos_soa();
    matmul(fm);
    fclose(fs);
    fclose(fm);
    return 0;
}
