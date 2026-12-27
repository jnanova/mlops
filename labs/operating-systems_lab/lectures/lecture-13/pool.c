/* pool.c: eight jobs that each compute for about 0.2 s, run with at most k at a time */
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static void work(void) {                /* about 0.2 s of computation on this computer */
    volatile double x = 0;
    for (long i = 0; i < 70000000; i++)
        x += 1e-9;
    _exit(0);
}

static double sweep(int n, int k) {
    double t0 = now();
    int next = 0, running = 0;
    while (next < n || running > 0) {
        if (next < n && running < k) {
            if (fork() == 0)
                work();
            next++, running++;
        } else if (wait(NULL) > 0) {
            running--;
        }
    }
    return now() - t0;
}

int main(void) {
    printf("one job alone: %.2f s\n", sweep(1, 1));
    double t1 = 0;
    for (int k = 1; k <= 8; k *= 2) {
        double t = sweep(8, k);
        t1 = k == 1 ? t : t1;
        printf("8 jobs, k = %d: %.2f s, %.1f times as fast as k = 1\n", k, t, t1 / t);
    }
    return 0;
}
