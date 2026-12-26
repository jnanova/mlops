/* timeout_run.c: runs a program with a time limit (given; it calls run_with_timeout, step 6.5).
 *     ./timeout_run LIMIT GRACE PROGRAM [ARGS...]     for example   ./timeout_run 1 0.5 ./stubborn */
#include "sig.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>

int main(int argc, char **argv) {
    if (argc < 4)
        die("usage: timeout_run LIMIT GRACE PROGRAM [ARGS...]");
    int st;
    double t0 = now_sec();
    int how = run_with_timeout(argv + 3, atof(argv[1]), atof(argv[2]), &st);
    static const char *const words[] = {"ended by itself", "stopped by SIGTERM", "killed with SIGKILL"};
    if (how < 0)
        die("timeout_run: fork");
    printf("timeout_run: %s %s after %.2f s (", argv[3], words[how], now_sec() - t0);
    if (WIFEXITED(st))
        printf("exit status %d)\n", WEXITSTATUS(st));
    else
        printf("signal %d, %s)\n", WTERMSIG(st), strsignal(WTERMSIG(st)));
    return how;
}
