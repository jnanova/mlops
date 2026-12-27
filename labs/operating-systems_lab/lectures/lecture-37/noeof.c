/* noeof.c: the same child, but it forgets to close its own copy of the write end */
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static void on_alarm(int sig) {
    (void)sig;
    static const char msg[] = "child: still waiting after 1 s: no end of the input, because I hold a write end\n";
    if (write(1, msg, sizeof msg - 1) < 0)
        _exit(2);
    _exit(1);
}

int main(void) {
    int p[2];
    if (pipe(p) < 0) {
        perror("pipe");
        return 1;
    }
    pid_t pid = fork();
    if (pid == 0) {
        signal(SIGALRM, on_alarm);
        alarm(1);                       /* a watchdog, for the demonstration */
        char buf[64];
        ssize_t n, total = 0;
        while ((n = read(p[0], buf, sizeof buf)) > 0)   /* p[1] is still open, here in the reader itself */
            total += n;
        printf("child: %zd bytes, end of input\n", total);
        fflush(stdout);
        _exit(0);
    }
    close(p[0]);
    if (write(p[1], "batch 1 is ready\n", 17) != 17)
        perror("write");
    close(p[1]);                        /* the parent's copy is closed, but the child's is not */
    int st;
    waitpid(pid, &st, 0);
    printf("parent: the child exited with status %d\n", WEXITSTATUS(st));
    return 0;
}
