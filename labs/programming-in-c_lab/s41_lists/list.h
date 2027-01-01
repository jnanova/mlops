/* list.h: a linked list of whole numbers. An empty list is NULL. */
#ifndef LIST_H
#define LIST_H

typedef struct Node {
    int value;
    struct Node *next;          /* the next node, or NULL at the end */
} Node;

Node *push_front(Node *head, int value);        /* puts a new node in front; returns the new head */
void print_list(const Node *head);              /* prints the values in one line */
int length(const Node *head);                   /* the number of nodes */
Node *find(Node *head, int value);              /* the first node with this value, or NULL */
Node *append(Node *head, int value);            /* puts a new node at the end; returns the head */
void free_list(Node *head);                     /* gives back all nodes */
Node *reverse(Node *head);                      /* turns the arrows around; returns the new head */

#endif
