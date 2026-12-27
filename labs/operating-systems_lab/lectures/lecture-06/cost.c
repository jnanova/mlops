/* cost.c: what a system call costs, against a function call */
#include <stdio.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

__attribute__((noinline)) static long plain(long x) { return x + 1; }

int main(void) {
    enum { N = 1000000 };
    long s = 0;
    double t0 = now();
    for (int i = 0; i < N; i++)
        s += plain(i);
    double t1 = now();
    for (int i = 0; i < N; i++)
        s += syscall(SYS_getppid);      /* a real trap into the kernel every time */
    double t2 = now();
    for (int i = 0; i < N; i++)
        s += time(NULL);                /* served by the vDSO: no trap */
    double t3 = now();
    printf("function call   %6.1f ns\n", (t1 - t0) / N * 1e9);
    printf("getppid         %6.1f ns\n", (t2 - t1) / N * 1e9);
    printf("time (vDSO)     %6.1f ns\n", (t3 - t2) / N * 1e9);
    return s == 42;                     /* use s, so that no loop is removed */
}
