/* bench_dsu.c: disjoint sets measured (Session 16): what union by rank and path compression do on random unions and
 * on a bad order, the regions of data/image.txt, and the percolation threshold of a square grid. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "rng.h"
#include "dsu.h"

static const char *VARIANT[] = {"neither", "rank", "compression", "both"};

/* Random unions and questions: n unions of random pairs, then n questions "same set?" of random pairs (seed 36).
 * Fills the steps a find, the final height, and returns the time in seconds. */
static double random_ops(size_t n, int v, double *steps, size_t *height) {
    DSU d;
    dsu_init(&d, n, v & 1, (v >> 1) & 1);
    rng_seed(36);
    double t0 = now();
    for (size_t i = 0; i < n; i++) {
        size_t x = rng_below(n), y = rng_below(n);
        dsu_union(&d, x, y);
    }
    for (size_t i = 0; i < n; i++) {
        size_t x = rng_below(n), y = rng_below(n);
        dsu_find(&d, x);                                /* the two finds of the question "same set?" */
        dsu_find(&d, y);
    }
    double t = now() - t0;
    *steps = (double)d.steps / (4.0 * (double)n);        /* 2 finds in each union and in each question */
    *height = dsu_height(&d);
    dsu_free(&d);
    return t;
}

/* The bad order: union(i+1, i) for i = 0 .. n-2, then n finds of random elements (seed 37). */
static double bad_ops(size_t n, int v, double *steps, size_t *height) {
    DSU d;
    dsu_init(&d, n, v & 1, (v >> 1) & 1);
    rng_seed(37);
    double t0 = now();
    for (size_t i = 0; i + 1 < n; i++)
        dsu_union(&d, i + 1, i);
    *height = dsu_height(&d);
    for (size_t i = 0; i < n; i++)
        dsu_find(&d, rng_below(n));
    double t = now() - t0;
    *steps = (double)d.steps / (double)(3 * n - 2);      /* 2 finds in each of n-1 unions, and n finds */
    dsu_free(&d);
    return t;
}

/* Open the sites of an n x n grid in a random order until the top row is joined to the bottom row; returns the
 * fraction of the sites open at that moment. Two extra elements stand for the top and the bottom. */
