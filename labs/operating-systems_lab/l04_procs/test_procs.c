/* test_procs.c: the tests of Lab 4 (steps 4.1 to 4.5), in order. */
#include "procs.h"
#include "labutil.h"
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#include "labtest.h"

static int no_children_left(void) {
    return waitpid(-1, NULL, WNOHANG) < 0 && errno == ECHILD;
}

static void test_run_wait(void) {
    SECTION("4.1 run_wait");
    int st = run_wait((char *[]){"true", NULL});
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 0);
    st = run_wait((char *[]){"false", NULL});
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 1);
    st = run_wait((char *[]){"sh", "-c", "exit 7", NULL});
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 7);
    fprintf(stderr, "(the next line is expected: a program that does not exist)\n");
    st = run_wait((char *[]){"no-such-program-401", NULL});
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 127);
    st = run_wait((char *[]){"sh", "-c", "kill -TERM $$", NULL});
    CHECK(WIFSIGNALED(st) && WTERMSIG(st) == SIGTERM);
    CHECK(no_children_left());          /* every child was waited for: no zombies */
}

static void test_describe(void) {
    SECTION("4.2 describe_status");
    char b[100];
    CHECK_STR(describe_status(W_EXITCODE(0, 0), b, sizeof b), "exited with status 0");
    CHECK_STR(describe_status(W_EXITCODE(3, 0), b, sizeof b), "exited with status 3");
    CHECK_STR(describe_status(W_EXITCODE(0, SIGKILL), b, sizeof b), "killed by signal 9 (Killed)");
    CHECK_STR(describe_status(W_EXITCODE(0, SIGSEGV) | WCOREFLAG, b, sizeof b),
              "killed by signal 11 (Segmentation fault), core dumped");
    CHECK_STR(describe_status(W_STOPCODE(SIGSTOP), b, sizeof b), "stopped by signal 19 (Stopped (signal))");
    CHECK_STR(describe_status(run_wait((char *[]){"./train", "--lr", "0.5", "--fail-at", "2", NULL}), b, sizeof b),
              "killed by signal 6 (Aborted)");
}

static void test_reap_one(void) {
    SECTION("4.3 reap_one");
    struct job jobs[3] = {{0}};
    int delay_ms[3] = {120, 20, 70};
    double t0 = now_sec();
    for (int i = 0; i < 3; i++) {
        jobs[i].pid = fork();
        if (jobs[i].pid == 0) {
            struct timespec d = {0, delay_ms[i] * 1000000L};
            nanosleep(&d, NULL);
            _exit(10 + i);
        }
    }
    int order[3];
    for (int r = 0; r < 3; r++)
        order[r] = reap_one(jobs, 3, t0);
    CHECK(order[0] == 1 && order[1] == 2 && order[2] == 0);    /* the shortest sleeper ends first */
    for (int i = 0; i < 3; i++) {
        CHECK(WIFEXITED(jobs[i].status) && WEXITSTATUS(jobs[i].status) == 10 + i);
        CHECK(jobs[i].end >= delay_ms[i] / 1000.0 - 0.005);
    }
    CHECK_INT(reap_one(jobs, 3, t0), -1);   /* no children left */
    CHECK_INT(errno, ECHILD);
}

static void test_launch_all(void) {
    SECTION("4.4 launch_all");
    char *sleeper[] = {"sleep", "0.2", NULL}, *fails[] = {"false", NULL};
    struct job jobs[6];
    for (int k = 2; k <= 6; k += 4) {   /* at most 2 at a time, then 6 */
        for (int i = 0; i < 6; i++)
            jobs[i] = (struct job){.argv = i == 3 ? fails : sleeper};
        double t0 = now_sec();
        CHECK_INT(launch_all(jobs, 6, k), 5);   /* five sleepers succeed; false fails */
        double t = now_sec() - t0;
        if (k == 2) {
            CHECK(t > 0.55 && t < 1.2);         /* two at a time: three rounds of 0.2 s */
            for (int i = 0; i < 6; i++) {       /* at no start were more than two running */
                int running = 0;
                for (int j = 0; j < 6; j++)
                    running += j != i && jobs[j].start <= jobs[i].start && jobs[j].end > jobs[i].start;
                CHECK(running <= 1);
            }
        } else {
            CHECK(t > 0.18 && t < 0.6);         /* all six at once: one round */
        }
        for (int i = 0; i < 6; i++)
            CHECK(jobs[i].pid > 0 && jobs[i].end > jobs[i].start);
        CHECK(WIFEXITED(jobs[3].status) && WEXITSTATUS(jobs[3].status) == 1);
        CHECK(no_children_left());
    }
}

static void test_fork_flushed(void) {
    SECTION("4.5 fork_flushed");
    int st = run_wait((char *[]){"sh", "-c", "./dupbuf > out_dupbuf.txt", NULL});
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 0);
    FILE *f = fopen("out_dupbuf.txt", "r");
    char line[100];
    int loading = 0, lines = 0;
    while (f && fgets(line, sizeof line, f)) {
        lines++;
        loading += strcmp(line, "loading the table\n") == 0;
    }
    if (f)
        fclose(f);
    CHECK_INT(loading, 1);              /* once, not twice */
    CHECK_INT(lines, 3);
    unlink("out_dupbuf.txt");
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);   /* the tests fork: unbuffered output is never copied into a child */
    test_run_wait();
    test_describe();
    test_reap_one();
    test_launch_all();
    test_fork_flushed();
    return report("test_procs");
}
