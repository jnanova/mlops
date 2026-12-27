/* pipefull.c: how much a pipe holds, and what happens when nobody reads */
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    int p[2];
    if (pipe(p) < 0) {
        perror("pipe");
        return 1;
    }
    printf("capacity (F_GETPIPE_SZ): %d bytes\n", fcntl(p[1], F_GETPIPE_SZ));
    fcntl(p[1], F_SETFL, O_NONBLOCK);   /* a full pipe makes write fail with EAGAIN instead of waiting */
    char byte = 'x';
    long n = 0;
    while (write(p[1], &byte, 1) == 1)
        n++;
    printf("wrote %ld bytes before the pipe was full (then: %s)\n", n, strerror(errno));

    close(p[0]);                        /* now nobody can ever read */
    pid_t pid = fork();
    if (pid == 0) {                     /* a child writes to a pipe with no reader */
        if (write(p[1], &byte, 1) < 0)
            _exit(1);
        _exit(0);                       /* never reached */
    }
    int st;
    waitpid(pid, &st, 0);
    if (WIFSIGNALED(st))
        printf("a writer with no reader: killed by signal %d (%s)\n", WTERMSIG(st), strsignal(WTERMSIG(st)));
    signal(SIGPIPE, SIG_IGN);           /* with SIGPIPE ignored, write fails instead */
    if (write(p[1], &byte, 1) < 0)
        printf("with SIGPIPE ignored: write fails with %s\n", strerror(errno));
    return 0;
}
