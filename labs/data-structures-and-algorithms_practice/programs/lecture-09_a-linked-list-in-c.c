#include <stdio.h>
#include <stdlib.h>

struct node {
    int value;
    struct node *next;
};

struct node *push_front(struct node *head, int value) {
    struct node *p = malloc(sizeof *p);
    if (p == NULL) {
        perror("malloc");
        exit(1);
    }
    p->value = value;
    p->next = head;          /* first link the new node to the old list */
    return p;                /* then it becomes the head */
}

struct node *reverse(struct node *head) {
    struct node *prev = NULL, *cur = head;
    while (cur != NULL) {
        struct node *nxt = cur->next;
        cur->next = prev;
        prev = cur;
        cur = nxt;
    }
    return prev;
}

void print(const char *label, const struct node *p) {
    printf("%s:", label);
    for (; p != NULL; p = p->next)
        printf(" %d", p->value);
    printf("\n");
}

void free_list(struct node *p) {
    while (p != NULL) {
        struct node *nxt = p->next;    /* read the link before the node is freed */
        free(p);
        p = nxt;
    }
}

int main(void) {
    struct node *head = NULL;
    for (int v = 4; v >= 1; v--)
        head = push_front(head, v);
    print("list", head);
    head = reverse(head);
    print("reversed", head);
    printf("a node takes %zu bytes: %zu for the int, %zu for the pointer, "
           "the rest is padding\n",
           sizeof(struct node), sizeof(int), sizeof(struct node *));
    free_list(head);
    return 0;
}
