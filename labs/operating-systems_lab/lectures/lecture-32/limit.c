/* limit.c: six jobs, at most two at a time: a counting semaphore as a limit */
#include <pthread.h>
#include <semaphore.h>
#include <stdatomic.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>

static sem_t slots;                     /* how many more jobs may start now */
static atomic_int inside, most;         /* jobs running now, and the most ever at once */

static void *job(void *arg) {
    sem_wait(&slots);                   /* take a slot; wait while there is none */
    int now = atomic_fetch_add(&inside, 1) + 1;
    int m = atomic_load(&most);
    while (now > m && !atomic_compare_exchange_weak(&most, &m, now))
        ;                               /* most = max(most, now), atomically */
    usleep(50000);                      /* the job: 50 ms (a download, a call to a model) */
    atomic_fetch_sub(&inside, 1);
    sem_post(&slots);                   /* give the slot back */
    return arg;
}

int main(void) {
    struct timespec a, b;
    pthread_t t[6];
    sem_init(&slots, 0, 2);             /* 0: shared by the threads of this process; 2 slots */
    clock_gettime(CLOCK_MONOTONIC, &a);
    for (int i = 0; i < 6; i++)
        pthread_create(&t[i], NULL, job, NULL);
    for (int i = 0; i < 6; i++)
        pthread_join(t[i], NULL);
    clock_gettime(CLOCK_MONOTONIC, &b);
    printf("6 jobs of 50 ms, at most %d at once, in %.0f ms\n", atomic_load(&most),
           (b.tv_sec - a.tv_sec) * 1e3 + (b.tv_nsec - a.tv_nsec) * 1e-6);
    sem_destroy(&slots);
    return 0;
}
