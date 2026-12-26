/* test_tcpstat.c: the tests of Lab 8 (make test). They run on the loopback interface, with a sink and a request
 * server in child processes; 8.5 is tested on samples made up for it. */
#include "tcpstat.h"
#include "labtest.h"
#include "labutil.h"
#include "netutil.h"
#include <arpa/inet.h>
#include <errno.h>
#include <linux/tcp.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

static int port_of(int fd) {
    struct sockaddr_storage a;
    socklen_t al = sizeof a;
    getsockname(fd, (struct sockaddr *)&a, &al);
    return ntohs(a.ss_family == AF_INET6 ? ((struct sockaddr_in6 *)&a)->sin6_port
                                         : ((struct sockaddr_in *)&a)->sin_port);
}

/* a child that serves connections one at a time: mode 0 reads and discards, mode 1 answers 64-byte requests */
static pid_t child(int mode, char *port) {
    int lfd = net_listen(0, 8);
    sprintf(port, "%d", port_of(lfd));
    pid_t pid = fork();
    if (pid == 0) {
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        char b[65536];
        for (;;) {
            int fd = accept(lfd, NULL, NULL);
            if (mode == 0)
                while (read(fd, b, sizeof b) > 0)
                    ;
            else
                while (io_read_full(fd, b, REQ_HEAD + REQ_BODY) == REQ_HEAD + REQ_BODY &&
                       io_write_all(fd, b, REPLY) == REPLY)
                    ;
            close(fd);
        }
    }
    close(lfd);
    return pid;
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    mkdir("out", 0755);
    char sinkp[16], rpcp[16];
    pid_t k1 = child(0, sinkp), k2 = child(1, rpcp);
    static char big[1 << 21];

    SECTION("8.1 tcp_sample");
    int fd = net_connect("127.0.0.1", sinkp);
    struct sample s;
    io_write_all(fd, big, sizeof big);
    ms_sleep(50);
    CHECK_INT(tcp_sample(fd, now_sec() - 5, &s), 0);
    CHECK_INT(s.state, 1);                             /* ESTABLISHED */
    CHECK(s.t > 4.9 && s.t < 5.5);
    CHECK(s.cwnd >= 10 && s.mss > 500);
    CHECK(s.rtt_ms > 0 && s.rtt_ms < 50);
    CHECK(s.min_rtt_ms > 0 && s.min_rtt_ms <= s.rtt_ms + 1);
    CHECK_INT(s.bytes_acked, sizeof big + 1);          /* all of it acknowledged, and the SYN: it counts as one */
    CHECK_INT(s.unacked, 0);
    CHECK_INT(s.ca_state, 0);                          /* Open: nothing lost */
    int sp[2];
    socketpair(AF_UNIX, SOCK_STREAM, 0, sp);
    CHECK_INT(tcp_sample(sp[0], 0, &s), -1);           /* not TCP */
    close(sp[0]), close(sp[1]);

    SECTION("8.2 tcp_tune");
    char cc[16] = "";
    socklen_t cl = sizeof cc;
    int v;
    socklen_t vl = sizeof v;
    CHECK_INT(tcp_tune(fd, "reno", 0, 0), 0);
    getsockopt(fd, IPPROTO_TCP, TCP_CONGESTION, cc, &cl);
    CHECK_STR(cc, "reno");
    CHECK_INT(tcp_tune(fd, "cubic", 65536, 0), 0);
    cl = sizeof cc;
    getsockopt(fd, IPPROTO_TCP, TCP_CONGESTION, cc, &cl);
    CHECK_STR(cc, "cubic");
    getsockopt(fd, SOL_SOCKET, SO_SNDBUF, &v, &vl);
    CHECK_INT(v, 2 * 65536);                           /* doubled by the kernel */
    CHECK_INT(tcp_tune(fd, NULL, 0, 32768), 0);
    getsockopt(fd, SOL_SOCKET, SO_RCVBUF, &v, &vl);
    CHECK_INT(v, 2 * 32768);
    errno = 0;
    CHECK(tcp_tune(fd, "no-such-cc", 0, 0) == -1 && errno == ENOENT);
    close(fd);

    SECTION("8.3 send_logged");
    fd = net_connect("127.0.0.1", sinkp);
    FILE *log = fopen("out/test_log.csv", "w");
    long k = send_logged(fd, 8u << 20, log, 1);
    fclose(log);
    close(fd);
    CHECK(k >= 2);
    static struct sample ss[100000];
    int n = sample_read_csv("out/test_log.csv", ss, 100000);
    CHECK_INT(n, k);                                   /* one line for each sample, after the header */
    FILE *f = fopen("out/test_log.csv", "r");
    char head[256] = "";
    if (f) {
        if (!fgets(head, sizeof head, f))
            head[0] = '\0';
        fclose(f);
    }
    CHECK_STR(head, "t_s,cwnd,ssthresh,mss,rtt_ms,rttvar_ms,min_rtt_ms,bytes_acked,retrans,unacked,delivery_mbit,"
                    "state,ca_state\n");
    CHECK(n >= 2 && ss[n - 1].bytes_acked - ss[0].bytes_acked == 8u << 20);   /* it ended when all was acked */
    CHECK(n >= 2 && ss[n - 1].unacked == 0);
    CHECK(n >= 2 && ss[0].t < 0.01 && ss[n - 1].t > ss[0].t);

    SECTION("8.4 rpc_two_writes");
    double lat[40];
    fd = net_connect("127.0.0.1", rpcp);
    rpc_two_writes(fd, 1, 20, lat);                    /* past the quick ACKs at the start of a connection */
    double on = rpc_two_writes(fd, 0, 15, lat);
    double off = rpc_two_writes(fd, 1, 15, lat);
    close(fd);
    CHECK(on > 20);                                    /* Nagle holds the body until the header is ACKed, and */
    CHECK(off >= 0 && off < 5);                        /* the server delays that ACK: about 40 ms on Linux */

    SECTION("8.5 summarise");
    struct sample t[4] = {
        {.t = 0.5, .cwnd = 10, .ssthresh = SSTHRESH_INFINITE, .rtt_ms = 40, .bytes_acked = 1000, .retrans = 2},
        {.t = 1.0, .cwnd = 80, .ssthresh = SSTHRESH_INFINITE, .rtt_ms = 0, .bytes_acked = 500000, .retrans = 2},
        {.t = 1.5, .cwnd = 40, .ssthresh = 40, .rtt_ms = 95, .bytes_acked = 1500000, .retrans = 5},
        {.t = 2.5, .cwnd = 44, .ssthresh = 40, .rtt_ms = 60, .bytes_acked = 4001000, .retrans = 6}};
    struct summary m;
    summarise(t, 4, &m);
    CHECK_NEAR(m.secs, 2.0, 1e-9);
    CHECK_NEAR(m.goodput_mbit, 16.0, 1e-9);            /* 4,000,000 bytes in 2 s */
    CHECK_NEAR(m.rtt_min_ms, 40, 1e-9);                /* a sample with no RTT yet (0) does not count */
    CHECK_NEAR(m.rtt_max_ms, 95, 1e-9);
    CHECK_NEAR(m.rtt_mean_ms, 65, 1e-9);               /* (40 + 95 + 60) / 3 */
    CHECK_INT(m.cwnd_max, 80);
    CHECK_NEAR(m.ss_end, 1.5, 1e-9);
    CHECK_INT(m.retrans, 4);
    summarise(t, 2, &m);
    CHECK_NEAR(m.ss_end, -1, 1e-9);                    /* still in slow start */
    summarise(t, 0, &m);
    CHECK_NEAR(m.goodput_mbit, 0, 1e-9);

    kill(k1, SIGKILL), kill(k2, SIGKILL);
    waitpid(k1, NULL, 0), waitpid(k2, NULL, 0);
    return report("test_tcpstat");
}
