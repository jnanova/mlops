/* review.h: four practice tasks on Units 1 and 2, each the size of a lab task (Session 12). The helpers
 * marked "given" are written in review.c; the four functions marked "task" are the practice. */
#ifndef REVIEW_H
#define REVIEW_H
#include <stddef.h>

/* ---- 12A: a stack that also gives its minimum in O(1) --------------------------------------------------------- */
typedef struct {
    long long *val;         /* the values, val[0] at the bottom */
    long long *min;         /* min[i] is the smallest of val[0] .. val[i] */
    size_t n, cap;
} MinStack;

void ms_init(MinStack *s);                      /* given */
void ms_free(MinStack *s);                      /* given */
int ms_reserve(MinStack *s, size_t cap);        /* given: room for cap values in both arrays; -1 if memory ran out */
int ms_push(MinStack *s, long long x);          /* task 12.1: -1 if memory ran out, else 0 */
int ms_pop(MinStack *s, long long *x);          /* given: -1 if the stack is empty, else 0 */
int ms_min(const MinStack *s, long long *x);    /* given: the smallest value on the stack; -1 if it is empty */

/* ---- 12B: two numbers with a given sum ------------------------------------------------------------------------ */
/* A map from long long keys to indexes, by open addressing with linear probing (Session 10), made for at most
 * `room` keys; it never grows. */
typedef struct {
    long long *key;
    size_t *val;
    unsigned char *used;
    size_t m;               /* slots: a power of two, at least twice room */
} IntMap;

int im_init(IntMap *t, size_t room);                        /* given: -1 if memory ran out */
void im_free(IntMap *t);                                    /* given */
int im_get(const IntMap *t, long long key, size_t *val);    /* given: 1 and *val if key is in the map, else 0 */
void im_put(IntMap *t, long long key, size_t val);          /* given: adds key -> val; keeps the old value if key is
                                                               there already */

/* task 12.2: finds i < j with a[i] + a[j] == target: the pair with the smallest j, and for that j the smallest i.
 * Returns 1 (with *i and *j), 0 if there is no such pair, or -1 if memory ran out. The values must lie strictly
 * between -2^62 and 2^62, so that target - a[j] cannot overflow. */
int two_sum(const long long *a, size_t n, long long target, size_t *i, size_t *j);

/* ---- 12C: removing the k-th node from the end of a list ------------------------------------------------------- */
typedef struct LNode {
    long long val;
    struct LNode *next;
} LNode;

LNode *list_from(const long long *a, size_t n);             /* given: a new list of a[0] .. a[n-1]; NULL if n is 0
                                                               (or if memory ran out) */
size_t list_to(const LNode *h, long long *out, size_t max); /* given: copies up to max values; returns the length */
void list_free(LNode *h);                                   /* given */

/* task 12.3: removes and frees the k-th node from the end (k = 1 is the last node), in one pass over the list.
 * Returns 0, or -1 (and leaves the list as it was) if k is 0 or the list has fewer than k nodes. */
int remove_kth_from_end(LNode **head, size_t k);

/* ---- 12D: a queue made of two stacks -------------------------------------------------------------------------- */
typedef struct {
    long long *data;
    size_t n, cap;
} Stk;

int stk_reserve(Stk *s, size_t cap);        /* given: room for cap values; -1 if memory ran out */
int stk_push(Stk *s, long long x);          /* given: -1 if memory ran out */
int stk_pop(Stk *s, long long *x);          /* given: -1 if the stack is empty */

typedef struct {
    Stk back;               /* joins are pushed here */
    Stk front;              /* leaves are popped from here; when it is empty, all of back is moved onto it */
    long long moves;        /* the values moved from back to front, in all */
    size_t max_moves;       /* the most values moved by one leave */
} TSQueue;

void tq_init(TSQueue *q);                       /* given */
void tq_free(TSQueue *q);                       /* given */
int tq_join(TSQueue *q, long long x);           /* given: -1 if memory ran out */
int tq_leave(TSQueue *q, long long *x);         /* task 12.4: -1 if the queue is empty (or memory ran out) */
size_t tq_size(const TSQueue *q);               /* given */
#endif
