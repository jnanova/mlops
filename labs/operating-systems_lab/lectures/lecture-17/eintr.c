/* eintr.c: a read on an empty pipe, interrupted by SIGALRM after 0.1 s; with and without SA_RESTART */
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static void on_alarm(int sig) { (void)sig; }

static void try(int flags) {
    struct sigaction sa = {0};
    sa.sa_handler = on_alarm;
    sa.sa_flags = flags;
    sigaction(SIGALRM, &sa, NULL);
    int p[2];
    if (pipe(p) != 0)
        return;
    pid_t pid = fork();
    if (pid == 0) {                     /* the writer: a byte after 0.3 s */
        nanosleep(&(struct timespec){0, 300000000}, NULL);
        if (write(p[1], "x", 1) != 1)
            _exit(1);
        _exit(0);
    }
    struct itimerval t = {{0, 0}, {0, 100000}};    /* SIGALRM once, after 0.1 s */
    setitimer(ITIMER_REAL, &t, NULL);
    char c;
    ssize_t n = read(p[0], &c, 1);
    if (n < 0)
        printf("%-12s read returned -1, errno %s: the read gave up at the signal\n",
               flags ? "SA_RESTART:" : "no flags:", strerrorname_np(errno));
    else
        printf("%-12s read returned %zd ('%c'): restarted after the signal, it waited for the data\n",
               flags ? "SA_RESTART:" : "no flags:", n, c);
    waitpid(pid, NULL, 0);
    close(p[0]), close(p[1]);
}

int main(void) {
    try(0);
    try(SA_RESTART);
    return 0;
}
