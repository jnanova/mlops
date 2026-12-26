/* llist.c: a singly linked list and a doubly linked list with a sentinel (Session 6). */
#include "bench.h"
#include "llist.h"

void sl_init(SList *l) {
    l->head = NULL;
    l->n = 0;
}

int sl_push(SList *l, int x) {
    /* TODO 6.1: Allocate a node, fill it, and make it the new head */
    (void)l; (void)x;
    return -1;
}

int sl_pop(SList *l, int *x) {
    Node *p = l->head;
    if (p == NULL)
        return -1;
    *x = p->val;
    l->head = p->next;
    cfree(p);
    l->n--;
    return 0;
}

Node *sl_find(const SList *l, int x) {
    for (Node *p = l->head; p != NULL; p = p->next)
        if (p->val == x)
            return p;
    return NULL;
}

int sl_delete(SList *l, int x) {
    /* TODO 6.2: Walk with a pointer to the link that points at the current node; unlink and free the node */
    (void)l; (void)x;
    return 0;
}

void sl_reverse(SList *l) {
    /* TODO 6.3: Take the nodes off the front one by one and push them onto a reversed list */
    (void)l;
}

void sl_free(SList *l) {
    /* TODO 6.4: Fix the loop that AddressSanitizer reports as a heap-use-after-free */
    for (Node *p = l->head; p != NULL; p = p->next)
        cfree(p);
    l->head = NULL;
    l->n = 0;
}

void dl_init(DList *l) {
    l->sent.next = l->sent.prev = &l->sent;
    l->n = 0;
}

DNode *dl_insert_after(DList *l, DNode *p, int x) {
    /* TODO 6.5: Allocate the node q, set its two links, then make its neighbours point at it */
    (void)l; (void)p; (void)x;
    return NULL;
}

void dl_remove(DList *l, DNode *p) {
    /* TODO 6.6: Make the two neighbours of p point at each other, then free p */
    (void)l; (void)p;
}

void dl_free(DList *l) {
    DNode *p = l->sent.next;
    while (p != &l->sent) {
        DNode *next = p->next;
        cfree(p);
        p = next;
    }
    dl_init(l);
}
