/* status.c: children that exit, crash, abort and are killed; the parent decodes each status */
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

static pid_t child(void) {             /* flush first, or each child prints the lines above again */
    fflush(stdout);
    return fork();
}

static void report(const char *what, int st) {
    printf("%-26s status 0x%04x: ", what, (unsigned)st);
    if (WIFEXITED(st))
        printf("exited, code %d\n", WEXITSTATUS(st));
    else if (WIFSIGNALED(st))
        printf("killed by signal %d (%s)%s\n", WTERMSIG(st), strsignal(WTERMSIG(st)),
               WCOREDUMP(st) ? ", core dumped" : "");
    else if (WIFSTOPPED(st))
        printf("stopped by signal %d (%s)\n", WSTOPSIG(st), strsignal(WSTOPSIG(st)));
}

int main(void) {
    struct rlimit no_core = {0, 0};
    setrlimit(RLIMIT_CORE, &no_core);   /* no core files, so that the output is the same everywhere */
    int st;
    if (child() == 0)
        exit(3);
    wait(&st), report("exit(3)", st);
    if (child() == 0)
        exit(300);                      /* only the low 8 bits survive: 300 - 256 */
    wait(&st), report("exit(300)", st);
    if (child() == 0) {
        volatile int *p = NULL;
        *p = 1;                         /* a crash: SIGSEGV */
    }
    wait(&st), report("write through NULL", st);
    if (child() == 0)
        abort();
    wait(&st), report("abort()", st);
    pid_t pid = child();
    if (pid == 0) {
        pause();                        /* waits for a signal for ever */
        _exit(0);
    }
    kill(pid, SIGSTOP);
    waitpid(pid, &st, WUNTRACED), report("stopped by the parent", st);
    kill(pid, SIGKILL);
    waitpid(pid, &st, 0), report("killed by the parent", st);
    return 0;
}
