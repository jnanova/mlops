/* sb.c: the store-buffer test: can both threads read 0? */
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>

#define ROUNDS 1000000
#ifndef ORDER
#define ORDER memory_order_relaxed      /* or memory_order_seq_cst: chosen when compiling, with -DORDER=... */
#endif
static _Alignas(64) atomic_int x;       /* each on a cache line of its own */
static _Alignas(64) atomic_int y;
static _Alignas(64) atomic_int round_no;
static _Alignas(64) atomic_int arrived;
static int r1, r2;

static void wait_for_round(int k, unsigned *seed) {     /* spin until main starts round k, then a little more */
    while (atomic_load(&round_no) != k)
        ;
    for (volatile int d = rand_r(seed) % 8; d > 0; d--)     /* a random short delay, so that the two threads */
        ;                                                   /* sometimes reach their stores at the same moment */
}

static void *thread_a(void *arg) {
    (void)arg;
    unsigned seed = 1;
    for (int k = 1; k <= ROUNDS; k++) {
        wait_for_round(k, &seed);
        atomic_store_explicit(&x, 1, ORDER);
        r1 = atomic_load_explicit(&y, ORDER);
        atomic_fetch_add(&arrived, 1);
    }
    return NULL;
}

static void *thread_b(void *arg) {
    (void)arg;
    unsigned seed = 2;
    for (int k = 1; k <= ROUNDS; k++) {
        wait_for_round(k, &seed);
        atomic_store_explicit(&y, 1, ORDER);
        r2 = atomic_load_explicit(&x, ORDER);
        atomic_fetch_add(&arrived, 1);
    }
    return NULL;
}

int main(void) {
    pthread_t a, b;
    pthread_create(&a, NULL, thread_a, NULL);
    pthread_create(&b, NULL, thread_b, NULL);
    long both_zero = 0;
    for (int k = 1; k <= ROUNDS; k++) {
        atomic_store(&x, 0);
        atomic_store(&y, 0);
        atomic_store(&arrived, 0);
        atomic_store(&round_no, k);     /* go */
        while (atomic_load(&arrived) != 2)
            ;
        both_zero += r1 == 0 && r2 == 0;
    }
    pthread_join(a, NULL);
    pthread_join(b, NULL);
    printf("%s: both threads read 0 in %ld of %d rounds\n", ORDER == memory_order_seq_cst ? "seq_cst" : "relaxed",
           both_zero, ROUNDS);
    return 0;
}
