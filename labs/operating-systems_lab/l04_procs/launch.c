/* launch.c: a learning-rate sweep, run as separate processes with at most K at a time.
 *     ./launch K          runs the eight jobs below; prints a table; writes out/timeline_K.csv for the chart */
#include "labutil.h"
#include "procs.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/wait.h>

#define T(lr) (char *[]){"./train", "--lr", lr, NULL}
int main(int argc, char **argv) {
    int k = argc > 1 ? atoi(argv[1]) : 2;
    if (k < 1)
        die("usage: launch K, with K at least 1");
    struct job jobs[] = {
        {.argv = T("0.05")}, {.argv = T("0.1")}, {.argv = T("0.3")}, {.argv = T("0.5")},
        {.argv = (char *[]){"./train", "--lr", "0.2", "--fail-at", "7", NULL}},
        {.argv = T("1.5")}, {.argv = T("2.5")}, {.argv = T("0.7")},
    };
    int n = (int)(sizeof jobs / sizeof jobs[0]);
    fflush(stdout);
    double t0 = now_sec();
    int ok = launch_all(jobs, n, k);
    double total = now_sec() - t0;
    printf("\n%d jobs, at most %d at a time: %d succeeded, %.2f s in all\n", n, k, ok, total);
    mkdir("out", 0755);
    char path[64], how[100];
    snprintf(path, sizeof path, "out/timeline_%d.csv", k);
    FILE *f = fopen(path, "w");
    if (f == NULL)
        die("launch: %s", path);
    fprintf(f, "job,args,pid,start,end,outcome,status\n");
    printf("%-4s %-22s %7s %6s %6s  %s\n", "job", "arguments", "pid", "start", "end", "how it ended");
    for (int i = 0; i < n; i++) {
        char args[60] = "";
        for (int a = 1; jobs[i].argv[a]; a++)
            snprintf(args + strlen(args), sizeof args - strlen(args), "%s%s", a > 1 ? " " : "", jobs[i].argv[a]);
        describe_status(jobs[i].status, how, sizeof how);
        const char *outcome = WIFSIGNALED(jobs[i].status) ? "signal"
                            : WEXITSTATUS(jobs[i].status) == 0 ? "ok" : "failed";
        printf("%-4d %-22s %7d %6.2f %6.2f  %s\n", i, args, (int)jobs[i].pid, jobs[i].start, jobs[i].end, how);
        fprintf(f, "%d,%s,%d,%.4f,%.4f,%s,%s\n", i, args, (int)jobs[i].pid, jobs[i].start, jobs[i].end, outcome, how);
    }
    fclose(f);
    return 0;
}
