/* rw.c: four readers of a table, each looking for 50 ms: with a mutex and with a readers-writer lock */
#include <pthread.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>

static pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;
static pthread_rwlock_t rw = PTHREAD_RWLOCK_INITIALIZER;

static void *read_with_mutex(void *arg) {
    pthread_mutex_lock(&m);             /* one thread at a time, even though nobody writes */
    usleep(50000);
    pthread_mutex_unlock(&m);
    return arg;
}

static void *read_with_rwlock(void *arg) {
    pthread_rwlock_rdlock(&rw);         /* any number of readers at once; a writer would wait */
    usleep(50000);
    pthread_rwlock_unlock(&rw);
    return arg;
}

static double run(void *(*fn)(void *)) {
    struct timespec a, b;
    pthread_t t[4];
    clock_gettime(CLOCK_MONOTONIC, &a);
    for (int i = 0; i < 4; i++)
        pthread_create(&t[i], NULL, fn, NULL);
    for (int i = 0; i < 4; i++)
        pthread_join(t[i], NULL);
    clock_gettime(CLOCK_MONOTONIC, &b);
    return (b.tv_sec - a.tv_sec) * 1e3 + (b.tv_nsec - a.tv_nsec) * 1e-6;
}

int main(void) {
    printf("4 readers with a mutex:                 %4.0f ms\n", run(read_with_mutex));
    printf("4 readers with a readers-writer lock:   %4.0f ms\n", run(read_with_rwlock));
    return 0;
}
