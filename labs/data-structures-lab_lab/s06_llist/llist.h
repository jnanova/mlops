/* llist.h: a singly linked list and a doubly linked list with a sentinel, of int (Session 6). Nodes are allocated
 * with cmalloc (bench.h), so that the memory of a list can be counted. */
#ifndef LLIST_H
#define LLIST_H
#include <stddef.h>

typedef struct Node {
    int val;
    struct Node *next;
} Node;

typedef struct {
    Node *head;             /* the first node, or NULL for an empty list */
    size_t n;
} SList;

void sl_init(SList *l);
int sl_push(SList *l, int x);          /* adds x at the front; -1 if memory ran out, else 0 */
int sl_pop(SList *l, int *x);          /* removes the first element into *x; -1 if the list is empty */
Node *sl_find(const SList *l, int x);  /* the first node holding x, or NULL */
int sl_delete(SList *l, int x);        /* deletes the first node holding x; 1 if one was deleted, else 0 */
void sl_reverse(SList *l);             /* reverses the list in place, without allocating */
void sl_free(SList *l);                /* frees every node; the list is empty again */

typedef struct DNode {
    int val;
    struct DNode *prev, *next;
} DNode;

typedef struct {
    DNode sent;             /* the sentinel: sent.next is the first node, sent.prev the last; both are &sent when
                               the list is empty, so no pointer is ever NULL */
    size_t n;
} DList;

void dl_init(DList *l);
DNode *dl_insert_after(DList *l, DNode *p, int x);  /* a new node holding x after p (p may be &l->sent);
                                                       returns it, or NULL if memory ran out */
void dl_remove(DList *l, DNode *p);                 /* unlinks the node p (not the sentinel) and frees it */
void dl_free(DList *l);
#endif
