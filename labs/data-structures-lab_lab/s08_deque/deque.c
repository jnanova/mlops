/* deque.c: a deque in a circular buffer that grows, and the sliding-window maximum (Session 8). */
#include "bench.h"
#include "deque.h"

void dq_init(Deque *d) {
    *d = (Deque){NULL, 0, 0, 0, 0};
}

void dq_free(Deque *d) {
    cfree(d->buf);
    dq_init(d);
}

int dq_get(const Deque *d, size_t i, int *x) {
    if (i >= d->n)
        return -1;
    *x = d->buf[(d->head + i) % d->cap];
    return 0;
}

/* Doubles the capacity. The elements are copied in order into buf[0 .. n-1] of the new buffer, so a deque that
 * wrapped round the end of the old buffer is "unrolled", and head becomes 0. */
static int grow(Deque *d) {
    /* TODO 8.1: Allocate twice the room (at least 4), copy the n elements from the front in order, free the old buffer */
    (void)d;
    return -1;
}

int dq_push_back(Deque *d, int x) {
    /* TODO 8.2: Grow if full; the new element goes n places after head, round the circle */
    (void)d; (void)x; (void)grow;
    return -1;
}

int dq_push_front(Deque *d, int x) {
    if (d->n == d->cap && grow(d) != 0)
        return -1;
    d->head = (d->head + d->cap - 1) % d->cap;       /* one step back round the circle; never below 0 */
    d->buf[d->head] = x;
    d->n++;
    return 0;
}

int dq_pop_front(Deque *d, int *x) {
    /* TODO 8.3: Take the element at head and move head one step forward round the circle */
    (void)d; (void)x;
    return -1;
}

int dq_pop_back(Deque *d, int *x) {
    if (d->n == 0)
        return -1;
    *x = d->buf[(d->head + d->n - 1) % d->cap];
    d->n--;
    return 0;
}

long long window_max(const int *a, size_t n, size_t k, int *out) {
    Deque q;                    /* indexes i of a, front to back, with a[i] decreasing: candidates for a maximum */
    dq_init(&q);
    long long ops = 0;
    int i_front = 0, i_back = 0;
    /* TODO 8.4: For each i: drop smaller elements from the back, push i, drop the front if it left the window */
    (void)a; (void)n; (void)k; (void)out; (void)i_front; (void)i_back;
    dq_free(&q);
    return ops;
}

void window_max_direct(const int *a, size_t n, size_t k, int *out) {
    for (size_t i = 0; i + k <= n; i++) {
        int m = a[i];
        for (size_t j = i + 1; j < i + k; j++)
            if (a[j] > m)
                m = a[j];
        out[i] = m;
    }
}
