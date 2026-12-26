/* test_tcp.c: the tests of Lab 3 (make test), on the loopback interface. */
#include "labtest.h"
#include "labutil.h"
#include "netutil.h"
#include "tcp.h"
#include <arpa/inet.h>
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>

static int port_of(int fd) {
    struct sockaddr_storage a;
    socklen_t l = sizeof a;
    getsockname(fd, (struct sockaddr *)&a, &l);
    return ntohs(a.ss_family == AF_INET6 ? ((struct sockaddr_in6 *)&a)->sin6_port : ((struct sockaddr_in *)&a)->sin_port);
}

static int ask(int fd, const char *code, char *rep, size_t cap) {
    if (msg_send(fd, code, (uint32_t)strlen(code)) < 0)
        return -1;
    ssize_t n = msg_recv(fd, rep, cap - 1);
    if (n < 0)
        return -1;
    rep[n] = '\0';
    return (int)n;
}

/* Three clients at once, in an order that only a concurrent server can answer: c3 speaks first, c1 last; a request
 * sent in two pieces; two requests in one write (pipelined). */
static void check_server(const char *port) {
    char rep[MAXMSG];
    int c1 = tcp_connect("127.0.0.1", port), c2 = tcp_connect("127.0.0.1", port), c3 = tcp_connect("127.0.0.1", port);
    CHECK(c1 >= 0 && c2 >= 0 && c3 >= 0);
    CHECK(ask(c3, "8901058000290", rep, sizeof rep) > 0 && strcmp(rep, "8901058000290|maggi|384 kcal|e") == 0);
    CHECK(ask(c2, "0000000000000", rep, sizeof rep) > 0 && strcmp(rep, "0000000000000|not found") == 0);
    char piece[17] = {0, 0, 0, 13};
    memcpy(piece + 4, "8904004400762", 13);
    CHECK(write(c1, piece, 6) == 6);                   /* the length and two bytes, then a pause, then the rest */
    ms_sleep(50);
    CHECK(write(c1, piece + 6, 11) == 11);
    ssize_t n = msg_recv(c1, rep, sizeof rep - 1);
    rep[n > 0 ? n : 0] = '\0';
    CHECK(strcmp(rep, "8904004400762|Haldirams Alu Bhujia|562 kcal|e") == 0);
    char two[34];
    memcpy(two, piece, 17);
    memcpy(two + 17, piece, 17);
    CHECK(write(c2, two, 34) == 34);                   /* two messages in one write */
    CHECK(msg_recv(c2, rep, sizeof rep) == 45 && msg_recv(c2, rep, sizeof rep) == 45);
    close(c1), close(c2), close(c3);
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    if (answer_init("../data") < 0) {
        fprintf(stderr, "test_tcp: cannot read ../data\n");
        return 1;
    }
    SECTION("3.1 tcp_listen");
    int lfd = tcp_listen("0", 16);
    CHECK(lfd >= 0);
    int acc = 0;
    socklen_t al = sizeof acc;
    CHECK(getsockopt(lfd, SOL_SOCKET, SO_ACCEPTCONN, &acc, &al) == 0 && acc == 1);
    int port = port_of(lfd);
    char ps[16];
    snprintf(ps, sizeof ps, "%d", port);
    CHECK(port > 0);

    SECTION("3.2 tcp_connect");
    int c = tcp_connect("localhost", ps);
    CHECK(c >= 0);
    int s = accept(lfd, NULL, NULL);
    CHECK(s >= 0);
    int l2 = tcp_listen("0", 1);
    char ps2[16];
    snprintf(ps2, sizeof ps2, "%d", port_of(l2));
    close(l2);                                         /* nobody listens on that port now */
    CHECK(tcp_connect("127.0.0.1", ps2) < 0 && errno == ECONNREFUSED);
    CHECK(tcp_connect("no-such-host.invalid", ps) < 0);

    SECTION("3.3 msg_send and msg_recv");
    char buf[MAXMSG + 8];
    CHECK_INT(msg_send(c, "hello", 5), 0);
    CHECK_INT(msg_send(c, "", 0), 0);                  /* an empty message is a message */
    CHECK_INT(msg_recv(s, buf, sizeof buf), 5);
    CHECK(memcmp(buf, "hello", 5) == 0);
    CHECK_INT(msg_recv(s, buf, sizeof buf), 0 + 0);
    pid_t pid = fork();
    if (pid == 0) {                                    /* a slow writer: one byte at a time */
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        const char m[] = {0, 0, 0, 3, 'a', 'b', 'c', 0, 0, 0, 9};
        for (size_t i = 0; i < sizeof m; i++)
            if (write(c, m + i, 1) != 1 || (ms_sleep(5), 0))
                _exit(1);
        _exit(0);
    }
    CHECK_INT(msg_recv(s, buf, sizeof buf), 3);        /* whole, despite eleven short reads */
    CHECK(memcmp(buf, "abc", 3) == 0);
    waitpid(pid, NULL, 0);
    shutdown(c, SHUT_WR);                              /* the length 9 was sent, then the stream ended */
    errno = 0;
    CHECK_INT(msg_recv(s, buf, sizeof buf), -1);
    CHECK(errno == EPROTO);
    close(c), close(s);
    c = tcp_connect("127.0.0.1", ps), s = accept(lfd, NULL, NULL);
    const char big[4] = {0, 0, 0x10, 0};               /* 4096 bytes announced, more than cap */
    CHECK(write(c, big, 4) == 4);
    CHECK_INT(msg_recv(s, buf, 100), -1);
    CHECK(errno == EMSGSIZE);
    close(c), close(s);
    c = tcp_connect("127.0.0.1", ps), s = accept(lfd, NULL, NULL);
    close(c);
    CHECK_INT(msg_recv(s, buf, sizeof buf), 0);        /* closed between messages: the end, not an error */
    close(s);
    CHECK(msg_send(s, buf, MAXMSG + 1) < 0);

    SECTION("3.4 serve_threads");
    pid = fork();
    if (pid == 0) {
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        serve_threads(lfd);
        _exit(0);
    }
    check_server(ps);
    kill(pid, SIGKILL);
    waitpid(pid, NULL, 0);

    SECTION("3.5 serve_epoll");
    pid = fork();
    if (pid == 0) {
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        serve_epoll(lfd);
        _exit(0);
    }
    check_server(ps);
    kill(pid, SIGKILL);
    waitpid(pid, NULL, 0);
    close(lfd);
    return report("test_tcp");
}
