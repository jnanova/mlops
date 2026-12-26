/* test_llist.c: tests of llist.c (Session 6). */
#include <string.h>
#include "labtest.h"
#include "bench.h"
#include "rng.h"
#include "llist.h"

/* The values of a singly linked list as a string such as "5 4 3", so that a whole list is one check. */
static const char *sl_str(const SList *l) {
    static char buf[4096];
    char *s = buf;
    buf[0] = '\0';
    for (const Node *p = l->head; p != NULL && s < buf + sizeof buf - 16; p = p->next)
        s += sprintf(s, s == buf ? "%d" : " %d", p->val);
    return buf;
}

/* The same for a doubly linked list, forwards; backwards it must give the same values in reverse. */
static const char *dl_str(const DList *l, int backwards) {
    static char buf[4096];
    char *s = buf;
    buf[0] = '\0';
    const DNode *p = backwards ? l->sent.prev : l->sent.next;
    while (p != &l->sent && s < buf + sizeof buf - 16) {
        s += sprintf(s, s == buf ? "%d" : " %d", p->val);
        p = backwards ? p->prev : p->next;
    }
    return buf;
}

int main(void) {
    SList l;
    int x = 0;
    sl_init(&l);
    heap_reset();
    CHECK_INT(sl_pop(&l, &x), -1);
    for (int i = 1; i <= 5; i++)
        sl_push(&l, i);
    CHECK_STR(sl_str(&l), "5 4 3 2 1");
    CHECK_INT(l.n, 5);
    CHECK_INT(heap_now, 5 * sizeof(Node));          /* 16 bytes a node on a 64-bit machine */
    CHECK(sl_find(&l, 3) != NULL && sl_find(&l, 3)->val == 3);
    CHECK(sl_find(&l, 9) == NULL);
    CHECK_INT(sl_delete(&l, 5), 1);                 /* the head */
    CHECK_INT(sl_delete(&l, 3), 1);                 /* a middle node */
    CHECK_INT(sl_delete(&l, 1), 1);                 /* the last node */
    CHECK_INT(sl_delete(&l, 9), 0);                 /* not there */
    CHECK_STR(sl_str(&l), "4 2");
    CHECK_INT(l.n, 2);
    CHECK_INT(heap_now, 2 * sizeof(Node));          /* the deleted nodes were freed */
    for (int i = 6; i <= 9; i++)
        sl_push(&l, i);
    sl_reverse(&l);
    CHECK_STR(sl_str(&l), "2 4 6 7 8 9");
    CHECK_INT(sl_pop(&l, &x), 0);
    CHECK_INT(x, 2);
    sl_free(&l);
    CHECK_INT(heap_now, 0);
    sl_reverse(&l);                                 /* an empty list */
    CHECK_STR(sl_str(&l), "");
    sl_push(&l, 1);
    sl_reverse(&l);                                 /* one node */
    CHECK_STR(sl_str(&l), "1");
    sl_free(&l);

    DList d;
    dl_init(&d);
    CHECK(d.sent.next == &d.sent && d.sent.prev == &d.sent);
    for (int i = 1; i <= 3; i++)
        dl_insert_after(&d, d.sent.prev, i);        /* at the back */
    dl_insert_after(&d, &d.sent, 0);                /* at the front */
    CHECK_STR(dl_str(&d, 0), "0 1 2 3");
    CHECK_STR(dl_str(&d, 1), "3 2 1 0");
    CHECK_INT(heap_now, 4 * sizeof(DNode));         /* 24 bytes a node */
    dl_remove(&d, d.sent.next->next);               /* the 1 */
    dl_remove(&d, d.sent.next);                     /* the first */
    dl_remove(&d, d.sent.prev);                     /* the last */
    CHECK_STR(dl_str(&d, 0), "2");
    CHECK_STR(dl_str(&d, 1), "2");
    CHECK_INT(d.n, 1);
    dl_remove(&d, d.sent.next);
    CHECK(d.sent.next == &d.sent && d.sent.prev == &d.sent);   /* empty again */

    /* 5000 random insertions and removals, compared with an array */
    static int ref[5000];
    int m = 0, bad = 0;
    rng_seed(6);
    for (int t = 0; t < 5000; t++) {
        int op = (int)rng_below(3);
        if (op < 2 || m == 0) {                     /* insert after the k-th node (k = 0: at the front) */
            int k = (int)rng_below((uint64_t)m + 1), v = (int)rng_below(100);
            DNode *p = &d.sent;
            for (int i = 0; i < k; i++)
                p = p->next;
            dl_insert_after(&d, p, v);
            memmove(ref + k + 1, ref + k, (size_t)(m - k) * sizeof *ref);
            ref[k] = v;
            m++;
        } else {                                    /* remove the k-th node */
            int k = (int)rng_below((uint64_t)m);
            DNode *p = d.sent.next;
            for (int i = 0; i < k; i++)
                p = p->next;
            dl_remove(&d, p);
            memmove(ref + k, ref + k + 1, (size_t)(m - k - 1) * sizeof *ref);
            m--;
        }
    }
    DNode *p = d.sent.next;
    for (int i = 0; i < m; i++, p = p->next)
        bad += p->val != ref[i];
    p = d.sent.prev;
    for (int i = m - 1; i >= 0; i--, p = p->prev)
        bad += p->val != ref[i];
    CHECK_INT(bad, 0);
    CHECK_INT(d.n, m);
    CHECK_INT(m, 1700);                             /* the same as llist.py */
    dl_free(&d);
    CHECK_INT(heap_now, 0);
    return report("test_llist");
}
