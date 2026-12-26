/* test_dynarray.c: tests of dynarray.c (Session 5). */
#include "labtest.h"
#include "bench.h"
#include "rng.h"
#include "dynarray.h"

int main(void) {
    DynArray d;
    int x = 0;
    da_init(&d, GROW_DOUBLE, 0);
    CHECK_INT(da_pop(&d, &x), -1);                 /* empty */
    CHECK_INT(da_get(&d, 0, &x), -1);
    heap_reset();
    int fails = 0;
    for (int i = 1; i <= 1000; i++)
        fails += da_push(&d, i) != 0;
    CHECK_INT(fails, 0);
    CHECK_INT(d.n, 1000);
    CHECK_INT(d.cap, 1024);
    CHECK_INT(d.grows, 11);                        /* capacities 1, 2, 4, ..., 1024 */
    CHECK_INT(d.copies, 1023);                     /* 0 + 1 + 2 + ... + 512 */
    CHECK_INT(heap_now, 1024 * sizeof(int));
    CHECK_INT(da_get(&d, 999, &x), 0);
    CHECK_INT(x, 1000);
    CHECK_INT(da_get(&d, 1000, &x), -1);           /* one past the end */
    CHECK_INT(da_get(&d, (size_t)-1, &x), -1);     /* a "negative" index is a huge size_t */
    CHECK_INT(da_set(&d, 0, 42), 0);
    da_get(&d, 0, &x);
    CHECK_INT(x, 42);
    for (int i = 0; i < 744; i++)
        da_pop(&d, &x);
    CHECK_INT(x, 257);                             /* the last element popped */
    CHECK_INT(d.n, 256);
    CHECK_INT(d.cap, 512);                         /* n = cap / 4: halved */
    CHECK_INT(heap_now, 512 * sizeof(int));
    da_free(&d);
    CHECK_INT(heap_now, 0);

    da_init(&d, GROW_ADD, 100);
    for (int i = 1; i <= 1000; i++)
        da_push(&d, i);
    CHECK_INT(d.cap, 1000);
    CHECK_INT(d.grows, 10);                        /* capacities 100, 200, ..., 1000 */
    CHECK_INT(d.copies, 4500);                     /* 0 + 100 + ... + 900 */
    da_free(&d);

    /* 20000 random operations, compared with a plain array that is big enough */
    static int ref[20000];
    size_t m = 0;
    int bad = 0;
    da_init(&d, GROW_DOUBLE, 0);
    rng_seed(5);
    for (int t = 0; t < 20000; t++) {
        int op = (int)rng_below(10), v = (int)rng_below(1000);
        if (op < 6) {
            da_push(&d, v);
            ref[m++] = v;
        } else if (op < 8) {
            int r = da_pop(&d, &x);
            if (m == 0) bad += r != -1;
            else bad += r != 0 || x != ref[--m];
        } else if (m > 0) {
            size_t i = rng_below(m);
            da_set(&d, i, v);
            ref[i] = v;
            bad += da_get(&d, rng_below(m), &x) != 0;
        }
    }
    for (size_t i = 0; i < m; i++)
        bad += da_get(&d, i, &x) != 0 || x != ref[i];
    CHECK_INT(bad, 0);
    CHECK_INT(d.n, m);
    CHECK_INT(d.grows, 14);                        /* the same as dynarray.py on the same operations */
    da_free(&d);
    return report("test_dynarray");
}
