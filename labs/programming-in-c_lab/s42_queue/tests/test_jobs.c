#include <stdbool.h>
#include "labtest.h"
typedef struct Node { int job, seconds; struct Node *next; } Node;
typedef struct { Node *first, *last; } Queue;
void enqueue(Queue *q, int job, int seconds);
bool dequeue(Queue *q, int *job, int *seconds);

int main(void)
{
    Queue q = {NULL, NULL};
    int j = 0, s = 0;
    if (STEP("42.3", "enqueue")) {
        enqueue(&q, 1, 10);
        CHECK(q.first != NULL && q.first == q.last && q.first->next == NULL);
        enqueue(&q, 2, 20);
        enqueue(&q, 3, 30);
        CHECK(q.first != q.last && q.last->job == 3 && q.last->next == NULL);
        CHECK(q.first->next->seconds == 20 && q.first->next->next == q.last);
        while (q.first != NULL) {
            Node *n = q.first->next;
            free(q.first);
            q.first = n;
        }
        q.last = NULL;
    }
    if (STEP("42.4", "dequeue")) {
        Node *a = malloc(sizeof *a), *b = malloc(sizeof *b);
        if (a == NULL || b == NULL) {
            return 1;
        }
        *a = (Node){1, 10, b};
        *b = (Node){2, 20, NULL};
        q.first = a;
        q.last = b;
        CHECK(dequeue(&q, &j, &s) && j == 1 && s == 10);
        CHECK(q.first == b && q.last == b);
        CHECK(dequeue(&q, &j, &s) && j == 2 && s == 20);
        CHECK(q.first == NULL && q.last == NULL);
        CHECK(!dequeue(&q, &j, &s));
    }
    return RESULT();
}
