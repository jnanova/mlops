/* forkcost.c: the time of fork for processes with 0, 64 MiB and 1 GiB of memory in use */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void) {
    size_t sizes[] = {0, 64, 1024};
    for (int k = 0; k < 3; k++) {
        size_t n = sizes[k] << 20;
        char *p = n ? malloc(n) : NULL;
        if (n)
            memset(p, 1, n);            /* touch every page, so that it is really there */
        double best = 1e9;
        for (int r = 0; r < 5; r++) {
            double t0 = now();
            pid_t pid = fork();
            if (pid == 0)
                _exit(0);
            double t = now() - t0;      /* the time until fork returned in the parent */
            waitpid(pid, NULL, 0);
            best = t < best ? t : best;
        }
        char *q = n ? malloc(n) : NULL;  /* for comparison: copying the memory once, into pages already there */
        if (n)
            memset(q, 0, n);
        double t0 = now();
        if (n)
            memcpy(q, p, n);
        double copy = now() - t0;
        printf("%4zu MiB in use: fork takes %.3f ms; copying the memory takes %.1f ms%s\n", sizes[k], best * 1e3,
               copy * 1e3, n && q[n - 1] != 1 ? "?" : "");
        free(q);
        free(p);
    }
    return 0;
}
