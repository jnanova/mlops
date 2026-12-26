/* supervisor.c: five workers under the supervisor for 2.5 seconds, then a shutdown (given).
 *     ./supervisor [EVENTS.csv]
 *   A  runs 40 steps                      B  crashes at step 10, the first time
 *   C  hangs at step 15, the first time   D  wants 200 MB, with a limit of 100 MB
 *   E  ignores SIGTERM, and runs on and on */
#include "super.h"
#include "labutil.h"
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>

int main(int argc, char **argv) {
    struct child c[] = {
        {.name = "A", .argv = (char *[]){"./hbworker", "A", NULL}},
        {.name = "B", .argv = (char *[]){"./hbworker", "B", "--crash-at", "10", NULL}},
        {.name = "C", .argv = (char *[]){"./hbworker", "C", "--hang-at", "15", NULL}},
        {.name = "D", .argv = (char *[]){"./hbworker", "D", "--alloc", "200", NULL}, .mem_limit_mb = 100},
        {.name = "E", .argv = (char *[]){"./hbworker", "E", "--steps", "1000", "--stubborn", NULL}},
    };
    int n = (int)(sizeof c / sizeof c[0]);
    set_children(c);
    for (int i = 0; i < n; i++)
        if (start_child(&c[i]) < 0)
            die("supervisor: cannot start %s", c[i].name);
    while (now_sec() - t_zero < 2.5) {
        poll_children(c, n, 50);
        check_silence(c, n, 0.5);
        reap_and_restart(c, n, 2);
    }
    shutdown_all(c, n, 0.5);
    printf("%-4s %6s %8s  %s\n", "", "beats", "restarts", "how it ended");
    for (int i = 0; i < n; i++) {
        int st = c[i].status;
        printf("%-4s %6d %8d  %s", c[i].name, c[i].beats, c[i].restarts,
               c[i].state == DONE ? "done" : "failed");
        if (WIFEXITED(st))
            printf(", exit status %d\n", WEXITSTATUS(st));
        else
            printf(", killed by signal %d (%s)\n", WTERMSIG(st), strsignal(WTERMSIG(st)));
    }
    printf("%d events in %.2f s\n", nevents, now_sec() - t_zero);
    if (argc > 1) {
        FILE *f = fopen(argv[1], "w");
        if (f == NULL)
            die("supervisor: %s", argv[1]);
        fprintf(f, "t,child,name,what\n");
        for (int i = 0; i < nevents; i++)
            fprintf(f, "%.4f,%d,%s,%s\n", events[i].t, events[i].child, c[events[i].child].name, events[i].what);
        fclose(f);
    }
    return 0;
}
