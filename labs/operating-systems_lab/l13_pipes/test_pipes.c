/* test_pipes.c: the tests of Lab 13 (steps 13.1 to 13.6), in order. A watchdog stops a test that hangs. */
#include "pipes.h"
#include "labutil.h"
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <unistd.h>
#include "labtest.h"

static void on_alarm(int sig) {
    (void)sig;
    static const char msg[] = "test_pipes: no progress for 30 s: a reader waits for ever (a write end left open?)\n";
    if (write(2, msg, sizeof msg - 1) < 0)
        _exit(2);
    _exit(1);
}

static pid_t fork_child(void) {         /* a child that dies with the test: it never waits for ever alone */
    pid_t pid = fork();
    if (pid == 0)
        prctl(PR_SET_PDEATHSIG, SIGKILL);
    return pid;
}

static char *slurp(const char *path) {
    static char buf[4096];
    int fd = open(path, O_RDONLY);
    ssize_t n = fd < 0 ? 0 : io_read_full(fd, buf, sizeof buf - 1);
    buf[n > 0 ? n : 0] = '\0';
    if (fd >= 0)
        close(fd);
    return buf;
}

static void test_pipeline2(void) {
    SECTION("13.1 pipeline2");
    int st = -1;
    CHECK_INT(pipeline2((char *[]){"printf", "pear\\napple\\nfig\\n", NULL},
                        (char *[]){"sh", "-c", "sort > out_p2.txt", NULL}, &st), 0);
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 0);
    CHECK_STR(slurp("out_p2.txt"), "apple\nfig\npear\n");
    CHECK_INT(pipeline2((char *[]){"true", NULL}, (char *[]){"sh", "-c", "cat > /dev/null; exit 3", NULL}, &st), 0);
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 3);   /* b's status; and b saw the end of its input */
    CHECK_INT(pipeline2((char *[]){"yes", NULL}, (char *[]){"sh", "-c", "head -n 2 > out_p2.txt", NULL}, &st), 0);
    CHECK_STR(slurp("out_p2.txt"), "y\ny\n");       /* yes stops when head goes (SIGPIPE) */
    unlink("out_p2.txt");
}

static void test_pipeline_n(void) {
    SECTION("13.2 pipeline_n");
    char *const c1[] = {"printf", "b\\na\\nb\\nc\\nb\\n", NULL}, *const c2[] = {"sort", NULL},
                *const c3[] = {"uniq", "-c", NULL}, *const c4[] = {"sh", "-c", "tr -s ' ' > out_pn.txt", NULL};
    char *const *const cmds[] = {c1, c2, c3, c4};
    int st = pipeline_n(cmds, 4);
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 0);
    CHECK_STR(slurp("out_pn.txt"), " 1 a\n 3 b\n 1 c\n");
    char *const one[] = {"sh", "-c", "echo alone > out_pn.txt; exit 5", NULL};
    char *const *const single[] = {one};
    st = pipeline_n(single, 1);
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 5);
    CHECK_STR(slurp("out_pn.txt"), "alone\n");
    unlink("out_pn.txt");
    CHECK(waitpid(-1, NULL, WNOHANG) < 0 && errno == ECHILD);  /* every stage was waited for */
}

static void test_count(void) {
    SECTION("13.3 count_by_grade_parallel");
    long want[6], got[6];
    CHECK_INT(count_by_grade_serial("../data/products.csv", want), 0);
    long total = 0;
    for (int g = 0; g < 6; g++)
        total += want[g];
    CHECK_INT(total, 10600);
    int ks[] = {1, 2, 3, 4, 7};
    for (int i = 0; i < 5; i++) {
        CHECK_INT(count_by_grade_parallel("../data/products.csv", ks[i], got), 0);
        CHECK(memcmp(got, want, sizeof want) == 0);   /* no line lost or counted twice at the cuts */
    }
}

static void test_send(void) {
    SECTION("13.4 send_msg");
    int p[2];
    if (pipe(p) < 0)
        die("pipe");
    CHECK_INT(send_msg(p[1], "hello", 5), 0);
    unsigned char raw[9];
    CHECK_INT(read(p[0], raw, 9), 9);
    CHECK(raw[0] == 0 && raw[1] == 0 && raw[2] == 0 && raw[3] == 5);   /* big-endian: the most significant first */
    CHECK(memcmp(raw + 4, "hello", 5) == 0);
    close(p[0]);
    close(p[1]);
}

static void test_recv(void) {
    SECTION("13.5 recv_msg");
    int p[2];
    if (pipe(p) < 0)
        die("pipe");
    static char buf[300000];
    send_msg(p[1], "first", 5);
    send_msg(p[1], "", 0);
    send_msg(p[1], "a longer third message", 22);
    CHECK_INT(recv_msg(p[0], buf, sizeof buf), 5);
    CHECK(memcmp(buf, "first", 5) == 0);
    CHECK_INT(recv_msg(p[0], buf, sizeof buf), 0);  /* an empty message ... */
    CHECK_INT(recv_msg(p[0], buf, sizeof buf), 22);
    CHECK(memcmp(buf, "a longer third message", 22) == 0);
    pid_t pid = fork_child();                             /* a message bigger than the pipe holds: a writer must run */
    if (pid == 0) {
        static char big[200000];
        close(p[0]);
        memset(big, 'z', sizeof big);
        _exit(send_msg(p[1], big, sizeof big) == 0 ? 0 : 1);
    }
    close(p[1]);
    CHECK_INT(recv_msg(p[0], buf, sizeof buf), 200000);
    CHECK(buf[0] == 'z' && buf[199999] == 'z');
    waitpid(pid, NULL, 0);
    CHECK_INT(recv_msg(p[0], buf, sizeof buf), 0);  /* ... is not the end; the end is 0 with no length at all */
    close(p[0]);
    if (pipe(p) < 0)
        die("pipe");
    send_msg(p[1], "a message of 23 bytes!!", 23);
    CHECK_INT(recv_msg(p[0], buf, 10), -1);         /* too long for 10 bytes: the stream is out of step now */
    CHECK_INT(errno, EMSGSIZE);
    close(p[0]);
    close(p[1]);
}

static void test_stream(void) {
    SECTION("13.6 stream_until_closed");
    int p[2];
    if (pipe(p) < 0)
        die("pipe");
    pid_t pid = fork_child();
    if (pid == 0) {                     /* a reader that takes three messages and goes away */
        close(p[1]);
        char buf[100];
        for (int i = 0; i < 3; i++)
            if (recv_msg(p[0], buf, sizeof buf) <= 0)
                _exit(1);
        _exit(0);
    }
    close(p[0]);
    errno = 0;
    long sent = stream_until_closed(p[1], 1000000);
    CHECK_INT(errno, EPIPE);            /* we are still alive: SIGPIPE was ignored, and the write failed */
    CHECK(sent >= 3 && sent < 1000000);
    close(p[1]);
    int st;
    waitpid(pid, &st, 0);
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 0);
    signal(SIGPIPE, SIG_DFL);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    signal(SIGALRM, on_alarm);
    alarm(30);
    test_pipeline2();
    test_pipeline_n();
    test_count();
    test_send();
    test_recv();
    test_stream();
    return report("test_pipes");
}
