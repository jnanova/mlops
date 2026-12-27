/* ready.c: a thread waits 0.2 s for data from another, by spinning and then with a condition variable */
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>

static atomic_int flag;                 /* for the spinning wait */
static pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t cv = PTHREAD_COND_INITIALIZER;
static int ready;                       /* for the condition variable: guarded by m */

static double cpu_ms(void) {            /* processor time used by the calling thread */
    struct timespec t;
    clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t);
    return t.tv_sec * 1e3 + t.tv_nsec * 1e-6;
}

static void *spin_waiter(void *arg) {
    double t0 = cpu_ms();
    while (!atomic_load(&flag))
        ;                               /* ask again, and again, and again */
    printf("spinning waiter:  used %6.1f ms of processor time to wait\n", cpu_ms() - t0);
    return arg;
}

static void *cond_waiter(void *arg) {
    double t0 = cpu_ms();
    pthread_mutex_lock(&m);
    while (!ready)                      /* the condition, tested under the mutex, in a loop */
        pthread_cond_wait(&cv, &m);     /* unlocks m, sleeps; locks m again before returning */
    pthread_mutex_unlock(&m);
    printf("condition waiter: used %6.1f ms of processor time to wait\n", cpu_ms() - t0);
    return arg;
}

int main(void) {
    pthread_t t;
    pthread_create(&t, NULL, spin_waiter, NULL);
    usleep(200000);                     /* the data take 0.2 s to prepare */
    atomic_store(&flag, 1);
    pthread_join(t, NULL);

    pthread_create(&t, NULL, cond_waiter, NULL);
    usleep(200000);
    pthread_mutex_lock(&m);
    ready = 1;                          /* change the condition under the mutex... */
    pthread_cond_signal(&cv);           /* ...and wake a waiter */
    pthread_mutex_unlock(&m);
    pthread_join(t, NULL);
    return 0;
}
