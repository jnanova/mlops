/* pollkids.c: a parent waits on the pipes of three children at once, with poll and a time limit */
#include <poll.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double t0;
static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static void child(const char *name, int start_ms, int period_ms, int lines, int silent_ms, int fd) {
    usleep(start_ms * 1000);
    for (int k = 1; k <= lines; k++) {
        char msg[32];
        int len = snprintf(msg, sizeof msg, "%s: step %d\n", name, k);
        if (write(fd, msg, (size_t)len) < 0)
            _exit(1);
        if (k < lines)
            usleep(period_ms * 1000);
    }
    usleep(silent_ms * 1000);           /* alive but silent, before it exits */
    _exit(0);
}

int main(void) {
    const char *names[] = {"A", "B", "C"};
    int start[] = {100, 150, 250}, period[] = {100, 200, 0}, lines[] = {4, 2, 1}, silent[] = {0, 0, 1200};
    struct pollfd pfd[3];
    t0 = now();
    for (int i = 0; i < 3; i++) {
        int p[2];
        if (pipe(p) < 0)
            return 1;
        if (fork() == 0) {
            close(p[0]);
            child(names[i], start[i], period[i], lines[i], silent[i], p[1]);
        }
        close(p[1]);
        pfd[i] = (struct pollfd){.fd = p[0], .events = POLLIN};
    }
    for (int open = 3; open > 0;) {
        int ready = poll(pfd, 3, 500);  /* wait for any of the three, for at most 0.5 s */
        if (ready == 0) {
            printf("%.2f s  nothing from anyone for 0.5 s\n", now() - t0);
            continue;
        }
        for (int i = 0; i < 3; i++) {
            if (pfd[i].revents == 0)
                continue;
            char buf[256];
            ssize_t n = read(pfd[i].fd, buf, sizeof buf - 1);
            if (n > 0)
                printf("%.2f s  %.*s", now() - t0, (int)n, buf);
            else {                      /* 0: the child has closed its end (it exited) */
                printf("%.2f s  %s: end of input\n", now() - t0, names[i]);
                close(pfd[i].fd);
                pfd[i].fd = -1;         /* poll ignores a negative descriptor */
                open--;
            }
        }
    }
    while (wait(NULL) > 0)
        ;
    return 0;
}
