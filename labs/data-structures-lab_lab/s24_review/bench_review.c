/* bench_review.c: three of the practice tasks used and measured (Session 24): the running median of the response
 * times of data/latencies.txt by two heaps and by a sorted array; the busy periods of a GPU server from its log of
 * jobs, data/jobs.txt; and the longest increasing subsequence of random orders and of the two rankings of
 * data/rankings.txt. */
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "rng.h"
#include "review.h"

#define NLAT 200000
static long long LAT[NLAT], SORTED[NLAT];
static size_t N;
static long long last_median;

static void by_heaps(void *arg) {
    (void)arg;
    RunMedian m;
    rm_init(&m);
    for (size_t i = 0; i < N; i++)
        if (rm_add(&m, LAT[i]) != 0)
            break;
    if (rm_median(&m, &last_median) != 0)
        last_median = -1;
    rm_free(&m);
}

static void by_sorted_array(void *arg) {         /* each value inserted into a sorted array, by memmove */
    (void)arg;
    for (size_t n = 0; n < N; n++) {
        long long x = LAT[n];
        size_t lo = 0, hi = n;                  /* binary search: the first position with a value > x */
        while (lo < hi) {
            size_t mid = lo + (hi - lo) / 2;
            if (SORTED[mid] <= x)
                lo = mid + 1;
            else
                hi = mid;
        }
        memmove(SORTED + lo + 1, SORTED + lo, (n - lo) * sizeof *SORTED);
        SORTED[lo] = x;
    }
    last_median = SORTED[(N - 1) / 2];
}

static long long *P, *OUT;
static long LEN;

static void run_lis(void *arg) {
    (void)arg;
    LEN = lis(P, N, OUT);
}

static int read_jobs(Interval *a, int max) {
    FILE *f = fopen("../data/jobs.txt", "r");
    if (f == NULL)
        return -1;
    char name[16];
    int n = 0;
    while (n < max && fscanf(f, "%15s %d %d", name, &a[n].start, &a[n].end) == 3)
        n++;
    fclose(f);
    return n;
}

static void clock_time(int sec, char *s, size_t size) {    /* seconds from midnight as h:mm */
    snprintf(s, size, "%d:%02d", sec / 3600, sec % 3600 / 60);
}

