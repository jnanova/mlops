/* bench_llist.c: memory per element and the time to walk an array and a linked list, with the nodes in the order
 * of allocation and in a shuffled order (Session 6). */
#include <stdio.h>
#include "bench.h"
#include "rng.h"
#include "llist.h"

typedef struct { const int *a; const Node *head; size_t n; long long sum; } Walk;

static void walk_array(void *arg) {
    Walk *w = arg;
    long long s = 0;
    for (size_t i = 0; i < w->n; i++)
        s += w->a[i];
    w->sum = s;
}

static void walk_list(void *arg) {
    Walk *w = arg;
    long long s = 0;
    for (const Node *p = w->head; p != NULL; p = p->next)
        s += p->val;
    w->sum = s;
}

int main(void) {
    printf("bytes per element asked for: array of int %zu, singly linked node %zu, doubly linked node %zu\n\n",
           sizeof(int), sizeof(Node), sizeof(DNode));
    printf("%9s %12s %16s %16s\n", "n", "array ns/el", "list ns/el", "shuffled ns/el");
    size_t sizes[] = {10000, 100000, 1000000, 2000000};
    for (int k = 0; k < 4; k++) {
        size_t n = sizes[k];
        int *a = cmalloc(n * sizeof *a);
        Node **nodes = cmalloc(n * sizeof *nodes);
        for (size_t i = 0; i < n; i++) {
            a[i] = (int)i;
            nodes[i] = cmalloc(sizeof(Node));
            nodes[i]->val = (int)i;
        }
        Walk w = {a, NULL, n, 0};
        double ta = best_of(5, walk_array, &w);
        for (size_t i = 0; i < n; i++)                  /* the nodes linked in the order they were allocated */
            nodes[i]->next = i + 1 < n ? nodes[i + 1] : NULL;
        w.head = nodes[0];
        double tl = best_of(5, walk_list, &w);
        rng_seed(1);
        /* TODO 6.11: Shuffle the array of node pointers (Fisher-Yates, from the end) and link the nodes in that order */
        /* nodes still linked in the order of allocation */
        w.head = nodes[0];
        double ts = best_of(5, walk_list, &w);
        printf("%9zu %12.2f %16.2f %16.2f\n", n, 1e9 * ta / n, 1e9 * tl / n, 1e9 * ts / n);
        for (size_t i = 0; i < n; i++)
            cfree(nodes[i]);
        cfree(nodes);
        cfree(a);
    }
    return 0;
}
