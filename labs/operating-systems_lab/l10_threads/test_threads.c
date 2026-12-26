/* test_threads.c: the tests of Lab 10 (steps 10.1 to 10.5), in order. */
#include "thr.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "labtest.h"

static struct dataset ds;

/* An independent k-nearest-neighbours: sort all the other rows by (distance, index), take k, vote. */
static const float *xi;
static float dist_of(int j) {
    float s = 0;
    for (int f = 0; f < D; f++)
        s += (xi[f] - ds.x[j * D + f]) * (xi[f] - ds.x[j * D + f]);
    return s;
}
static int by_dist(const void *a, const void *b) {
    int i = *(const int *)a, j = *(const int *)b;
    float di = dist_of(i), dj = dist_of(j);
    return di < dj ? -1 : di > dj ? 1 : i - j;
}
static char slow_predict(int i, int k) {
    int *idx = malloc((size_t)ds.n * sizeof *idx), m = 0;
    for (int j = 0; j < ds.n; j++)
        if (j != i)
            idx[m++] = j;
    xi = &ds.x[i * D];
    qsort(idx, (size_t)m, sizeof *idx, by_dist);
    int votes[5] = {0}, best = 0;
    for (int r = 0; r < k; r++)
        votes[ds.grade[idx[r]] - 'a']++;
    for (int r = 1; r < k; r++)         /* most votes; among equals, the grade of the nearest */
        if (votes[ds.grade[idx[r]] - 'a'] > votes[ds.grade[idx[best]] - 'a'])
            best = r;
    char g = ds.grade[idx[best]];
    free(idx);
    return g;
}

static void test_predict(void) {
    SECTION("10.1 knn_predict");
    int same = 1;
    for (int i = 0; i < ds.n; i += 97)  /* about 50 rows, spread over the table */
        for (int k = 1; k <= 7; k += 2)
            same &= knn_predict(&ds, i, k) == slow_predict(i, k);
    CHECK(same);
    struct dataset tiny = {.n = 5, .x = calloc(5 * D, sizeof(float)), .grade = "aabbb"};
    for (int i = 0; i < 5; i++)
        tiny.x[i * D] = (float)i;       /* five points on a line: 0 1 2 3 4 */
    CHECK_INT(knn_predict(&tiny, 0, 1), 'a');       /* the nearest to 0 is 1, an a */
    CHECK_INT(knn_predict(&tiny, 2, 2), 'a');       /* 1 (a) and 3 (b) at distance 1: a tie, and 1 is nearer */
    CHECK_INT(knn_predict(&tiny, 4, 3), 'b');       /* 3, 2 (b, b) and 1 (a) */
    free(tiny.x);
}

static void test_parallel(void) {
    SECTION("10.2 knn_parallel");
    long serial = knn_rows(&ds, 0, ds.n, 5);
    printf("knn: %ld of %d grades predicted correctly with k = 5 (%.1f%%)\n", serial, ds.n, 100.0 * serial / ds.n);
    int ts[] = {1, 2, 3, 4, 7};
    for (int t = 0; t < 5; t++)
        CHECK_INT(knn_parallel(&ds, 5, ts[t]), serial);
}

static void test_counters(void) {
    SECTION("10.3 count_mutex");
    CHECK_INT(count_mutex(4, 100000), 400000);
    CHECK_INT(count_mutex(1, 10), 10);
    SECTION("10.4 count_local");
    CHECK_INT(count_local(4, 1000000), 4000000);
    SECTION("10.5 count_atomic");
    CHECK_INT(count_atomic(4, 100000), 400000);
#ifndef __SANITIZE_THREAD__             /* the racy one is wrong on purpose: not under ThreadSanitizer */
    long r = count_racy(4, 1000000);
    printf("count_racy: 4 threads x 1000000 additions gave %ld (%ld lost)\n", r, 4000000 - r);
#endif
}

int main(void) {
    if (load_dataset("../data/products.bin", &ds) < 0) {
        fprintf(stderr, "test_threads: ../data/products.bin is missing (make data)\n");
        return 1;
    }
    CHECK_INT(ds.n, 4799);
    test_predict();
    test_parallel();
    test_counters();
    free_dataset(&ds);
    return report("test_threads");
}
