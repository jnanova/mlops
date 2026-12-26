/* test_calls.c: the tests of Lab 6 (make test). Two servers of the lab run in child processes on free ports:
 * A, where slow: takes 100 ms and stall: a second, and B, where slow: takes no time at all (so that a hedged call
 * that is slow on A is fast on B). Neither is slow, stalls or drops on its own: only when a request asks. */
#include "calls.h"
#include "labtest.h"
#include "labutil.h"
#include "netutil.h"
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>

static pid_t kids[2];

static int port_of(int fd) {
    struct sockaddr_storage a;
    socklen_t al = sizeof a;
    getsockname(fd, (struct sockaddr *)&a, &al);
    return ntohs(a.ss_family == AF_INET6 ? ((struct sockaddr_in6 *)&a)->sin6_port
                                         : ((struct sockaddr_in *)&a)->sin_port);
}

static pid_t server(char *port, size_t cap, double slow_ms) {
    static struct tail_cfg c[2];
    static int k;
    c[k] = (struct tail_cfg){.slow_ms = slow_ms, .stall_ms = 1000, .seed = 1};
    int lfd = net_listen(0, 64);
    snprintf(port, cap, "%d", port_of(lfd));
    pid_t pid = fork();
    if (pid == 0) {
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        tail_serve(lfd, &c[k]);
    }
    close(lfd);
    return kids[k++] = pid;
}

