/* probe.h: a hash table of strings with open addressing and linear probing, with deletion by tombstones
 * (Session 10). Each key has a count, as in the table of Session 9. */
#ifndef PROBE_H
#define PROBE_H
#include <stddef.h>
#include <stdint.h>

typedef struct {
    char *key;              /* NULL: empty; TOMB: a deleted key used to be here; else a copy of the key */
    long count;
} Slot;

extern char TOMB[];         /* the address of this array marks a tombstone; it is never a real key */

typedef struct {
    Slot *slot;             /* m slots; m is a power of 2, so x % m is x & (m - 1) */
    size_t m;
    size_t n;               /* live keys */
    size_t used;            /* live keys + tombstones: the slots that are not empty */
    double max_load;        /* the table doubles (and drops its tombstones) before used would pass max_load * m;
                               0 means: never resize (for experiments) */
    long long probes;       /* slots looked at by searches: find, and the search that add and delete begin with */
    long long resizes;
} ProbeTab;

uint64_t fnv1a(const char *s);                     /* the hash of Session 9 */
size_t home_slot(uint64_t h, size_t m);            /* the first slot to probe for the hash value h */

int pt_init(ProbeTab *t, size_t m, double max_load);   /* m a power of 2; -1 if memory ran out */
void pt_free(ProbeTab *t);
long *pt_find(ProbeTab *t, const char *key);       /* the count of key, or NULL */
long pt_add(ProbeTab *t, const char *key, long by);  /* as ct_add of Session 9; -1 if memory ran out or full */
int pt_delete(ProbeTab *t, const char *key);       /* 1 if key was deleted, 0 if it was not there */
int pt_rehash(ProbeTab *t);                        /* rebuilds the table at the same size: drops the tombstones */
#endif
