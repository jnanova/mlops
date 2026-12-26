/* test_super.c: the tests of Lab 15 (steps 15.1 to 15.7), in order. A watchdog stops a test that hangs. */
#include "super.h"
#include "labutil.h"
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>
#include "labtest.h"

static void on_alarm(int sig) {
    (void)sig;
    static const char msg[] = "test_super: no progress for 60 s: something waits for ever\n";
    if (write(2, msg, sizeof msg - 1) < 0)
        _exit(2);
    _exit(1);
}

/* Everything the child writes, read with plain blocking reads (after poll), until the end of the pipe. */
static char *all_output(int fd) {
    static char buf[4096];
    size_t n = 0;
    for (;;) {
        struct pollfd p = {.fd = fd, .events = POLLIN};
        poll(&p, 1, 5000);
        ssize_t r = read(fd, buf + n, sizeof buf - 1 - n);
        if (r < 0 && errno == EAGAIN)
            continue;
        if (r <= 0)
            break;
        n += (size_t)r;
    }
    buf[n] = '\0';
    return buf;
}

static void test_start(void) {
    SECTION("15.1 start_child");
    struct child c[1] = {{.name = "t", .argv = (char *[]){"sh", "-c", "echo hello; echo world", NULL}}};
    set_children(c);
    CHECK_INT(start_child(&c[0]), 0);
    CHECK(c[0].pid > 0 && c[0].fd > 2 && c[0].state == RUNNING);
    CHECK(fcntl(c[0].fd, F_GETFL) & O_NONBLOCK);
    CHECK_STR(all_output(c[0].fd), "hello\nworld\n");
    close(c[0].fd);
    int st;
    CHECK_INT(waitpid(c[0].pid, &st, 0), c[0].pid);
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 0);
    c[0].argv = (char *[]){"sh", "-c", "echo $RESTARTS", NULL};
    c[0].restarts = 2;
    start_child(&c[0]);
    CHECK_STR(all_output(c[0].fd), "2\n");      /* the child is told how often it was restarted */
    close(c[0].fd);
    waitpid(c[0].pid, NULL, 0);
}

static void test_limits(void) {
    SECTION("15.2 apply_limits");
    struct child c[1] = {{.argv = (char *[]){"sh", "-c", "ulimit -v; ulimit -t", NULL}, .mem_limit_mb = 64,
                          .cpu_limit_s = 3}};
    set_children(c);
    start_child(&c[0]);
    CHECK_STR(all_output(c[0].fd), "65536\n3\n");     /* ulimit -v counts in KiB */
    close(c[0].fd);
    waitpid(c[0].pid, NULL, 0);
    c[0].argv = (char *[]){"./hbworker", "m", "--alloc", "200", "--steps", "1", NULL};
    c[0].mem_limit_mb = 100;
    start_child(&c[0]);
    all_output(c[0].fd);
    close(c[0].fd);
    int st;
    waitpid(c[0].pid, &st, 0);
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 4);   /* 200 MB is refused under a limit of 100 MB */
}

static void test_read(void) {
    SECTION("15.3 read_beats");
    struct child c[1] = {{.argv = (char *[]){"./hbworker", "r", "--steps", "5", "--period", "20", NULL}}};
    set_children(c);
    start_child(&c[0]);
    while (c[0].fd >= 0) {
        struct pollfd p = {.fd = c[0].fd, .events = POLLIN};
        poll(&p, 1, 1000);
        read_beats(&c[0]);
    }
    CHECK_INT(c[0].beats, 5);
    waitpid(c[0].pid, NULL, 0);
    c[0].argv = (char *[]){"sh", "-c", "printf 'a\\nb'; sleep 0.1; printf 'c\\n'", NULL};
    c[0].beats = 0;
    start_child(&c[0]);
    CHECK_INT(read_beats(&c[0]), 0);    /* nothing yet: read_beats must not wait */
    while (c[0].fd >= 0) {
        struct pollfd p = {.fd = c[0].fd, .events = POLLIN};
        poll(&p, 1, 1000);
        read_beats(&c[0]);
    }
    CHECK_INT(c[0].beats, 2);           /* "a", and "b" + "c" as one line */
    waitpid(c[0].pid, NULL, 0);
}

