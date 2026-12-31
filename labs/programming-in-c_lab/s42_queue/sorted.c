/* sorted.c: a list that is always in rising order.    Input: +5 inserts 5, -5 deletes it. */
#include <stdio.h>
#include <stdlib.h>

typedef struct Node {
    int value;
    struct Node *next;
} Node;

/* Inserts the value at its place in a list in rising order, and returns the head. */
Node *insert_sorted(Node *head, int value)
{
    /* TODO 42.1: the new node goes in front, or after the last node with a smaller value */
    (void)value; return head;
}

/* Deletes the first node with this value, if there is one, and returns the head. */
Node *delete_value(Node *head, int value)
{
    /* TODO 42.2: walk with two pointers: p looks for the value, and before stays one node back */
    (void)value; return head;
}

int main(void)
{
    Node *head = NULL;
    char sign;
    int x;

    while (scanf(" %c%d", &sign, &x) == 2) {
        head = sign == '+' ? insert_sorted(head, x) : delete_value(head, x);
        for (Node *p = head; p != NULL; p = p->next) {
            printf("%d ", p->value);
        }
        printf("\n");
    }
    while (head != NULL) {
        Node *next = head->next;
        free(head);
        head = next;
    }
    return 0;
}
