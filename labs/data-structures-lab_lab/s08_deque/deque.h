/* deque.h: a double-ended queue of int in a circular buffer that grows, and the sliding-window maximum (Session 8).
 * A queue is a deque used at two ends only: push_back to join, pop_front to leave. */
#ifndef DEQUE_H
#define DEQUE_H
#include <stddef.h>

typedef struct {
    int *buf;               /* room for cap elements; the deque is buf[head], buf[head+1], ... n of them, */
    size_t cap, head, n;    /* counting on from buf[cap-1] to buf[0] (the buffer is a circle) */
    long long grows;
} Deque;

void dq_init(Deque *d);
void dq_free(Deque *d);
int dq_get(const Deque *d, size_t i, int *x);    /* the i-th element from the front; -1 if out of range */
int dq_push_back(Deque *d, int x);               /* -1 if memory ran out, else 0 */
int dq_push_front(Deque *d, int x);
int dq_pop_front(Deque *d, int *x);              /* -1 if the deque is empty, else 0 */
int dq_pop_back(Deque *d, int *x);

/* out[i] = the largest of a[i .. i+k-1] for i = 0 .. n-k (1 <= k <= n), in O(n) time with a deque of indexes.
 * Returns the number of deque operations (pushes and pops) it made, or -1 if memory ran out. */
long long window_max(const int *a, size_t n, size_t k, int *out);
/* the same by looking at every window: O(nk) */
void window_max_direct(const int *a, size_t n, size_t k, int *out);
#endif
