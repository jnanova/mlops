/* pingpong.c: two processes pass one byte back and forth through two pipes */
#include <sched.h>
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

static void pin(int cpu) {             /* run this process only on processor cpu */
    cpu_set_t set;
    CPU_ZERO(&set);
    CPU_SET(cpu, &set);
    if (sched_setaffinity(0, sizeof set, &set) != 0) {
        perror("sched_setaffinity");
        exit(1);
    }
}

static double rounds(int cpu_parent, int cpu_child, int n) {
    int ab[2], ba[2];                   /* parent to child, child to parent */
    if (pipe(ab) != 0 || pipe(ba) != 0)
        exit(1);
    char c = 'x';
    pid_t pid = fork();
    if (pid == 0) {
        pin(cpu_child);
        for (int i = 0; i < n; i++)
            if (read(ab[0], &c, 1) != 1 || write(ba[1], &c, 1) != 1)
                _exit(1);
        _exit(0);
    }
    pin(cpu_parent);
    double t0 = now();
    for (int i = 0; i < n; i++)
        if (write(ab[1], &c, 1) != 1 || read(ba[0], &c, 1) != 1)
            exit(1);
    double t = now() - t0;
    waitpid(pid, NULL, 0);
    close(ab[0]), close(ab[1]), close(ba[0]), close(ba[1]);
    return t / n * 1e6;                 /* microseconds per round trip */
}

int main(void) {
    enum { N = 100000 };
    printf("same processor:      %.2f us a round trip (2 switches, 4 system calls)\n", rounds(0, 0, N));
    printf("two processors:      %.2f us a round trip (no switch needed)\n", rounds(0, 1, N));
    return 0;
}
