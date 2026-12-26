/* test_sched.c: tests of sched.c (Session 21). The random tests use the same seeds as test_sched.py and must find
 * the same totals. */
#include <stdio.h>
#include "labtest.h"
#include "rng.h"
#include "sched.h"

/* 1 if the requests with the ids ids[0..k-1] (ids index r) are in order of time and pairwise compatible */
static int compatible(const Request *r, const int *ids, size_t k) {
    for (size_t i = 1; i < k; i++)
        if (r[ids[i]].start < r[ids[i - 1]].end)
            return 0;
    return 1;
}

int main(void) {
    /* the eleven requests a to k of Lecture 31 (and of CLRS): earliest finish takes a, d, h and k */
    int s[] = {1, 3, 0, 5, 3, 5, 6, 7, 8, 2, 12}, f[] = {4, 5, 6, 7, 9, 9, 10, 11, 12, 14, 16};
    Request r[64], c[64];
    int out[64];
    for (int i = 0; i < 11; i++)
        r[i] = (Request){s[i], f[i], i};
    for (int i = 0; i < 11; i++)
        c[i] = r[i];
    size_t k = schedule(c, 11, out);
    CHECK_INT(k, 4);
    CHECK(out[0] == 0 && out[1] == 3 && out[2] == 7 && out[3] == 10);
    CHECK_INT(schedule_brute(r, 11), 4);

    /* no requests; one; five equal ones; three back to back, which are compatible because the intervals are
       half-open; one long request over three short ones */
    CHECK_INT(schedule(c, 0, out), 0);
    c[0] = (Request){5, 9, 0};
    CHECK_INT(schedule(c, 1, out), 1);
    for (int i = 0; i < 5; i++)
        c[i] = (Request){0, 10, i};
    CHECK_INT(schedule(c, 5, out), 1);
    CHECK_INT(out[0], 0);
    for (int i = 0; i < 3; i++)
        c[i] = (Request){i, i + 1, i};
    CHECK_INT(schedule(c, 3, out), 3);
    c[0] = (Request){0, 30, 0};
    for (int i = 1; i < 4; i++)
        c[i] = (Request){10 * i - 9, 10 * i - 1, i};
    CHECK_INT(schedule(c, 4, out), 3);
    CHECK(out[0] == 1 && out[1] == 2 && out[2] == 3);

    /* 300 random sets of 1 to 14 requests (seed 80): the schedule is compatible and as large as the search finds */
    rng_seed(80);
    long long total = 0;
    int bad = 0;
    for (int t = 0; t < 300; t++) {
        size_t n = 1 + rng_below(14);
        for (size_t i = 0; i < n; i++) {
            int st = (int)rng_below(40);
            r[i] = (Request){st, st + 1 + (int)rng_below(12), (int)i};
        }
        for (size_t i = 0; i < n; i++)
            c[i] = r[i];
        k = schedule(c, n, out);
        if (!compatible(r, out, k) || k != schedule_brute(r, n))
            bad++;
        total += (long long)k;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 1164);
    return report("test_sched");
}
