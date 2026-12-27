/* durable.c: what fsync costs: 100 small saves, without it and with it */
#include <fcntl.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static double saves(int sync) {
    double t0 = now();
    for (int i = 0; i < 100; i++) {
        int fd = open("summary.tmp", O_WRONLY | O_CREAT | O_TRUNC, 0644);
        if (fd < 0 || write(fd, "grade e: 2319 products\n", 23) != 23)
            return -1;
        if (sync && fsync(fd) < 0)      /* wait until the bytes are on the disk */
            return -1;
        close(fd);
        if (rename("summary.tmp", "summary.txt") < 0)
            return -1;
    }
    return (now() - t0) / 100;
}

int main(void) {
    printf("save without fsync: %8.1f us\n", saves(0) * 1e6);
    printf("save with fsync:    %8.1f us\n", saves(1) * 1e6);
    unlink("summary.txt");
    return 0;
}
