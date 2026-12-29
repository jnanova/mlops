/* test_cc.c: the tests of Lab 9 (make test). 9.1 to 9.3 are computations; 9.4 runs an echo server in a child
 * process on the loopback interface. */
#include "cc.h"
#include "labtest.h"
#include "labutil.h"
#include "netutil.h"
#include <arpa/inet.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>

static struct fifo q;

/* arrivals every 1.0 ms from 0 until stop_ms, service every 1.2 ms from 0 until end_ms: the dequeue times of the
 * drops go to drop_at (at most max), and the number of drops is returned */
static int overload(struct codel *c, double start_ms, double stop_ms, double end_ms, double *drop_at, int max) {
    int nd = 0;
    long id = 0;
    double a = start_ms, s = start_ms;
    while (s < end_ms) {
        if (a <= s && a < stop_ms) {
            fifo_push(&q, (struct qpkt){.enq = a / 1000, .bytes = 1500, .id = id++});
            a += 1.0;
            continue;
        }
        struct qpkt p;
        long before = c->drops;
        codel_dequeue(c, &q, s / 1000, &p);
        for (long d = before; d < c->drops; d++)
            if (nd < max)
                drop_at[nd++] = s;
        s += 1.2;
    }
    return nd;
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);

    SECTION("9.1 jain");
    double e[4] = {3, 3, 3, 3}, one[4] = {8, 0, 0, 0}, two[2] = {3, 1}, none[3] = {0, 0, 0};
    CHECK_NEAR(jain(e, 4), 1.0, 1e-12);
    CHECK_NEAR(jain(one, 4), 0.25, 1e-12);             /* one flow has it all: 1/n */
    CHECK_NEAR(jain(two, 2), 0.8, 1e-12);              /* 16 / (2 * 10) */
    CHECK_NEAR(jain(none, 3), 1.0, 1e-12);

    SECTION("9.2 cc_round");
    struct rule aimd = {1, 1, 0.5, 0}, mimd = {0, 1.05, 0.5, 0}, aiad = {1, 1, 1, 8};
    double w[2] = {10, 30};
    CHECK_INT(cc_round(w, 2, 100, &aimd), 0);
    CHECK(w[0] == 11 && w[1] == 31);
    w[0] = 60, w[1] = 50;
    CHECK_INT(cc_round(w, 2, 100, &aimd), 1);          /* 110 > 100: both halve */
    CHECK(w[0] == 30 && w[1] == 25);
    w[0] = 5, w[1] = 96;
    CHECK_INT(cc_round(w, 2, 100, &aiad), 1);
    CHECK(w[0] == 1 && w[1] == 88);                    /* 5 - 8 would be below 1 */
    w[0] = 50, w[1] = 50;
    CHECK_INT(cc_round(w, 2, 100, &aimd), 0);          /* exactly full is not a loss */
    double a[2] = {5, 45}, m[2] = {5, 45}, d[2] = {5, 45};
    for (int i = 0; i < 400; i++)
        cc_round(a, 2, 100, &aimd), cc_round(m, 2, 100, &mimd), cc_round(d, 2, 100, &aiad);
    CHECK(jain(a, 2) > 0.99);                          /* AIMD: fair, whatever the start */
    CHECK_NEAR(m[1] / m[0], 9.0, 1e-6);                /* MIMD: the ratio of the start, for ever */
    CHECK(jain(d, 2) < 0.9);                           /* AIAD: the difference of the start, for ever */

    SECTION("9.3 codel_dequeue");
    struct codel c = {0};
    struct qpkt p;
    CHECK_INT(codel_dequeue(&c, &q, 0, &p), 0);        /* empty */
    fifo_push(&q, (struct qpkt){.enq = 0, .bytes = 1500, .id = 1});
    fifo_push(&q, (struct qpkt){.enq = 0, .bytes = 1500, .id = 2});
    CHECK(codel_dequeue(&c, &q, 1.0, &p) == 1 && p.id == 1);   /* waited 1 s, but only one packet is left */
    CHECK(codel_dequeue(&c, &q, 2.0, &p) == 1 && p.id == 2 && c.drops == 0 && c.first_above == 0);
    double at[64];
    int nd = overload(&c, 0, 500, 800, at, 64);
    /* the delay of the packet sent at 1.2k ms is 0.2k ms: above 5 ms from about 30 ms, so the first drop is at the
     * first dequeue 100 ms later; the next ones come 100, 70.7, 57.7 ms apart (to within a dequeue, 1.2 ms) */
    CHECK(nd >= 4);
    CHECK(at[0] >= 130.0 && at[0] < 132.5);
    CHECK(at[1] - at[0] > 98.7 && at[1] - at[0] < 101.3);
    CHECK(at[2] - at[1] > 69.5 && at[2] - at[1] < 71.9);
    CHECK(at[3] - at[2] > 56.5 && at[3] - at[2] < 58.9);
    CHECK_INT(c.drops, nd);
    CHECK(c.dropping == 0 && q.n == 0);                /* the arrivals stopped, the queue drained */
    unsigned last = c.count;
    CHECK(last >= 4);
    nd = overload(&c, 800, 1100, 1300, at, 64);        /* soon after: CoDel resumes near the last rate */
    CHECK(nd >= 2);
    CHECK_INT(c.lastcount, last - 1);                  /* began at count - lastcount of the last time, not at 1 */
    CHECK(nd >= 2 && at[1] - at[0] < 90);              /* not 100 ms as at the very start */

    SECTION("9.4 probe_encode, probe_decode and ping_run");
    uint8_t b[16];
    struct probe pr = {.seq = 0x01020304, .sent = 12.5}, pd;
    CHECK_INT(probe_encode(&pr, b), 12);
    static const uint8_t want[12] = {1, 2, 3, 4, 0x40, 0x29, 0, 0, 0, 0, 0, 0};
    CHECK(memcmp(b, want, 12) == 0);                   /* 12.5 is 0x4029000000000000 as a double */
    CHECK(probe_decode(b, 12, &pd) == 0 && pd.seq == pr.seq && pd.sent == 12.5);
    CHECK_INT(probe_decode(b, 11, &pd), -1);
    struct sockaddr_storage ea;
    socklen_t el;
    int efd = net_udp(NULL, "0", &ea, &el), drop_every = 0;
    struct sockaddr_storage me;
    socklen_t ml = sizeof me;
    getsockname(efd, (struct sockaddr *)&me, &ml);
    char port[16];
    snprintf(port, sizeof port, "%d", ntohs(((struct sockaddr_in6 *)&me)->sin6_port));
    int ctl[2];
    if (pipe(ctl) < 0)
        return 1;
    fcntl(ctl[0], F_SETFL, O_NONBLOCK);                /* before fork: else the echo may block in read */
    pid_t pid = fork();
    if (pid == 0) {                                    /* the echo: drops every drop_every-th, as the pipe says */
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        uint8_t m2[64];
        long k = 0;
        for (;;) {
            struct sockaddr_storage f;
            socklen_t fl = sizeof f;
            ssize_t n = recvfrom(efd, m2, sizeof m2, MSG_DONTWAIT, (struct sockaddr *)&f, &fl);
            if (n < 0) {
                int v;
                if (read(ctl[0], &v, sizeof v) == sizeof v)
                    drop_every = v, k = 0;
                continue;
            }
            if (!(drop_every > 0 && ++k % drop_every == 0))
                sendto(efd, m2, (size_t)n, 0, (struct sockaddr *)&f, fl);
        }
    }
    struct sockaddr_storage to;
    socklen_t tl;
    int fd = net_udp("127.0.0.1", port, &to, &tl);
    double rtt[20], t0 = now_sec();
    CHECK_INT(ping_run(fd, (struct sockaddr *)&to, tl, 20, 5, 100, rtt), 20);
    double t = now_sec() - t0;
    CHECK(t > 0.09 && t < 0.2);                        /* 19 gaps of 5 ms, and no waiting: all came back */
    int ok = 1, fast = 0;
    for (int i = 0; i < 20; i++) {
        ok = ok && rtt[i] > 0 && rtt[i] < 100;
        fast += rtt[i] < 5;
    }
    CHECK(ok && fast >= 5);                            /* a busy computer may delay the others */
    int v = 4;
    if (write(ctl[1], &v, sizeof v) != sizeof v)
        return 1;
    ms_sleep(50);
    t0 = now_sec();
    CHECK_INT(ping_run(fd, (struct sockaddr *)&to, tl, 20, 5, 100, rtt), 15);   /* every 4th lost */
    t = now_sec() - t0;
    CHECK(rtt[3] == -1 && rtt[7] == -1 && rtt[4] > 0);
    CHECK(t > 0.19 && t < 0.3);                        /* 95 ms of probes, then 100 ms of waiting */
    kill(pid, SIGKILL);
    waitpid(pid, NULL, 0);
    t0 = now_sec();
    CHECK_INT(ping_run(fd, (struct sockaddr *)&to, tl, 10, 5, 50, rtt), 0);    /* nobody there */
    CHECK(now_sec() - t0 < 0.15);
    close(fd);
    return report("test_cc");
}
