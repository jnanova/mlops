#include "labtest.h"
typedef struct Node { int value; struct Node *next; } Node;
Node *insert_sorted(Node *head, int value);
Node *delete_value(Node *head, int value);

static int same(const Node *p, const int a[], int n)
{
    for (int i = 0; i < n; i++, p = p->next) {
        if (p == NULL || p->value != a[i]) {
            return 0;
        }
    }
    return p == NULL;
}

static Node *make(const int a[], int n)
{
    Node *head = NULL;
    for (int i = n - 1; i >= 0; i--) {
        Node *p = malloc(sizeof *p);
        if (p == NULL) {
            exit(1);
        }
        p->value = a[i];
        p->next = head;
        head = p;
    }
    return head;
}

static void drop(Node *p)
{
    while (p != NULL) {
        Node *q = p->next;
        free(p);
        p = q;
    }
}

int main(void)
{
    if (STEP("42.1", "insert_sorted")) {
        Node *p = insert_sorted(NULL, 5);
        CHECK(same(p, (const int[]){5}, 1));
        p = insert_sorted(p, 9);
        p = insert_sorted(p, 1);
        p = insert_sorted(p, 7);
        p = insert_sorted(p, 7);
        CHECK(same(p, (const int[]){1, 5, 7, 7, 9}, 5));
        drop(p);
    }
    if (STEP("42.2", "delete_value")) {
        Node *p = make((const int[]){1, 5, 7, 7, 9}, 5);
        p = delete_value(p, 7);
        CHECK(same(p, (const int[]){1, 5, 7, 9}, 4));
        p = delete_value(p, 1);
        CHECK(same(p, (const int[]){5, 7, 9}, 3));
        p = delete_value(p, 9);
        CHECK(same(p, (const int[]){5, 7}, 2));
        p = delete_value(p, 6);
        CHECK(same(p, (const int[]){5, 7}, 2));
        p = delete_value(delete_value(p, 5), 7);
        CHECK(p == NULL);
        CHECK(delete_value(NULL, 3) == NULL);
    }
    return RESULT();
}
