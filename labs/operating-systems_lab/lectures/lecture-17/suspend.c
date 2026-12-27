/* suspend.c: the parent waits with sigsuspend until the child signals that it is ready */
#include <signal.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>

static volatile sig_atomic_t ready = 0;
static void on_usr1(int sig) { (void)sig; ready = 1; }

int main(void) {
    struct sigaction sa = {0};
    sa.sa_handler = on_usr1;
    sigaction(SIGUSR1, &sa, NULL);
    sigset_t usr1, old;
    sigemptyset(&usr1);
    sigaddset(&usr1, SIGUSR1);
    sigprocmask(SIG_BLOCK, &usr1, &old);        /* block BEFORE the child can send it */
    pid_t pid = fork();
    if (pid == 0) {
        printf("child: loading the model...\n");
        nanosleep(&(struct timespec){0, 100000000}, NULL);
        printf("child: ready, telling the parent\n");
        fflush(stdout);
        kill(getppid(), SIGUSR1);
        _exit(0);
    }
    int waits = 0;
    while (!ready) {
        sigsuspend(&old);                       /* returns -1 with EINTR after the handler has run */
        waits++;
    }
    sigprocmask(SIG_SETMASK, &old, NULL);
    printf("parent: the child is ready (woke %d time)\n", waits);
    return 0;
}
