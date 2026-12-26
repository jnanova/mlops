/* test_probe.c: tests of probe.c (Session 10). */
#include <stdio.h>
#include <string.h>
#include "labtest.h"
#include "bench.h"
#include "rng.h"
#include "probe.h"

int main(void) {
    ProbeTab t;
    heap_reset();
    CHECK_INT(pt_init(&t, 8, 0), 0);                     /* 8 slots, never resized */
    char same[3][16];                                    /* three keys that hash to slot 0 of 8 */
    int found = 0;
    for (int i = 0; found < 3; i++) {
        char k[16];
        sprintf(k, "a%d", i);
        if (home_slot(fnv1a(k), 8) == 0)
            strcpy(same[found++], k);
    }
    CHECK_STR(same[0], "a1");                            /* the same keys as in test_probe.py */
    for (int i = 0; i < 3; i++)
        pt_add(&t, same[i], i + 1);                      /* in slots 0, 1 and 2 */
    CHECK(t.slot[0].key != NULL && strcmp(t.slot[0].key, same[0]) == 0);
    CHECK(t.slot[2].key != NULL && strcmp(t.slot[2].key, same[2]) == 0);
    t.probes = 0;
    CHECK(pt_find(&t, same[2]) != NULL && *pt_find(&t, same[2]) == 3);
    CHECK_INT(t.probes, 6);                              /* two finds of 3 probes each */
    CHECK_INT(pt_delete(&t, same[1]), 1);                /* the middle one: a tombstone in slot 1 */
    CHECK(t.slot[1].key == TOMB);
    CHECK(pt_find(&t, same[2]) != NULL);                 /* found beyond the tombstone */
    CHECK(pt_find(&t, same[1]) == NULL);
    CHECK_INT(pt_delete(&t, same[1]), 0);
    CHECK_INT(t.n, 2);
    CHECK_INT(t.used, 3);
    pt_add(&t, same[1], 5);                              /* reuses the tombstone */
    CHECK(t.slot[1].key != TOMB && strcmp(t.slot[1].key, same[1]) == 0);
    CHECK_INT(t.used, 3);
    CHECK(pt_find(&t, same[1]) != NULL && *pt_find(&t, same[1]) == 5);
    pt_free(&t);
    CHECK_INT(heap_now, 0);

    /* 30000 random adds, deletes and finds of k0 .. k999, compared with an array of counts */
    static long ref[1000];
    int bad = 0;
    char key[16];
    pt_init(&t, 8, 0.5);
    rng_seed(10);
    for (int i = 0; i < 30000; i++) {
        int op = (int)rng_below(3), k = (int)rng_below(1000);
        sprintf(key, "k%d", k);
        if (op == 0) {
            bad += pt_add(&t, key, 1) != ++ref[k];
        } else if (op == 1) {
            bad += pt_delete(&t, key) != (ref[k] > 0);
            ref[k] = 0;
        } else {
            long *c = pt_find(&t, key);
            bad += ref[k] ? (c == NULL || *c != ref[k]) : c != NULL;
        }
        if ((double)t.used > 0.5 * (double)t.m) bad++;  /* the load never passes max_load */
    }
    size_t live = 0;
    for (int k = 0; k < 1000; k++)
        live += ref[k] > 0;
    CHECK_INT(bad, 0);
    CHECK_INT(t.n, live);
    CHECK_INT(t.m, 2048);                                /* the same as probe.py */
    CHECK_INT(t.resizes, 8);
    pt_free(&t);
    CHECK_INT(heap_now, 0);
    return report("test_probe");
}