static int starts(const char *s, const char *prefix) { return strncmp(s, prefix, strlen(prefix)) == 0; }

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    char pa[16], pb[16], resp[256];
    server(pa, sizeof pa, 100);
    server(pb, sizeof pb, 0);
    ms_sleep(100);                                     /* the children load the products */

    SECTION("6.1 connect_timeout");
    int fd = connect_timeout("127.0.0.1", pa, 500);
    CHECK(fd >= 0);
    CHECK(fd >= 0 && !(fcntl(fd, F_GETFL) & O_NONBLOCK));     /* blocking again */
    if (fd >= 0)
        close(fd);
    int tmp = net_listen(0, 1);                        /* a port that was free a moment ago: nobody listens now */
    char closed[16];
    snprintf(closed, sizeof closed, "%d", port_of(tmp));
    close(tmp);
    errno = 0;
    CHECK(connect_timeout("127.0.0.1", closed, 500) == -1 && errno == ECONNREFUSED);
    int full = socket(AF_INET, SOCK_STREAM, 0);        /* a server that never accepts: its queue holds one */
    struct sockaddr_in fa = {.sin_family = AF_INET, .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    bind(full, (struct sockaddr *)&fa, sizeof fa);
    listen(full, 0);
    char fp[16];
    snprintf(fp, sizeof fp, "%d", port_of(full));
    int filler = connect_timeout("127.0.0.1", fp, 500);
    double t0 = now_sec();
    errno = 0;
    CHECK(connect_timeout("127.0.0.1", fp, 200) == -1 && errno == ETIMEDOUT);   /* the SYN gets no answer */
    double t = now_sec() - t0;
    CHECK(t > 0.18 && t < 0.5);
    CHECK(connect_timeout("no-such-host.invalid", "80", 200) == -1);
    close(filler), close(full);

    SECTION("6.2 read_by, recv_frame_by and call_deadline");
    int sp[2];
    socketpair(AF_UNIX, SOCK_STREAM, 0, sp);
    io_write_all(sp[1], "abc", 3);
    char b[64];
    CHECK_INT(read_by(sp[0], b, 3, now_sec() + 1), 3);
    io_write_all(sp[1], "de", 2);
    t0 = now_sec();
    errno = 0;
    CHECK(read_by(sp[0], b, 5, now_sec() + 0.1) == -1 && errno == ETIMEDOUT);  /* 2 of 5 bytes by the deadline */
    t = now_sec() - t0;
    CHECK(t > 0.09 && t < 0.3);
    frame_send(sp[1], "hello", 5);
    CHECK_INT(recv_frame_by(sp[0], b, sizeof b, now_sec() + 1), 5);
    CHECK_STR(b, "hello");
    frame_send(sp[1], "hello", 5);
    errno = 0;
    CHECK(recv_frame_by(sp[0], b, 5, now_sec() + 1) == -1 && errno == EMSGSIZE);   /* no room for the NUL */
    close(sp[0]), close(sp[1]);
    socketpair(AF_UNIX, SOCK_STREAM, 0, sp);
    close(sp[1]);
    CHECK_INT(read_by(sp[0], b, 4, now_sec() + 1), 0);                       /* closed: 0 */
    close(sp[0]);
    struct target A = {"127.0.0.1", pa, -1}, B = {"127.0.0.1", pb, -1};
    CHECK(call_deadline(&A, "fast:8901058000290", resp, sizeof resp, now_sec() + 1) > 0);
    CHECK(starts(resp, "8901058000290|"));
    int first = A.fd;
    CHECK(call_deadline(&A, "fast:0000000000000", resp, sizeof resp, now_sec() + 1) > 0);
    CHECK_STR(resp, "0000000000000|not found");
    CHECK(A.fd >= 0 && A.fd == first);                 /* the same connection, kept for the next call */
    t0 = now_sec();
    errno = 0;
    CHECK(call_deadline(&A, "slow:8901058000290", resp, sizeof resp, now_sec() + 0.03) == -1 && errno == ETIMEDOUT);
    CHECK(now_sec() - t0 < 0.06);                      /* gave up at the deadline, did not wait 100 ms */
    CHECK_INT(A.fd, -1);                               /* and closed the connection */
    ms_sleep(100);                                     /* the slow reply would have come by now */
    CHECK(call_deadline(&A, "fast:7622201149406", resp, sizeof resp, now_sec() + 1) > 0);
    CHECK(starts(resp, "7622201149406|"));             /* the reply to this call, not the late one */
    errno = 0;
    CHECK(call_deadline(&A, "drop:7622201149406", resp, sizeof resp, now_sec() + 1) == -1 && errno == ECONNRESET);
    CHECK_INT(A.fd, -1);
    struct target Z = {"127.0.0.1", closed, -1};
    CHECK(call_deadline(&Z, "fast:1", resp, sizeof resp, now_sec() + 1) == -1);

    SECTION("6.3 backoff_ms");
    unsigned seed = 1;
    for (int a = 0; a < 6; a++) {
        double top = fmin(100, 10 * pow(2, a)), lo = 1e9, hi = -1, sum = 0;
        for (int i = 0; i < 2000; i++) {
            double w = backoff_ms(a, 10, 100, &seed);
            lo = fmin(lo, w), hi = fmax(hi, w), sum += w;
        }
        CHECK(lo >= 0 && lo < 0.05 * top);            /* spread over all of [0, top) */
        CHECK(hi < top && hi > 0.95 * top);
        CHECK_NEAR(sum / 2000, top / 2, 0.05 * top);
    }
    unsigned s1 = 1, s2 = 2;
    CHECK(backoff_ms(3, 10, 100, &s1) != backoff_ms(3, 10, 100, &s2));   /* two clients do not wait alike */

    SECTION("6.4 call_retry");
    struct policy p = {.tries = 3, .attempt_ms = 50, .deadline_ms = 1000, .base_ms = 5, .cap_ms = 20, .seed = 1};
    int att;
    CHECK(call_retry(&A, "fast:8901058000290", resp, sizeof resp, &p, &att) > 0 && att == 1);
    CHECK(call_retry(&A, "first:8904004400762", resp, sizeof resp, &p, &att) > 0);
    CHECK_INT(att, 2);                                 /* the first attempt lost its connection; the second worked */
    CHECK(starts(resp, "8904004400762|"));
    t0 = now_sec();
    errno = 0;
    CHECK(call_retry(&A, "slow:8901058000290", resp, sizeof resp, &p, &att) == -1 && errno == ETIMEDOUT);
    t = now_sec() - t0;
    CHECK_INT(att, 3);
    CHECK(t > 0.15 && t < 0.25);                       /* three attempts of 50 ms, and two short waits */
    errno = 0;
    CHECK(call_retry(&A, "drop:8901058000290", resp, sizeof resp, &p, &att) == -1 && errno == ECONNRESET);
    CHECK_INT(att, 3);
    p.tries = 10, p.deadline_ms = 120;
    t0 = now_sec();
    CHECK(call_retry(&A, "slow:8901058000290", resp, sizeof resp, &p, &att) == -1);
    t = now_sec() - t0;
    CHECK(att >= 2 && att <= 3);                       /* the deadline, not the number of tries, ended it */
    CHECK(t > 0.115 && t < 0.17);

    SECTION("6.5 call_hedged");
    int which, sent;
    CHECK(call_hedged(&A, &B, "fast:8901058000290", resp, sizeof resp, 20, 500, &which, &sent) > 0);
    CHECK(which == 0 && sent == 1);                    /* A answered in time: B was not asked */
    t0 = now_sec();
    CHECK(call_hedged(&A, &B, "slow:8901058000290", resp, sizeof resp, 20, 500, &which, &sent) > 0);
    t = now_sec() - t0;
    CHECK(which == 1 && sent == 2);                    /* slow on A; asked at 20 ms, B answered at once */
    CHECK(t > 0.019 && t < 0.06);
    CHECK(starts(resp, "8901058000290|"));
    CHECK(A.fd == -1 && B.fd >= 0);                    /* A's call was cancelled; B's connection is kept */
    CHECK(call_hedged(&A, &B, "fast:7622201149406", resp, sizeof resp, 20, 500, &which, &sent) > 0);
    CHECK(which == 0 && starts(resp, "7622201149406|"));    /* A again, on a new connection */
    t0 = now_sec();
    errno = 0;
    CHECK(call_hedged(&A, &B, "stall:8901058000290", resp, sizeof resp, 20, 200, &which, &sent) == -1 &&
          errno == ETIMEDOUT);
    t = now_sec() - t0;
    CHECK(sent == 2 && A.fd == -1 && B.fd == -1);      /* both asked, neither in time: both abandoned */
    CHECK(t > 0.19 && t < 0.3);
    t0 = now_sec();
    CHECK(call_hedged(&A, &B, "drop:8901058000290", resp, sizeof resp, 100, 500, &which, &sent) == -1);
    CHECK(sent == 2 && now_sec() - t0 < 0.05);         /* A failed at once, so B was asked at once */
    CHECK(call_hedged(&Z, &B, "fast:8901058000290", resp, sizeof resp, 100, 500, &which, &sent) > 0);
    CHECK(which == 1 && sent == 1);                    /* nobody at Z: B at once */

    for (int k = 0; k < 2; k++)
        kill(kids[k], SIGKILL), waitpid(kids[k], NULL, 0);
    return report("test_calls");
}
