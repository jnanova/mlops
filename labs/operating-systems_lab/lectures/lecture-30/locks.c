/* locks.c: 4 million additions to one counter, shared out among T threads, four ways */
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <time.h>

#define TOTAL 4000000
static long counter, each;
static atomic_long acounter;
static pthread_mutex_t mutex = PTHREAD_MUTEX_INITIALIZER;
static atomic_flag spin = ATOMIC_FLAG_INIT;

static void spin_lock(void) {
    while (atomic_flag_test_and_set(&spin))
        ;
}
static void spin_unlock(void) {
    atomic_flag_clear(&spin);
}

static void *with_mutex(void *arg) {
    for (long i = 0; i < each; i++) {
        pthread_mutex_lock(&mutex);
        counter++;
        pthread_mutex_unlock(&mutex);
    }
    return arg;
}
static void *with_spin(void *arg) {
    for (long i = 0; i < each; i++) {
        spin_lock();
        counter++;
        spin_unlock();
    }
    return arg;
}
static void *with_atomic(void *arg) {
    for (long i = 0; i < each; i++)
        atomic_fetch_add(&acounter, 1);
    return arg;
}
static void *with_local(void *arg) {
    volatile long mine = 0;             /* volatile: really count one by one (or the loop becomes one addition) */
    for (long i = 0; i < each; i++)
        mine++;
    pthread_mutex_lock(&mutex);
    counter += mine;                    /* one locked addition per thread */
    pthread_mutex_unlock(&mutex);
    return arg;
}

static double run(void *(*fn)(void *), int nthreads) {      /* milliseconds; checks the total */
    pthread_t t[16];
    struct timespec a, b;
    counter = 0;
    atomic_store(&acounter, 0);
    each = TOTAL / nthreads;
    clock_gettime(CLOCK_MONOTONIC, &a);
    for (int i = 0; i < nthreads; i++)
        pthread_create(&t[i], NULL, fn, NULL);
    for (int i = 0; i < nthreads; i++)
        pthread_join(t[i], NULL);
    clock_gettime(CLOCK_MONOTONIC, &b);
    if (counter + atomic_load(&acounter) != TOTAL)
        printf("wrong total!\n");
    return (b.tv_sec - a.tv_sec) * 1e3 + (b.tv_nsec - a.tv_nsec) * 1e-6;
}

int main(void) {
    printf("threads      mutex   spinlock     atomic   local+once   (milliseconds)\n");
    int ts[] = {1, 2, 4, 8};
    for (int k = 0; k < 4; k++)
        printf("%7d %10.1f %10.1f %10.1f %12.1f\n", ts[k], run(with_mutex, ts[k]), run(with_spin, ts[k]),
               run(with_atomic, ts[k]), run(with_local, ts[k]));
    return 0;
}
