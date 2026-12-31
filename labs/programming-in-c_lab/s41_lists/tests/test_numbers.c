#include "labtest.h"
#include "list.h"

/* The list a[0], ..., a[n - 1], made without the functions of the students. */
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

static int same(const Node *p, const int a[], int n)
{
    for (int i = 0; i < n; i++, p = p->next) {
        if (p == NULL || p->value != a[i]) {
            return 0;
        }
    }
    return p == NULL;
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
    const int a[4] = {5, 2, 5, 9}, back[4] = {9, 5, 2, 5};
    if (STEP("41.1", "push_front")) {
        Node *p = push_front(NULL, 5);
        CHECK(same(p, a, 1));
        p = push_front(p, 9);
        CHECK(same(p, (const int[]){9, 5}, 2));
        drop(p);
    }
    if (STEP("41.3", "length")) {
        Node *p = make(a, 4);
        CHECK_INT(length(p), 4);
        CHECK_INT(length(NULL), 0);
        drop(p);
    }
    if (STEP("41.4", "find")) {
        Node *p = make(a, 4);
        CHECK(find(p, 5) == p);
        CHECK(find(p, 9) == p->next->next->next);
        CHECK(find(p, 7) == NULL);
        CHECK(find(NULL, 7) == NULL);
        drop(p);
    }
    if (STEP("41.5", "append")) {
        Node *p = NULL;
        for (int i = 0; i < 4; i++) {
            p = append(p, a[i]);
            CHECK(same(p, a, i + 1));
        }
        drop(p);
    }
    if (STEP("41.6", "free_list")) {
        free_list(make(a, 4));
        free_list(NULL);
        CHECK(1);
    }
    if (STEP("41.7", "reverse")) {
        Node *p = reverse(make(a, 4));
        CHECK(same(p, back, 4));
        drop(p);
        CHECK(reverse(NULL) == NULL);
        p = reverse(make(a, 1));
        CHECK(same(p, a, 1));
        drop(p);
    }
    return RESULT();
}
