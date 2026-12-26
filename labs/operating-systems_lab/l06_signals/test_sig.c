/* test_sig.c: the tests of Lab 6 (steps 6.1 to 6.6), in order. */
#include "sig.h"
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

static char dir[] = "/tmp/test_sig_XXXXXX";

static const char *path_of(const char *name) {
    static char p[4][200];
    static int k = 0;
    k = (k + 1) % 4;
    snprintf(p[k], sizeof p[k], "%s/%s", dir, name);
    return p[k];
}

static void test_handlers(void) {
    SECTION("6.1 install_stop_handlers");
    CHECK_INT(install_stop_handlers(), 0);
    struct sigaction now;
    sigaction(SIGINT, NULL, &now);
    CHECK(now.sa_handler != SIG_DFL && now.sa_handler != SIG_IGN);
    stop_requested = 0;
    raise(SIGINT);                      /* would kill the test without the handler */
    CHECK_INT(stop_requested, SIGINT);
    stop_requested = 0;
    kill(getpid(), SIGTERM);
    CHECK_INT(stop_requested, SIGTERM);
    stop_requested = 0;
}

static void test_load(void) {
    SECTION("6.2 load_checkpoint");
    struct state s = {0}, good = {.epoch = 7, .w = 1.5, .loss = 2.25};
    CHECK_INT(load_checkpoint(path_of("none.bin"), &s), 0);
    io_save_atomic(path_of("good.bin"), &good, sizeof good);
    CHECK_INT(load_checkpoint(path_of("good.bin"), &s), 1);
    CHECK(s.epoch == 7 && s.w == 1.5 && s.loss == 2.25);
    io_save_atomic(path_of("short.bin"), "12345", 5);
    CHECK_INT(load_checkpoint(path_of("short.bin"), &s), -1);
    char longer[sizeof good + 1] = {0};
    io_save_atomic(path_of("long.bin"), longer, sizeof longer);
    CHECK_INT(load_checkpoint(path_of("long.bin"), &s), -1);
}

static void test_train(void) {
    SECTION("6.3 train_loop");
    double ref = 0.0;                   /* what 30 epochs give, done here the same way */
    for (int e = 0; e < 30; e++)
        ref += 0.1 * (3.0 - ref);
    struct state s;
    CHECK_INT(train_loop(path_of("a.bin"), 30, &s), 0);
    CHECK_INT(s.epoch, 30);
    CHECK(s.w == ref);
    stop_requested = SIGINT;            /* asked to stop: one epoch, saved, and back */
    CHECK_INT(train_loop(path_of("b.bin"), 30, &s), 1);
    CHECK_INT(s.epoch, 1);
    stop_requested = 0;
    CHECK_INT(train_loop(path_of("b.bin"), 30, &s), 0);     /* resumed from epoch 1 */
    CHECK(s.epoch == 30 && s.w == ref);
    pid_t pid = fork();                 /* the real thing: a child is sent SIGTERM in the middle */
    if (pid == 0)
        _exit(train_loop(path_of("c.bin"), 30, &s));
    usleep(200000);
    kill(pid, SIGTERM);
    int st;
    waitpid(pid, &st, 0);
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 1);           /* it stopped itself, and was not killed */
    CHECK_INT(load_checkpoint(path_of("c.bin"), &s), 1);
    CHECK(s.epoch >= 3 && s.epoch < 30);
    CHECK_INT(train_loop(path_of("c.bin"), 30, &s), 0);
    CHECK(s.epoch == 30 && s.w == ref);                     /* the same weight as without the interruption */
}

static void test_reaper(void) {
    SECTION("6.4 install_reaper");
    CHECK_INT(install_reaper(), 0);
    children_reaped = 0;
    for (int i = 0; i < 50; i++)
        if (fork() == 0)
            _exit(0);
    double end = now_sec() + 3.0;
    while (children_reaped < 50 && now_sec() < end)
        usleep(1000);
    CHECK_INT(children_reaped, 50);     /* all of them, though fewer than 50 signals may have arrived */
    CHECK(waitpid(-1, NULL, WNOHANG) < 0 && errno == ECHILD);   /* no zombies */
    signal(SIGCHLD, SIG_DFL);           /* the later tests wait for their own children */
}

static void test_timeout(void) {
    SECTION("6.5 run_with_timeout");
    int st;
    double t0 = now_sec();
    CHECK_INT(run_with_timeout((char *[]){"sleep", "0.05", NULL}, 1.0, 0.5, &st), 0);
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 0);
    CHECK(now_sec() - t0 < 0.5);
    CHECK_INT(run_with_timeout((char *[]){"sleep", "5", NULL}, 0.1, 1.0, &st), 1);
    CHECK(WIFSIGNALED(st) && WTERMSIG(st) == SIGTERM);
    CHECK_INT(run_with_timeout((char *[]){"./stubborn", "--polite", NULL}, 0.1, 1.0, &st), 1);
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 0);           /* it caught SIGTERM and stopped by itself */
    t0 = now_sec();
    CHECK_INT(run_with_timeout((char *[]){"./stubborn", NULL}, 0.1, 0.2, &st), 2);
    CHECK(WIFSIGNALED(st) && WTERMSIG(st) == SIGKILL);
    double t = now_sec() - t0;
    CHECK(t > 0.28 && t < 1.0);         /* the limit and the grace, and not the 10 s it would take */
}

static void test_count(void) {
    SECTION("6.6 count_signals");
    CHECK_INT(count_signals(SIGUSR1, 1000), 1);         /* a standard signal is pending or not: no count */
    CHECK_INT(count_signals(SIGRTMIN, 1000), 1000);     /* real-time signals queue */
    CHECK_INT(count_signals(SIGUSR2, 1), 1);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    if (mkdtemp(dir) == NULL)
        die("mkdtemp");
    test_handlers();
    test_load();
    test_train();
    test_reaper();
    test_timeout();
    test_count();
    char cmd[100];
    snprintf(cmd, sizeof cmd, "rm -rf %s", dir);
    if (system(cmd) != 0)
        fprintf(stderr, "could not remove %s\n", dir);
    return report("test_sig");
}
