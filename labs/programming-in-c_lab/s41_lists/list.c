/* list.c: the functions of list.h. */
#include <stdio.h>
#include <stdlib.h>
#include "list.h"

/* A new node on the heap. The program stops if there is no memory. */
static Node *new_node(int value, Node *next)
{
    Node *p = malloc(sizeof *p);
    if (p == NULL) {
        fprintf(stderr, "list: no memory\n");
        exit(1);
    }
    p->value = value;
    p->next = next;
    return p;
}

Node *push_front(Node *head, int value)
{
    /* TODO 41.1: what must the new node point to, and what is the new head? */
    (void)value; (void)new_node; return head;
}

void print_list(const Node *head)
{
    /* TODO 41.2: walk with a pointer from node to node until it is NULL; put -> between the values */
    (void)head;
}

int length(const Node *head)
{
    /* TODO 41.3: the same walk, with a counter; in find, the walk may end early */
    (void)head; return -1;
}

Node *find(Node *head, int value)
{
    /* TODO 41.4: return the address of the node */
    (void)value; return head;
}

Node *append(Node *head, int value)
{
    /* TODO 41.5: an empty list is a special case; otherwise walk to the last node */
    (void)value; return head;
}

void free_list(Node *head)
{
    /* TODO 41.6: keep the address of the next node before you give a node back */
    (void)head;
}

Node *reverse(Node *head)
{
    /* TODO 41.7: take the nodes off one by one, and put each one in front of the result */
    return head;
}