int main(void) {
    FILE *f = fopen("../data/latencies.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/latencies.txt\n");
        return 1;
    }
    for (N = 0; N < NLAT && fscanf(f, "%lld", &LAT[N]) == 1; N++)
        ;
    fclose(f);
    RunMedian probe;                            /* a step not written yet stops the benchmark here */
    rm_init(&probe);
    long long med;
    if (rm_add(&probe, 1) != 0 || rm_median(&probe, &med) != 0) {
        printf("bench_review: rm_add (step 24.2) is not written yet\n");
        return 1;
    }
    rm_free(&probe);

    printf("the running median of the first n times of ../data/latencies.txt (microseconds):\n"
           "two heaps against a sorted array (binary search and memmove); median of 3 runs\n");
    printf("%8s %10s %8s %16s %8s %10s\n", "n", "heaps ms", "ns/add", "sorted array ms", "ns/add", "median");
    for (N = 6250; N <= NLAT; N *= 2) {         /* the sorted array only up to 100000: it takes 1.6 s at 200000 */
        double th = best_of(3, by_heaps, NULL), ts = 0;
        long long mh = last_median;
        char t1[24] = "-", t2[24] = "-";
        if (N <= 100000) {
            ts = best_of(3, by_sorted_array, NULL);
            if (last_median != mh)
                printf("the two methods disagree at n = %zu\n", N);
            snprintf(t1, sizeof t1, "%.2f", 1e3 * ts);
            snprintf(t2, sizeof t2, "%.1f", 1e9 * ts / (double)N);
        }
        printf("%8zu %10.2f %8.1f %16s %8s %10lld\n", N, 1e3 * th, 1e9 * th / (double)N, t1, t2, mh);
    }
    RunMedian m;
    rm_init(&m);
    for (size_t i = 0; i < NLAT; i++)
        rm_add(&m, LAT[i]);
    printf("all %d: %zu values in lo and %zu in hi; %lld moves between the heaps\n", NLAT, m.lo.n, m.hi.n,
           m.moves);
    rm_free(&m);

    Interval iv[100];
    int n = read_jobs(iv, 100);
    if (n < 0) {
        printf("cannot open ../data/jobs.txt\n");
        return 1;
    }
    long long work = 0;
    for (int i = 0; i < n; i++)
        work += iv[i].end - iv[i].start;
    size_t k = merge_intervals(iv, (size_t)n);
    printf("\n../data/jobs.txt: %d jobs on one GPU server, %.1f hours of work in all;\n"
           "the server was busy (one job or more running) in %zu periods:\n", n, work / 3600.0, k);
    long long busy = 0;
    int gap = 0, gs = 0;
    for (size_t i = 0; i < k; i++) {
        char s[16], e[16];
        clock_time(iv[i].start, s, sizeof s);
        clock_time(iv[i].end, e, sizeof e);
        printf("  %5s-%5s%s", s, e, i % 6 == 5 || i == k - 1 ? "\n" : "");
        busy += iv[i].end - iv[i].start;
        if (i > 0 && iv[i].start - iv[i - 1].end > gap) {
            gap = iv[i].start - iv[i - 1].end;
            gs = iv[i - 1].end;
        }
    }
    char s[16], e[16];
    clock_time(gs, s, sizeof s);
    clock_time(gs + gap, e, sizeof e);
    printf("busy %.2f hours of the 24 (%.1f%%); the longest idle gap: %d minutes, %s to %s\n", busy / 3600.0,
           100.0 * (double)busy / 86400.0, gap / 60, s, e);

    printf("\nthe longest increasing subsequence of a random order of 0 .. n-1 (seed 245):\n"
           "its length against 2 sqrt(n) and 2 sqrt(n) - 1.77 n^(1/6); times: median of 5 runs\n");
    printf("%7s %10s %7s %7s %10s %22s\n", "n", "ms", "ratio", "length", "2 sqrt(n)", "2 sqrt(n) - 1.77 n^(1/6)");
    double prev = 0;
    for (N = 1000; N <= 16000; N *= 2) {
        P = cmalloc(N * sizeof *P);
        OUT = cmalloc(N * sizeof *OUT);
        for (size_t i = 0; i < N; i++)
            P[i] = (long long)i;
        rng_seed(245);
        for (size_t i = N - 1; i > 0; i--) {    /* Fisher-Yates */
            size_t j = rng_below(i + 1);
            long long t = P[i];
            P[i] = P[j];
            P[j] = t;
        }
        double t = best_of(5, run_lis, NULL);
        char r[16] = "-";
        if (prev > 0)
            snprintf(r, sizeof r, "%.2f", t / prev);
        printf("%7zu %10.2f %7s %7ld %10.1f %22.1f\n", N, 1e3 * t, r, LEN, 2 * sqrt((double)N),
               2 * sqrt((double)N) - 1.77 * pow((double)N, 1.0 / 6));
        prev = t;
        cfree(P);
        cfree(OUT);
    }

    f = fopen("../data/rankings.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/rankings.txt\n");
        return 1;
    }
    static char a[200][8], b[200][8];
    for (int i = 0; i < 200; i++)
        if (fscanf(f, "%7s", a[i]) != 1)
            return 1;
    for (int i = 0; i < 200; i++)
        if (fscanf(f, "%7s", b[i]) != 1)
            return 1;
    fclose(f);
    long long pos[200], out[200];               /* pos[i]: the place in B's ranking of A's i-th item */
    for (int i = 0; i < 200; i++)
        for (int j = 0; j < 200; j++)
            if (strcmp(a[i], b[j]) == 0)
                pos[i] = j;
    long len = lis(pos, 200, out);
    printf("\n../data/rankings.txt: the largest set of items that A and B rank in the same order\n"
           "has %ld of the 200 items; its first five:", len);
    for (int i = 0; i < 5 && i < len; i++)
        printf(" %s", b[out[i]]);
    printf("\n");
    return 0;
}
