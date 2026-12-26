/* probe.c: open addressing with linear probing and tombstones (Session 10). */
#include <string.h>
#include "bench.h"
#include "probe.h"

char TOMB[] = "<deleted>";

uint64_t fnv1a(const char *s) {
    uint64_t h = 14695981039346656037ULL;
    for (const unsigned char *p = (const unsigned char *)s; *p != '\0'; p++) {
        h ^= *p;
        h *= 1099511628211ULL;
    }
    return h;
}

/* The home slot of a hash value in a table of m slots: the high half of h is folded into the low half first, because
 * the low bits of FNV-1a alone are not mixed well enough for linear probing (the notes show the measurement). */
size_t home_slot(uint64_t h, size_t m) {
    return (size_t)(h ^ (h >> 32)) & (m - 1);
}

int pt_init(ProbeTab *t, size_t m, double max_load) {
    *t = (ProbeTab){ccalloc(m, sizeof(Slot)), m, 0, 0, max_load, 0, 0};
    return t->slot == NULL ? -1 : 0;
}

void pt_free(ProbeTab *t) {
    for (size_t i = 0; i < t->m; i++)
        if (t->slot[i].key != NULL && t->slot[i].key != TOMB)
            cfree(t->slot[i].key);
    cfree(t->slot);
    t->slot = NULL;
    t->m = t->n = t->used = 0;
}

/* The slot of key, or NULL. A tombstone does not stop the search: the key may lie beyond it. */
static Slot *locate(ProbeTab *t, const char *key) {
    /* TODO 10.1: Probe from the home slot one slot at a time; stop at an empty slot; skip tombstones */
    (void)t; (void)key;
    return NULL;
}

long *pt_find(ProbeTab *t, const char *key) {
    Slot *s = locate(t, key);
    return s ? &s->count : NULL;
}

/* Moves the live keys into a table of newm slots; the tombstones are left behind. */
static int resize(ProbeTab *t, size_t newm) {
    /* TODO 10.2: Allocate newm empty slots, re-insert every live key at its first empty slot, free the old slots */
    (void)t; (void)newm;
    return -1;
}

long pt_add(ProbeTab *t, const char *key, long by) {
    Slot *s = locate(t, key);
    if (s == NULL) {
        if (t->max_load > 0 && (double)(t->used + 1) > t->max_load * (double)t->m && resize(t, 2 * t->m) != 0)
            return -1;
        /* TODO 10.3: Probe to the first slot that is empty or a tombstone; put a copy of the key there */
        (void)resize;
        return -1;
    }
    s->count += by;
    return s->count;
}

int pt_delete(ProbeTab *t, const char *key) {
    /* TODO 10.4: Find the key; free its copy and leave a tombstone, so that later keys can still be found */
    (void)t; (void)key;
    return 0;
}

int pt_rehash(ProbeTab *t) {
    return resize(t, t->m);
}
