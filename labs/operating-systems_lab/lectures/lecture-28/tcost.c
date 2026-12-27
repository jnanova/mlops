/* tcost.c: the cost of starting and ending a thread, and a process (small, then with 256 MiB of memory) */
#include <pthread.h>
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

static void *nothing(void *arg) {
    return arg;
}

static double us_thread(int n) {        /* microseconds for one pthread_create and pthread_join */
    double t0 = now();
    for (int i = 0; i < n; i++) {
        pthread_t t;
        pthread_create(&t, NULL, nothing, NULL);
        pthread_join(t, NULL);
    }
    return (now() - t0) / n * 1e6;
}

static double us_process(int n) {       /* microseconds for one fork, _exit and waitpid */
    double t0 = now();
    for (int i = 0; i < n; i++) {
        pid_t p = fork();
        if (p == 0)
            _exit(0);
        waitpid(p, NULL, 0);
    }
    return (now() - t0) / n * 1e6;
}

int main(void) {
    double th = us_thread(2000), small = us_process(500);
    char *big = malloc(256 << 20);
    for (long i = 0; i < 256L << 20; i += 4096)
        big[i] = 1;                     /* now the process has 256 MiB of memory in use, like a loaded model */
    double large = us_process(100);
    printf("a thread, created and joined:          %7.1f us\n", th);
    printf("a process of 2 MiB, forked and waited: %7.1f us  (%3.0f times a thread)\n", small, small / th);
    printf("a process of 256 MiB, the same:        %7.1f us  (%3.0f times a thread)\n", large, large / th);
    free(big);
    return 0;
}
