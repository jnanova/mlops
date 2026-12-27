/* times3.c: 0.2 s of computing, 0.2 s inside system calls, 0.2 s asleep */
#include <fcntl.h>
#include <time.h>
#include <unistd.h>

static double cpu(void) {
    struct timespec t;
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &t);      /* processor time of this process: user + system */
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void) {
    double t0 = cpu();
    volatile double x = 0;
    while (cpu() - t0 < 0.2)                          /* user time (cpu() is a system call, made rarely) */
        for (int i = 0; i < 100000; i++)
            x += 1;
    int fd = open("/dev/zero", O_RDONLY);
    char c;
    t0 = cpu();
    while (cpu() - t0 < 0.2)                          /* system time: a read of 1 byte, over and over */
        for (int i = 0; i < 1000; i++)
            if (read(fd, &c, 1) != 1)
                return 1;
    nanosleep(&(struct timespec){0, 200000000}, NULL); /* neither: asleep */
    return 0;
}
