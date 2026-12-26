/* test_dsu.c: tests of dsu.c (Session 16). The random test uses the same seed as test_dsu.py and must count the same
 * steps. */
#include <stdio.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "dsu.h"

int main(void) {
    DSU d;
    CHECK_INT(dsu_init(&d, 10, 1, 1), 0);
    CHECK_INT(d.sets, 10);
    CHECK_INT(dsu_find(&d, 7), 7);                      /* a singleton is its own root */
    CHECK_INT(dsu_union(&d, 1, 2), 1);
    CHECK_INT(dsu_union(&d, 3, 4), 1);
    CHECK_INT(dsu_union(&d, 2, 4), 1);                  /* the roots 1 and 3 have rank 1: 3 goes under 1 */
    CHECK_INT(dsu_union(&d, 5, 6), 1);
    CHECK(d.parent[2] == 1 && d.parent[4] == 3 && d.parent[3] == 1 && d.parent[6] == 5);
    CHECK(d.rank[1] == 2 && d.rank[3] == 1 && d.rank[5] == 1 && d.rank[2] == 0);
    CHECK_INT(d.sets, 6);
    d.steps = 0;
    CHECK_INT(dsu_find(&d, 4), 1);                      /* 4, 3, 1: two links ... */
    CHECK_INT(d.steps, 2);
    CHECK_INT(d.parent[4], 1);                          /* ... and then 4 points at the root */
    CHECK_INT(dsu_find(&d, 4), 1);
    CHECK_INT(d.steps, 3);
    CHECK_INT(dsu_union(&d, 1, 4), 0);                  /* already one set */
    CHECK_INT(d.sets, 6);
    CHECK_INT(dsu_union(&d, 6, 2), 1);                  /* rank 1 under rank 2, whatever the order */
    CHECK(d.parent[5] == 1 && d.rank[1] == 2);
    CHECK_INT(dsu_height(&d), 2);                       /* 6, 5, 1 */
    dsu_free(&d);

    /* union(i+1, i) for i = 0 .. 998: with neither rule it builds a path; with union by rank, a star */
    for (int v = 0; v < 3; v++) {
        int by_rank = v == 1, compress = v == 2;
        CHECK_INT(dsu_init(&d, 1000, by_rank, compress), 0);
        for (size_t i = 0; i + 1 < 1000; i++)
            dsu_union(&d, i + 1, i);
        CHECK_INT(d.sets, 1);
        CHECK_INT(dsu_height(&d), by_rank ? 1 : 999);
        d.steps = 0;
        CHECK_INT(dsu_find(&d, 0), by_rank ? 1 : 999);
        CHECK_INT(d.steps, by_rank ? 1 : 999);
        CHECK_INT(dsu_height(&d), compress || by_rank ? 1 : 999);   /* compression flattened the path */
        dsu_free(&d);
    }

    /* 3000 random unions and questions on 1000 elements (seed 35) against a model: an array of set names, renamed
     * on every union */
    static int name[1000];
    for (int x = 0; x < 1000; x++)
        name[x] = x;
    CHECK_INT(dsu_init(&d, 1000, 1, 1), 0);
    rng_seed(35);
    int bad = 0;
    for (int s = 0; s < 3000; s++) {
        size_t x = rng_below(1000), y = rng_below(1000);
        if (rng_below(2)) {
            int joined = dsu_union(&d, x, y), a = name[x], b = name[y];
            bad += joined != (a != b);
            for (int z = 0; z < 1000; z++)
                if (name[z] == b)
                    name[z] = a;
        } else {
            bad += (dsu_find(&d, x) == dsu_find(&d, y)) != (name[x] == name[y]);
        }
    }
    CHECK_INT(bad, 0);
    CHECK_INT(d.sets, 58);
    CHECK_INT(d.steps, 4477);                           /* the same as test_dsu.py */
    CHECK(dsu_height(&d) <= 9);                         /* union by rank: at most log2(1000) */
    dsu_free(&d);

    /* the regions of a small image */
    char *img[] = {"##..#", "#..##", "..#..", "####."};
    long label[20], want[20] = {0, 0, -1, -1, 1, 0, -1, -1, 1, 1, -1, -1, 2, -1, -1, 2, 2, 2, 2, -1};
    CHECK_INT(dsu_init(&d, 20, 1, 1), 0);
    CHECK_INT(label_regions(&d, img, 4, 5, label), 3);
    int same = 1;
    for (int i = 0; i < 20; i++)
        same &= label[i] == want[i];
    CHECK(same);
    CHECK_INT(d.sets, 3 + 9);                           /* 3 regions and 9 '.' pixels, each a set of its own */
    dsu_free(&d);
    CHECK_INT(heap_now, 0);
    return report("test_dsu");
}
