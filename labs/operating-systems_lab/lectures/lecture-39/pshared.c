/* pshared.c: four processes add to one counter in shared memory: with no lock, with a process-shared mutex,
 * and with an atomic */
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define EACH 1000000
struct shared {
    pthread_mutex_t m;                  /* lives in the shared memory, like the counters it guards */
    long plain, locked;
    atomic_long atomic;
};

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void) {
    struct shared *s = mmap(NULL, sizeof *s, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    if (s == MAP_FAILED) {
        perror("mmap");
        return 1;
    }
    pthread_mutexattr_t a;
    pthread_mutexattr_init(&a);
    pthread_mutexattr_setpshared(&a, PTHREAD_PROCESS_SHARED);  /* without this, a mutex works only for threads */
    pthread_mutex_init(&s->m, &a);
    const char *names[] = {"no lock", "a process-shared mutex", "an atomic"};
    for (int how = 0; how < 3; how++) {
        double t0 = now();
        for (int p = 0; p < 4; p++)
            if (fork() == 0) {
                for (int i = 0; i < EACH; i++)
                    if (how == 0)
                        (*(volatile long *)&s->plain)++;        /* load, add, store: updates are lost */
                    else if (how == 1) {
                        pthread_mutex_lock(&s->m);
                        s->locked++;
                        pthread_mutex_unlock(&s->m);
                    } else
                        atomic_fetch_add(&s->atomic, 1);
                _exit(0);
            }
        while (wait(NULL) > 0)
            ;
        long got = how == 0 ? s->plain : how == 1 ? s->locked : atomic_load(&s->atomic);
        printf("%-24s %7ld of %d in %4.0f ms\n", names[how], got, 4 * EACH, (now() - t0) * 1e3);
    }
    return 0;
}