static void test_poll(void) {
    SECTION("15.4 poll_children");
    struct child c[3];
    char *argv[] = {"./hbworker", "p", "--steps", "4", "--period", "30", NULL};
    for (int i = 0; i < 3; i++)
        c[i] = (struct child){.argv = argv};
    set_children(c);
    for (int i = 0; i < 3; i++)
        start_child(&c[i]);
    double t0 = now_sec();
    while ((c[0].fd >= 0 || c[1].fd >= 0 || c[2].fd >= 0) && now_sec() - t0 < 10)
        poll_children(c, 3, 100);
    CHECK_INT(c[0].beats + c[1].beats + c[2].beats, 12);
    CHECK(now_sec() - t0 < 1.0);        /* all three at once: about 4 x 30 ms, not three times that */
    for (int i = 0; i < 3; i++)
        waitpid(c[i].pid, NULL, 0);
}

static void test_silence(void) {
    SECTION("15.5 check_silence");
    struct child c[1] = {{.argv = (char *[]){"./hbworker", "h", "--hang-at", "2", "--period", "20", NULL}}};
    set_children(c);
    start_child(&c[0]);
    int killed = 0;
    double t0 = now_sec();
    while (!killed && now_sec() - t0 < 5) {
        poll_children(c, 1, 20);
        killed = check_silence(c, 1, 0.3);
    }
    CHECK_INT(killed, 1);
    int st;
    waitpid(c[0].pid, &st, 0);
    CHECK(WIFSIGNALED(st) && WTERMSIG(st) == SIGKILL);
    CHECK_INT(c[0].beats, 1);           /* one beat, then silence */
    if (c[0].fd >= 0)
        close(c[0].fd);
}

static void test_restart(void) {
    SECTION("15.6 reap_and_restart");
    struct child c[2] = {
        {.argv = (char *[]){"./hbworker", "x", "--crash-at", "2", "--steps", "4", "--period", "20", NULL}},
        {.argv = (char *[]){"sh", "-c", "exit 3", NULL}},
    };
    set_children(c);
    start_child(&c[0]);
    start_child(&c[1]);
    double t0 = now_sec();
    while ((c[0].state == RUNNING || c[1].state == RUNNING) && now_sec() - t0 < 10) {
        poll_children(c, 2, 20);
        reap_and_restart(c, 2, 2);
    }
    CHECK_INT(c[0].state, DONE);        /* crashed once, restarted, then finished */
    CHECK_INT(c[0].restarts, 1);
    CHECK_INT(c[0].beats, 1 + 4);
    CHECK_INT(c[1].state, FAILED);      /* failed three times: given up after 2 restarts */
    CHECK_INT(c[1].restarts, 2);
    CHECK(WIFEXITED(c[1].status) && WEXITSTATUS(c[1].status) == 3);
    CHECK(waitpid(-1, NULL, WNOHANG) < 0 && errno == ECHILD);
}

static void test_shutdown(void) {
    SECTION("15.7 shutdown_all");
    struct child c[2] = {
        {.argv = (char *[]){"./hbworker", "polite", "--steps", "1000", "--period", "20", NULL}},
        {.argv = (char *[]){"./hbworker", "stubborn", "--steps", "1000", "--period", "20", "--stubborn", NULL}},
    };
    set_children(c);
    start_child(&c[0]);
    start_child(&c[1]);
    poll_children(c, 2, 100);
    double t0 = now_sec();
    shutdown_all(c, 2, 0.3);
    double t = now_sec() - t0;
    CHECK(WIFEXITED(c[0].status) && WEXITSTATUS(c[0].status) == 0);    /* stopped cleanly */
    CHECK(WIFSIGNALED(c[1].status) && WTERMSIG(c[1].status) == SIGKILL);
    CHECK(t > 0.25 && t < 2.0);         /* waited the grace period for the stubborn one, and no more */
    CHECK(c[0].pid == 0 && c[1].pid == 0);
    CHECK(waitpid(-1, NULL, WNOHANG) < 0 && errno == ECHILD);
    for (int i = 0; i < 2; i++)
        if (c[i].fd >= 0)
            close(c[i].fd);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    signal(SIGALRM, on_alarm);
    alarm(60);
    test_start();
    test_limits();
    test_read();
    test_poll();
    test_silence();
    test_restart();
    test_shutdown();
    return report("test_super");
}
