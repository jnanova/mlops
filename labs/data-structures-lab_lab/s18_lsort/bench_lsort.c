/* bench_lsort.c: sorting in linear time measured (Session 18): counting sort against qsort as the range of keys k
 * grows, radix sort against qsort and the three-way quicksort of Session 17, and the latencies of a model server. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "rng.h"
#include "quick.h"
#include "lsort.h"

static int cmp_rec(const void *p, const void *q) {      /* by key, then by val: the order of a stable sort */
    const Rec *x = p, *y = q;
    if (x->key != y->key)
        return (x->key > y->key) - (x->key < y->key);
    return (x->val > y->val) - (x->val < y->val);
}

static int cmp_u32(const void *p, const void *q) {
    uint32_t x = *(const uint32_t *)p, y = *(const uint32_t *)q;
    return (x > y) - (x < y);
}

static double median3(double t[3]) {
    qsort(t, 3, sizeof t[0], cmp_double_);
    return t[1];
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    printf("counting sort of n records with keys 0 .. k-1 (seed 52) against qsort by (key, val);\n"
           "count bytes: the memory of the count array; times: median of 3 runs\n");
    printf("%9s %9s %11s %9s %10s %12s\n", "n", "k", "counting ms", "ns a rec", "qsort ms", "count bytes");
    rng_seed(52);
    for (size_t n = 100000; n <= 1000000; n *= 10) {
        Rec *in = cmalloc(n * sizeof *in), *out = cmalloc(n * sizeof *out), *q = cmalloc(n * sizeof *q);
        for (int k = 16; k <= (n == 100000 ? 1 << 24 : 1 << 20); k *= 16) {
            for (size_t i = 0; i < n; i++)
                in[i] = (Rec){(int)rng_below((uint64_t)k), (int)i};
            double tc[3], tq[3];
            for (int r = 0; r < 3; r++) {
                double t0 = now();
                if (counting_sort(in, out, n, k) != 0) {
                    printf("out of memory\n");
                    return 1;
                }
                tc[r] = now() - t0;
                memcpy(q, in, n * sizeof *q);
                t0 = now();
                qsort(q, n, sizeof *q, cmp_rec);
                tq[r] = now() - t0;
            }
            if (memcmp(out, q, n * sizeof *q) != 0) {
                printf("counting sort and qsort differ\n");
                return 1;
            }
            double c = median3(tc);
            printf("%9zu %9d %11.2f %9.1f %10.2f %12zu\n", n, k, 1e3 * c, 1e9 * c / (double)n, 1e3 * median3(tq),
                   (size_t)k * sizeof(size_t));
        }
        cfree(q);
        cfree(out);
        cfree(in);
    }

    printf("\nn random keys below 2^31 (seed 53): radix sort (4 passes of one byte), qsort, and the three-way\n"
           "quicksort of Session 17; ns a key; times: median of 3 runs\n");
    printf("%9s %10s %10s %10s %11s\n", "n", "radix", "qsort", "quick3", "radix MB");
    rng_seed(53);
    for (size_t n = 10000; n <= 10000000; n *= 10) {
        uint32_t *k = cmalloc(n * sizeof *k), *a = cmalloc(n * sizeof *a);
        int *b = cmalloc(n * sizeof *b);
        for (size_t i = 0; i < n; i++)
            k[i] = (uint32_t)(rng_next() >> 33);
        memcpy(a, k, n * sizeof *a);
        heap_reset();
        size_t before = heap_now;
        radix_sort(a, n);                                /* once untimed: the extra memory it uses */
        size_t extra = heap_peak - before;
        double tr[3], tq[3], t3[3];
        for (int r = 0; r < 3; r++) {
            memcpy(a, k, n * sizeof *a);
            double t0 = now();
            radix_sort(a, n);
            tr[r] = now() - t0;
            memcpy(b, k, n * sizeof *b);
            t0 = now();
            qsort(b, n, sizeof *b, cmp_u32);
            tq[r] = now() - t0;
            for (size_t i = 0; i < n; i++)
                b[i] = (int)k[i];
            QStats st = {0, 0};
            t0 = now();
            quick_sort3(b, n, &st);
            t3[r] = now() - t0;
        }
        for (size_t i = 0; i < n; i++)
            if ((uint32_t)b[i] != a[i]) {
                printf("radix sort and quick_sort3 differ\n");
                return 1;
            }
        printf("%9zu %10.1f %10.1f %10.1f %11.2f\n", n, 1e9 * median3(tr) / (double)n, 1e9 * median3(tq) / (double)n,
               1e9 * median3(t3) / (double)n, (double)extra / 1e6);
        cfree(b);
        cfree(a);
        cfree(k);
    }

    printf("\nthe response times of ../data/latencies.txt, in microseconds, sorted\n");
    FILE *f = fopen("../data/latencies.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/latencies.txt\n");
        return 1;
    }
    size_t n = 0, cap = 1 << 18;
    uint32_t *lat = cmalloc(cap * sizeof *lat), *a = cmalloc(cap * sizeof *a);
    unsigned long x;
    while (n < cap && fscanf(f, "%lu", &x) == 1)
        lat[n++] = (uint32_t)x;
    fclose(f);
    double tr[3], tq[3];
    for (int r = 0; r < 3; r++) {
        memcpy(a, lat, n * sizeof *a);
        double t0 = now();
        radix_sort(a, n);
        tr[r] = now() - t0;
    }
    uint32_t *b = cmalloc(n * sizeof *b);
    for (int r = 0; r < 3; r++) {
        memcpy(b, lat, n * sizeof *b);
        double t0 = now();
        qsort(b, n, sizeof *b, cmp_u32);
        tq[r] = now() - t0;
    }
    if (memcmp(a, b, n * sizeof *a) != 0) {
        printf("radix sort and qsort differ\n");
        return 1;
    }
    printf("%zu times: radix sort %.2f ms, qsort %.2f ms\n", n, 1e3 * median3(tr), 1e3 * median3(tq));
    size_t r50 = (n + 1) / 2 - 1, r99 = (99 * n + 99) / 100 - 1;     /* ceil(p n / 100) - 1, as in Session 19 */
    printf("smallest %u, largest %u\n", a[0], a[n - 1]);
    printf("50th percentile (rank %zu) %u, 99th percentile (rank %zu) %u\n", r50, a[r50], r99, a[r99]);
    cfree(b);
    cfree(a);
    cfree(lat);
    return 0;
}
