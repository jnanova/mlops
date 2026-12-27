/* mailbox.c: a buffer of one place between a producer and a consumer, with two condition variables */
#include <pthread.h>
#include <stdio.h>

#define N 20000
static pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t not_full = PTHREAD_COND_INITIALIZER, not_empty = PTHREAD_COND_INITIALIZER;
static int full, value;                 /* the mailbox: guarded by m */
static long waits_put, waits_get;

static void put(int v) {
    pthread_mutex_lock(&m);
    while (full) {                      /* wait until there is room */
        waits_put++;
        pthread_cond_wait(&not_full, &m);
    }
    value = v;
    full = 1;
    pthread_cond_signal(&not_empty);    /* a consumer may be waiting for this */
    pthread_mutex_unlock(&m);
}

static int get(void) {
    pthread_mutex_lock(&m);
    while (!full) {                     /* wait until there is something */
        waits_get++;
        pthread_cond_wait(&not_empty, &m);
    }
    int v = value;
    full = 0;
    pthread_cond_signal(&not_full);     /* a producer may be waiting for room */
    pthread_mutex_unlock(&m);
    return v;
}

static void *consumer(void *arg) {
    long *sum = arg;
    for (int i = 0; i < N; i++)
        *sum += get();
    return NULL;
}

int main(void) {
    pthread_t c;
    long sum = 0;
    pthread_create(&c, NULL, consumer, &sum);
    for (int i = 1; i <= N; i++)
        put(i);
    pthread_join(c, NULL);
    printf("received %d numbers, sum %ld (expected %ld)\n", N, sum, (long)N * (N + 1) / 2);
    printf("the producer waited %ld times, the consumer %ld times\n", waits_put, waits_get);
    return 0;
}