static double threshold(size_t n) {
    size_t N = n * n, top = N, bottom = N + 1, *order = cmalloc(N * sizeof *order);
    unsigned char *open = ccalloc(N, 1);
    DSU d;
    dsu_init(&d, N + 2, 1, 1);
    for (size_t i = 0; i < N; i++)
        order[i] = i;
    for (size_t i = N - 1; i > 0; i--) {                 /* Fisher-Yates, as Rng.shuffle */
        size_t j = rng_below(i + 1), x = order[i];
        order[i] = order[j];
        order[j] = x;
    }
    size_t k = 0;
    while (dsu_find(&d, top) != dsu_find(&d, bottom)) {
        size_t s = order[k++], r = s / n, c = s % n;
        open[s] = 1;
        if (r == 0)
            dsu_union(&d, s, top);
        if (r == n - 1)
            dsu_union(&d, s, bottom);
        if (r > 0 && open[s - n])
            dsu_union(&d, s, s - n);
        if (r + 1 < n && open[s + n])
            dsu_union(&d, s, s + n);
        if (c > 0 && open[s - 1])
            dsu_union(&d, s, s - 1);
        if (c + 1 < n && open[s + 1])
            dsu_union(&d, s, s + 1);
    }
    dsu_free(&d);
    cfree(open);
    cfree(order);
    return (double)k / (double)N;
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);                   /* a line at a time, even into a pipe: this takes a while */
    printf("n random unions, then n random questions \"same set?\" (seed 36): links followed by a find, the height of "
           "the\ntallest tree at the end, and the time of an operation (a union or a question)\n");
    printf("%9s %13s %12s %8s %12s\n", "n", "variant", "steps", "height", "ns an");
    printf("%9s %13s %12s %8s %12s\n", "", "", "a find", "", "operation");
    for (size_t n = 1000; n <= 1000000; n *= 10)
        for (int v = 0; v < 4; v++) {
            double s;
            size_t h;
            if (v == 0 && n > 100000) {
                printf("%9zu %13s %12s   (skipped: the steps grow like n, so this would take an hour)\n", n,
                       VARIANT[v], "");
                continue;
            }
            double t = random_ops(n, v, &s, &h);
            printf("%9zu %13s %12.2f %8zu %12.1f\n", n, VARIANT[v], s, h, 1e9 * t / (double)(2 * n));
        }

    printf("\nthe bad order: union(i+1, i) for i = 0 .. n-2, then n finds of random elements (seed 37)\n");
    printf("%9s %13s %12s %8s %10s %8s\n", "n", "variant", "steps", "height", "ms", "ratio");
    printf("%9s %13s %12s %8s\n", "", "", "a find", "");
    for (int v = 0; v < 4; v++) {
        double prev = 0;
        for (size_t n = 2000; n <= 32000; n *= 2) {
            double s;
            size_t h;
            double t = bad_ops(n, v, &s, &h);
            char ratio[16] = "";
            if (prev > 0)
                snprintf(ratio, sizeof ratio, "%.2f", t / prev);
            printf("%9zu %13s %12.2f %8zu %10.2f %8s\n", n, VARIANT[v], s, h, 1e3 * t, ratio);
            prev = t;
        }
    }

    /* the regions of data/image.txt */
    FILE *f = fopen("../data/image.txt", "r");
    if (f == NULL) {
        printf("\n../data/image.txt not found\n");
        return 0;
    }
    static char buf[64][130];
    char *rows[64];
    size_t h = 0, w = 0;
    while (h < 64 && fgets(buf[h], sizeof buf[h], f) != NULL) {
        buf[h][strcspn(buf[h], "\r\n")] = '\0';
        if (buf[h][0] == '\0')
            continue;
        rows[h] = buf[h];
        w = strlen(buf[h]);
        h++;
    }
    fclose(f);
    DSU d;
    dsu_init(&d, h * w, 1, 1);
    long *label = cmalloc(h * w * sizeof *label);
    size_t k = label_regions(&d, rows, h, w, label);
    size_t size[128] = {0}, pixels = 0;
    for (size_t i = 0; i < h * w; i++)
        if (label[i] >= 0) {
            size[label[i] % 128]++;
            pixels++;
        }
    printf("\nthe regions of data/image.txt (%zu x %zu pixels, %zu of them '#'): %zu regions, %lld links followed\n",
           h, w, pixels, k, d.steps);
    const char *sym = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
    for (size_t r = 0; r < h; r++) {
        for (size_t c = 0; c < w; c++) {
            long l = label[r * w + c];
            putchar(l < 0 ? '.' : sym[l % 62]);
        }
        putchar('\n');
    }
    printf("sizes:");
    for (size_t i = 0; i < k && i < 128; i++)
        printf(" %c%zu", sym[i % 62], size[i]);
    printf("\n");
    cfree(label);
    dsu_free(&d);

    printf("\npercolation: the sites of an n x n grid opened in a random order until the top row is joined to the "
           "bottom row;\nthe fraction of sites open then, over 100 grids of each size (seed 38)\n");
    printf("%6s %10s %10s %10s %10s %10s\n", "n", "mean", "smallest", "largest", "spread", "ms a grid");
    rng_seed(38);
    for (size_t n = 25; n <= 400; n *= 2) {
        double sum = 0, sq = 0, lo = 1, hi = 0, t0 = now();
        for (int i = 0; i < 100; i++) {
            double p = threshold(n);
            sum += p;
            sq += p * p;
            lo = p < lo ? p : lo;
            hi = p > hi ? p : hi;
        }
        double t = now() - t0, mean = sum / 100, sd = sq / 100 - mean * mean;
        printf("%6zu %10.4f %10.4f %10.4f %10.4f %10.2f\n", n, mean, lo, hi, sd > 0 ? sqrt(sd) : 0.0,
               1e3 * t / 100);
    }
    return 0;
}
