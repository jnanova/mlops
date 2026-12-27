/* twolocks.c: two threads take two locks, in opposite orders or (with "ordered") in the same order. The second
 * lock is taken with a time limit (2 s for thread 1, 0.5 s for thread 2), so that a deadlock cannot last. */
#include <errno.h>
#include <pthread.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>

static pthread_mutex_t a = PTHREAD_MUTEX_INITIALIZER, b = PTHREAD_MUTEX_INITIALIZER;
static int ordered;                     /* 1: both threads take a before b */
static char report[2][100];             /* what each thread did: printed by main, in order */

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static int lock_within(pthread_mutex_t *m, int ms) {    /* pthread_mutex_lock, but giving up after ms */
    struct timespec t;
    clock_gettime(CLOCK_REALTIME, &t);
    t.tv_nsec += ms * 1000000L;
    t.tv_sec += t.tv_nsec / 1000000000L;
    t.tv_nsec %= 1000000000L;
    return pthread_mutex_timedlock(m, &t);
}

static void *worker(void *arg) {
    int id = *(int *)arg;               /* 1 or 2 */
    int a_first = ordered || id == 1;
    pthread_mutex_t *first = a_first ? &a : &b, *second = a_first ? &b : &a;
    const char *f = a_first ? "a" : "b", *s = a_first ? "b" : "a";
    pthread_mutex_lock(first);
    usleep(50000);                      /* some work with the first lock held: the other thread runs meanwhile */
    double t0 = now();
    int e = lock_within(second, id == 1 ? 2000 : 500);
    if (e == 0) {
        snprintf(report[id - 1], 100, "thread %d: holds %s, got %s after waiting %.2f s", id, f, s, now() - t0);
        pthread_mutex_unlock(second);
    } else
        snprintf(report[id - 1], 100, "thread %d: holds %s, waited %.2f s for %s, gave up (%s) and let go of %s", id,
                 f, now() - t0, s, e == ETIMEDOUT ? "ETIMEDOUT" : "error", f);
    pthread_mutex_unlock(first);
    return NULL;
}

int main(int argc, char **argv) {
    ordered = argc > 1 && argv[1][0] == 'o';
    pthread_t t1, t2;
    int one = 1, two = 2;
    pthread_create(&t1, NULL, worker, &one);
    pthread_create(&t2, NULL, worker, &two);
    pthread_join(t1, NULL);
    pthread_join(t2, NULL);
    printf("%s\n%s\n", report[0], report[1]);
    return 0;
}
