/* bench_heap.c: heaps measured (Session 14): building a heap by pushes and bottom up, heapsort against the qsort of
 * the C library, top-k against a full sort, and the ten most frequent words of the corpus. */
#include <math.h>
#include <stdio.h>
#include "bench.h"
#include "rng.h"
#include "heap.h"

static Item *K, *A;                             /* K: the input; A: the working copy that each run changes */
static size_t N;

static void make_input(size_t n, int order) {   /* order 0: 0 .. n-1 shuffled; 1: increasing; 2: decreasing */
    for (size_t i = 0; i < n; i++)
        K[i] = (Item){order == 2 ? (long long)(n - 1 - i) : (long long)i, (long long)i};
    if (order == 0)
        for (size_t i = n - 1; i > 0; i--) {    /* Fisher-Yates, as Rng.shuffle */
            size_t j = rng_below(i + 1);
            Item x = K[i];
            K[i] = K[j];
            K[j] = x;
        }
}

static long long qcompares;                     /* the calls of cmp_item */

static int cmp_item(const void *p, const void *q) {     /* for qsort: increasing order */
    const Item *x = p, *y = q;
    qcompares++;
    if (x->pri != y->pri)
        return (x->pri > y->pri) - (x->pri < y->pri);
    return (x->val > y->val) - (x->val < y->val);
}

/* how: 0 n pushes into a Heap, 1 build_heap, 2 heap_sort, 3 qsort. Copies K into A (not timed), runs, and returns
 * the median time of 3 runs in seconds; *compares gets the comparisons of one run. */
static double run(int how, long long *compares) {
    double t[3];
    for (int r = 0; r < 3; r++) {
        memcpy(A, K, N * sizeof *A);
        long long c = 0;
        Heap h;
        heap_init(&h);
        if (how == 0 && (h.a = cmalloc(N * sizeof *h.a)) != NULL)   /* room for all n: no growing while timed */
            h.cap = N;
        double t0 = now();
        if (how == 0) {
            for (size_t i = 0; i < N; i++)
                heap_push(&h, A[i]);
            c = h.compares;
        } else if (how == 1) {
            build_heap(A, N, &c);
        } else if (how == 2) {
            heap_sort(A, N, &c);
        } else {
            qcompares = 0;
            qsort(A, N, sizeof *A, cmp_item);
            c = qcompares;
        }
        t[r] = now() - t0;
        heap_free(&h);
        *compares = c;
    }
    double x = t[0] < t[1] ? t[0] : t[1], y = t[0] < t[1] ? t[1] : t[0];   /* the median of three */
    return t[2] < x ? x : t[2] > y ? y : t[2];
}

int main(void) {
    printf("building a heap of n items: n pushes (each sifts up) against build_heap (bottom up); the times are the "
           "median of 3 runs\n");
    printf("%9s %11s %10s %10s %10s %10s\n", "n", "input", "push", "build", "push", "build");
    printf("%9s %11s %10s %10s %10s %10s\n", "", "", "compares", "compares", "ns a key", "ns a key");
    printf("%9s %11s %10s %10s\n", "", "", "a key", "a key");
    for (N = 1000; N <= 1000000; N *= 10) {
        K = cmalloc(N * sizeof *K);
        A = cmalloc(N * sizeof *A);
        rng_seed(27);
        for (int order = 0; order <= 2; order += 2) {
            make_input(N, order);
            long long cp, cb;
            double tp = run(0, &cp), tb = run(1, &cb);
            printf("%9zu %11s %10.2f %10.2f %10.1f %10.1f\n", N, order ? "decreasing" : "random",
                   (double)cp / (double)N, (double)cb / (double)N, 1e9 * tp / (double)N, 1e9 * tb / (double)N);
        }
        cfree(A);
        cfree(K);
    }

    printf("\nheapsort against qsort (the C library); comparisons divided by n log2 n; "
           "ratio: heapsort ms / qsort ms\n");
    printf("%9s %11s %10s %12s %10s %12s %7s\n", "n", "input", "heapsort", "compares", "qsort", "compares",
           "ratio");
    printf("%9s %11s %10s %12s %10s %12s %7s\n", "", "", "ms", "/(n log2 n)", "ms", "/(n log2 n)", "of ms");
    size_t sizes[] = {100000, 1000000, 4000000};
    for (int s = 0; s < 3; s++) {
        N = sizes[s];
        K = cmalloc(N * sizeof *K);
        A = cmalloc(N * sizeof *A);
        rng_seed(28);
        for (int order = 0; order <= 2; order++) {
            if (order > 0 && N != 1000000)
                continue;
            make_input(N, order);
            long long c, cq;
            double th = run(2, &c), tq = run(3, &cq);
            const char *name[] = {"random", "increasing", "decreasing"};
            double nlg = (double)N * log2((double)N);
            printf("%9zu %11s %10.1f %12.3f %10.1f %12.3f %7.2f\n", N, name[order], 1e3 * th, (double)c / nlg,
                   1e3 * tq, (double)cq / nlg, th / tq);
        }
        cfree(A);
        cfree(K);
    }

    printf("\nthe k largest of n = 1000000 random items: top_k (a min-heap of k items) against sorting all n\n");
    printf("%9s %10s %12s\n", "k", "top_k ms", "compares");
    printf("%9s %10s %12s\n", "", "", "an item");
    N = 1000000;
    K = cmalloc(N * sizeof *K);
    A = cmalloc(N * sizeof *A);
    Item *out = cmalloc(100000 * sizeof *out);
    rng_seed(29);
    make_input(N, 0);
    for (size_t k = 10; k <= 100000; k *= 10) {
        double t[5];
        long long c = 0;
        top_k(K, N, k, out, &c);                    /* once untimed, to warm the caches */
        for (int r = 0; r < 5; r++) {
            c = 0;
            double t0 = now();
            top_k(K, N, k, out, &c);
            t[r] = now() - t0;
        }
        qsort(t, 5, sizeof t[0], cmp_double_);      /* the median of five */
        printf("%9zu %10.2f %12.3f\n", k, 1e3 * t[2], (double)c / (double)N);
    }
    long long cs, cq;
    double ts = run(2, &cs), tq = run(3, &cq);
    printf("(all n sorted: heap_sort %.1f ms, %.2f compares an item; qsort %.1f ms)\n", 1e3 * ts,
           (double)cs / (double)N, 1e3 * tq);
    cfree(out);
    cfree(A);
    cfree(K);

    /* the ten most frequent words of the corpus: pri = the count, val = minus the line number, so that of two words
     * with the same count the one that appeared first ranks higher */
    FILE *f = fopen("../data/wordcounts.txt", "r");
    if (f == NULL) {
        printf("\n../data/wordcounts.txt not found\n");
        return 0;
    }
    size_t cap = 8192, n = 0;
    char (*word)[32] = cmalloc(cap * sizeof *word);
    Item *it = cmalloc(cap * sizeof *it);
    long long cnt;
    char w[32];
    while (n < cap && fscanf(f, "%31s %lld", w, &cnt) == 2) {
        strcpy(word[n], w);
        it[n] = (Item){cnt, -(long long)n};
        n++;
    }
    fclose(f);
    Item top[10];
    long long c = 0;
    size_t m = top_k(it, n, 10, top, &c);
    printf("\nthe ten most frequent of the %zu words of data/wordcounts.txt (%lld comparisons)\n", n, c);
    for (size_t i = 0; i < m; i++)
        printf("%4zu  %-12s %6lld\n", i + 1, word[-top[i].val], top[i].pri);
    cfree(it);
    cfree(word);
    return 0;
}
