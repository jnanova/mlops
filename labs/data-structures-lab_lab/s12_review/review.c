/* review.c: four practice tasks on Units 1 and 2 (Session 12): a stack with its minimum, two numbers with a given
 * sum, removing the k-th node from the end of a list, and a queue made of two stacks. */
#include <stdint.h>
#include "bench.h"
#include "review.h"

/* ---- 12A: a stack that also gives its minimum ----------------------------------------------------------------- */
void ms_init(MinStack *s) {
    *s = (MinStack){NULL, NULL, 0, 0};
}

void ms_free(MinStack *s) {
    cfree(s->val);
    cfree(s->min);
    ms_init(s);
}

int ms_reserve(MinStack *s, size_t cap) {
    if (cap <= s->cap)
        return 0;
    long long *v = crealloc(s->val, cap * sizeof *v);
    if (v == NULL)
        return -1;
    s->val = v;                                 /* keep the new block even if the second realloc fails */
    long long *m = crealloc(s->min, cap * sizeof *m);
    if (m == NULL)
        return -1;
    s->min = m;
    s->cap = cap;
    return 0;
}

int ms_push(MinStack *s, long long x) {
    /* TODO 12.1: Make room (doubling); store x, and in min the smaller of x and the minimum below it */
    (void)s; (void)x;
    return -1;
}

int ms_pop(MinStack *s, long long *x) {
    if (s->n == 0)
        return -1;
    *x = s->val[--s->n];
    return 0;
}

int ms_min(const MinStack *s, long long *x) {
    if (s->n == 0)
        return -1;
    *x = s->min[s->n - 1];
    return 0;
}

/* ---- 12B: two numbers with a given sum ------------------------------------------------------------------------ */
static size_t im_slot(const IntMap *t, long long key) {
    uint64_t z = (uint64_t)key + 0x9E3779B97F4A7C15ULL;    /* the mixing of SplitMix64: every bit of the key moves
                                                              the low bits that pick the slot */
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return (size_t)((z ^ (z >> 31)) & (t->m - 1));
}

int im_init(IntMap *t, size_t room) {
    size_t m = 8;
    while (m < 2 * room)
        m *= 2;
    t->key = cmalloc(m * sizeof *t->key);
    t->val = cmalloc(m * sizeof *t->val);
    t->used = ccalloc(m, 1);
    t->m = m;
    if (t->key == NULL || t->val == NULL || t->used == NULL) {
        im_free(t);
        return -1;
    }
    return 0;
}

void im_free(IntMap *t) {
    cfree(t->key);
    cfree(t->val);
    cfree(t->used);
    *t = (IntMap){NULL, NULL, NULL, 0};
}

int im_get(const IntMap *t, long long key, size_t *val) {
    for (size_t s = im_slot(t, key); t->used[s]; s = (s + 1) & (t->m - 1))
        if (t->key[s] == key) {
            *val = t->val[s];
            return 1;
        }
    return 0;
}

void im_put(IntMap *t, long long key, size_t val) {
    size_t s = im_slot(t, key);
    while (t->used[s] && t->key[s] != key)
        s = (s + 1) & (t->m - 1);
    if (!t->used[s]) {
        t->used[s] = 1;
        t->key[s] = key;
        t->val[s] = val;
    }
}

int two_sum(const long long *a, size_t n, long long target, size_t *i, size_t *j) {
    /* TODO 12.2: Walk j along a; look for target - a[j] among the values seen so far (a map to their first index) */
    (void)a; (void)n; (void)target; (void)i; (void)j;
    return 0;
}

/* ---- 12C: removing the k-th node from the end of a list ------------------------------------------------------- */
LNode *list_from(const long long *a, size_t n) {
    LNode *head = NULL, **tail = &head;
    for (size_t k = 0; k < n; k++) {
        LNode *p = cmalloc(sizeof *p);
        if (p == NULL) {
            list_free(head);
            return NULL;
        }
        p->val = a[k];
        p->next = NULL;
        *tail = p;
        tail = &p->next;
    }
    return head;
}

size_t list_to(const LNode *h, long long *out, size_t max) {
    size_t n = 0;
    for (; h != NULL; h = h->next, n++)
        if (n < max)
            out[n] = h->val;
    return n;
}

void list_free(LNode *h) {
    while (h != NULL) {
        LNode *next = h->next;
        cfree(h);
        h = next;
    }
}

int remove_kth_from_end(LNode **head, size_t k) {
    /* TODO 12.3: Send a lead pointer k nodes ahead; move it and a link pointer together until the lead falls off; unlink */
    (void)head; (void)k;
    return -1;
}

/* ---- 12D: a queue made of two stacks -------------------------------------------------------------------------- */
int stk_reserve(Stk *s, size_t cap) {
    if (cap <= s->cap)
        return 0;
    long long *p = crealloc(s->data, cap * sizeof *p);
    if (p == NULL)
        return -1;
    s->data = p;
    s->cap = cap;
    return 0;
}

int stk_push(Stk *s, long long x) {
    if (s->n == s->cap && stk_reserve(s, s->cap ? 2 * s->cap : 8) != 0)
        return -1;
    s->data[s->n++] = x;
    return 0;
}

int stk_pop(Stk *s, long long *x) {
    if (s->n == 0)
        return -1;
    *x = s->data[--s->n];
    return 0;
}

void tq_init(TSQueue *q) {
    *q = (TSQueue){{NULL, 0, 0}, {NULL, 0, 0}, 0, 0};
}

void tq_free(TSQueue *q) {
    cfree(q->back.data);
    cfree(q->front.data);
    tq_init(q);
}

int tq_join(TSQueue *q, long long x) {
    return stk_push(&q->back, x);
}

int tq_leave(TSQueue *q, long long *x) {
    /* TODO 12.4: If front is empty, move every value of back onto it (counting the moves); then pop front */
    (void)q; (void)x;
    return -1;
}

size_t tq_size(const TSQueue *q) {
    return q->back.n + q->front.n;
}
