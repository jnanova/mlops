/* test_heap.c: tests of heap.c (Session 14). The random tests use the same seeds as test_heap.py and must count the
 * same comparisons. */
#include <stdio.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "heap.h"

static int is_heap(const Item *a, size_t n) {          /* every parent is not larger than its children */
    long long c = 0;
    for (size_t i = 1; i < n; i++)
        if (item_less(a[i], a[(i - 1) / 2], &c))
            return 0;
    return 1;
}

static int same_pri(const Item *a, const long long *want, size_t n) {
    for (size_t i = 0; i < n; i++)
        if (a[i].pri != want[i])
            return 0;
    return 1;
}

static void fill(Item *a, const long long *pri, size_t n) {   /* val = the position, so no two items are equal */
    for (size_t i = 0; i < n; i++)
        a[i] = (Item){pri[i], (long long)i};
}

int main(void) {
    long long c = 0;
    Item a[1000], out[1000];

    /* sift_up: the new item 1 at the end climbs to the root */
    long long p1[] = {2, 4, 3, 7, 5, 6, 1};
    fill(a, p1, 7);
    sift_up(a, 6, &c);
    long long w1[] = {1, 4, 2, 7, 5, 6, 3};
    CHECK(same_pri(a, w1, 7));
    CHECK_INT(c, 2);

    /* sift_down: the root 9 sinks along the smaller children */
    long long p2[] = {9, 2, 3, 4, 5, 6, 7};
    fill(a, p2, 7);
    c = 0;
    sift_down(a, 7, 0, &c);
    long long w2[] = {2, 4, 3, 9, 5, 6, 7};
    CHECK(same_pri(a, w2, 7));
    CHECK_INT(c, 4);

    /* build_heap */
    long long p3[] = {5, 3, 8, 1, 9, 2, 7};
    fill(a, p3, 7);
    c = 0;
    build_heap(a, 7, &c);
    long long w3[] = {1, 3, 2, 5, 9, 8, 7};
    CHECK(same_pri(a, w3, 7));
    CHECK_INT(c, 8);
    c = 0;
    build_heap(a, 0, &c);                               /* no items, and one item: nothing to do */
    build_heap(a, 1, &c);
    CHECK_INT(c, 0);

    /* heap_sort: decreasing order */
    fill(a, p3, 7);
    c = 0;
    heap_sort(a, 7, &c);
    long long w4[] = {9, 8, 7, 5, 3, 2, 1};
    CHECK(same_pri(a, w4, 7));

    /* the Heap record: 2000 random pushes and pops (seed 24); every pop must give the smallest item, found by a
     * scan of a plain array */
    Heap h;
    heap_init(&h);
    Item x;
    CHECK_INT(heap_pop(&h, &x), -1);
    Item plain[2000];
    size_t m = 0;
    int bad = 0;
    rng_seed(24);
    for (long long s = 0; s < 2000; s++) {
        if (m == 0 || rng_below(3) != 0) {              /* push two times in three */
            Item y = {(long long)rng_below(1000), s};
            bad += heap_push(&h, y) != 0;
            plain[m++] = y;
        } else {
            size_t j = 0;
            for (size_t i = 1; i < m; i++)
                if (plain[i].pri < plain[j].pri || (plain[i].pri == plain[j].pri && plain[i].val < plain[j].val))
                    j = i;
            bad += heap_pop(&h, &x) != 0 || x.pri != plain[j].pri || x.val != plain[j].val;
            plain[j] = plain[--m];
        }
        if (s % 250 == 249)
            bad += h.n != m || !is_heap(h.a, h.n);
    }
    CHECK_INT(bad, 0);
    CHECK_INT(h.n, m);
    CHECK_INT(h.compares, 14768);                       /* the same as test_heap.py */
    heap_free(&h);

    /* build_heap and heap_sort on 1000 random items (seed 25) */
    rng_seed(25);
    for (size_t i = 0; i < 1000; i++)
        a[i] = (Item){(long long)rng_below(500), (long long)i};
    c = 0;
    build_heap(a, 1000, &c);
    CHECK(is_heap(a, 1000));
    CHECK(c < 2000);                                    /* fewer than 2 comparisons a key */
    CHECK_INT(c, 1872);
    heap_sort(a, 1000, &c);
    bad = 0;
    for (size_t i = 1; i < 1000; i++)
        bad += item_less(a[i - 1], a[i], &c);
    CHECK_INT(bad, 0);

    /* top_k: the 10 largest of 1000 random items (seed 26) are the first 10 after a sort */
    rng_seed(26);
    for (size_t i = 0; i < 1000; i++)
        a[i] = (Item){(long long)rng_below(100000), (long long)i};
    c = 0;
    CHECK_INT(top_k(a, 1000, 10, out, &c), 10);
    CHECK_INT(c, 1266);
    Item b[1000];
    memcpy(b, a, sizeof a);
    heap_sort(b, 1000, &c);
    bad = 0;
    for (size_t i = 0; i < 10; i++)
        bad += out[i].pri != b[i].pri || out[i].val != b[i].val;
    CHECK_INT(bad, 0);
    CHECK_INT(top_k(a, 1000, 0, out, &c), 0);           /* k = 0, and k larger than n */
    CHECK_INT(top_k(a, 3, 5, out, &c), 3);
    CHECK(out[0].pri >= out[1].pri && out[1].pri >= out[2].pri);
    CHECK_INT(heap_now, 0);
    return report("test_heap");
}
