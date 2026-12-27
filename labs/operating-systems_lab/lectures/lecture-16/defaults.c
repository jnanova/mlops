/* defaults.c: a child that just waits receives a signal; the parent reports what happened to it */
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static void try(int sig) {
    pid_t pid = fork();
    if (pid == 0) {
        for (;;)
            pause();                    /* waits for signals for ever */
    }
    nanosleep(&(struct timespec){0, 20000000}, NULL);        /* let the child start */
    kill(pid, sig);
    nanosleep(&(struct timespec){0, 20000000}, NULL);
    int st;
    pid_t r = waitpid(pid, &st, WNOHANG | WUNTRACED);
    printf("%-8s (%2d): ", sigabbrev_np(sig), sig);
    if (r == 0)
        printf("nothing happened: the child still runs\n");
    else if (WIFSIGNALED(st))
        printf("terminated%s\n", WCOREDUMP(st) ? ", core dumped" : "");
    else if (WIFSTOPPED(st))
        printf("stopped\n");
    kill(pid, SIGKILL);                 /* clean up: SIGKILL ends it whatever it is doing */
    waitpid(pid, &st, 0);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);   /* unbuffered: nothing to copy into the children */
    setrlimit(RLIMIT_CORE, &(struct rlimit){0, 0});           /* no core files */
    int sigs[] = {SIGTERM, SIGINT, SIGHUP, SIGUSR1, SIGPIPE, SIGALRM, SIGQUIT, SIGSEGV, SIGCHLD, SIGWINCH, SIGTSTP,
                  SIGSTOP, SIGKILL};
    for (size_t i = 0; i < sizeof sigs / sizeof sigs[0]; i++)
        try(sigs[i]);
    return 0;
}
