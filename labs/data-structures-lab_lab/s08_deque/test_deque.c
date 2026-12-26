/* test_deque.c: tests of deque.c (Session 8). */
#include <stdlib.h>
#include <string.h>
#include "labtest.h"
#include "bench.h"
#include "rng.h"
#include "deque.h"

int main(void) {
    Deque d;
    int x = 0;
    dq_init(&d);
    CHECK_INT(dq_pop_front(&d, &x), -1);
    CHECK_INT(dq_pop_back(&d, &x), -1);
    for (int i = 1; i <= 3; i++)
        dq_push_back(&d, i);                       /* 1 2 3 in a buffer of 4 */
    dq_pop_front(&d, &x);
    CHECK_INT(x, 1);
    dq_push_back(&d, 4);
    dq_push_back(&d, 5);                           /* wraps round: buf = 5 2 3 4, head = 1 */
    CHECK_INT(d.cap, 4);
    CHECK_INT(d.head, 1);
    CHECK_INT(d.cap ? d.buf[0] : -1, 5);
    dq_push_back(&d, 6);                           /* full: grows to 8 and unrolls to 2 3 4 5 6 */
    CHECK_INT(d.cap, 8);
    CHECK_INT(d.head, 0);
    CHECK_INT(d.cap ? d.buf[0] : -1, 2);
    CHECK_INT(d.cap >= 4 ? d.buf[3] : -1, 5);
    dq_push_front(&d, 1);                          /* head goes back round to 7 */
    CHECK_INT(d.head, 7);
    CHECK_INT(dq_get(&d, 0, &x), 0);
    CHECK_INT(x, 1);
    CHECK_INT(dq_get(&d, 5, &x), 0);
    CHECK_INT(x, 6);
    CHECK_INT(dq_get(&d, 6, &x), -1);
    dq_pop_back(&d, &x);
    CHECK_INT(x, 6);
    CHECK_INT(d.n, 5);
    dq_free(&d);

    /* 20000 random operations at both ends, compared with an array */
    static int ref[40000];
    int lo = 20000, hi = 20000, bad = 0;           /* ref[lo .. hi-1]; room to grow both ways */
    rng_seed(8);
    for (int t = 0; t < 20000; t++) {
        int op = (int)rng_below(4), v = (int)rng_below(1000);
        if (op == 0) { dq_push_back(&d, v); ref[hi++] = v; }
        else if (op == 1) { dq_push_front(&d, v); ref[--lo] = v; }
        else if (op == 2) { int r = dq_pop_front(&d, &x); bad += lo == hi ? r != -1 : (r != 0 || x != ref[lo++]); }
        else { int r = dq_pop_back(&d, &x); bad += lo == hi ? r != -1 : (r != 0 || x != ref[--hi]); }
    }
    for (int i = lo; i < hi; i++)
        bad += dq_get(&d, (size_t)(i - lo), &x) != 0 || x != ref[i];
    CHECK_INT(bad, 0);
    CHECK_INT(d.n, hi - lo);
    CHECK_INT(d.grows, 7);                         /* the same as deque.py */
    dq_free(&d);

    int a[] = {1, 3, -1, -3, 5, 3, 6, 7}, out[8];
    CHECK_INT(window_max(a, 8, 3, out), 15);       /* 8 pushes and 7 pops; at most 2n = 16 */
    int want[] = {3, 3, 5, 5, 6, 7};
    CHECK(memcmp(out, want, sizeof want) == 0);
    window_max(a, 8, 1, out);
    CHECK(memcmp(out, a, sizeof a) == 0);          /* windows of one element */
    window_max(a, 8, 8, out);
    CHECK_INT(out[0], 7);                          /* one window: the whole array */

    int *b = malloc(5000 * sizeof *b), *o1 = malloc(5000 * sizeof *o1), *o2 = malloc(5000 * sizeof *o2);
    bad = 0;
    long long most = 0;
    rng_seed(18);
    for (int t = 0; t < 100; t++) {
        size_t n = 1 + rng_below(5000), k = 1 + rng_below(n);
        for (size_t i = 0; i < n; i++)
            b[i] = (int)rng_below(100);
        long long ops = window_max(b, n, k, o1);
        window_max_direct(b, n, k, o2);
        bad += memcmp(o1, o2, (n - k + 1) * sizeof *o1) != 0;
        if (ops > (long long)(2 * n)) most++;
    }
    CHECK_INT(bad, 0);                             /* agrees with the direct method */
    CHECK_INT(most, 0);                            /* never more than 2n operations */
    free(b); free(o1); free(o2);
    CHECK_INT(heap_now, 0);
    return report("test_deque");
}
