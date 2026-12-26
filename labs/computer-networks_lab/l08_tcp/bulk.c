/* bulk.c: the bulk sender and the sink of Lab 8 (given), built on steps 8.1 to 8.3 and 8.5.
 *     ./bulk sink PORT [-r RCVBUF]           takes connections one after another, reads all, prints the rate
 *     ./bulk send HOST PORT BYTES [-c CC] [-l LOG.csv] [-p PERIOD_MS] [-s SNDBUF]
 * The sender sends BYTES bytes with congestion control CC (default: the kernel's), sampling TCP_INFO every
 * PERIOD_MS ms (default 10) into LOG.csv (default out/bulk.csv), and prints a summary of the samples.
 */
#include "tcpstat.h"
#include "labutil.h"
#include "netutil.h"
#include <linux/tcp.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

enum { MAXS = 200000 };

static int sink(int argc, char **argv) {
    int rcvbuf = 0, opt;
    while ((opt = getopt(argc, argv, "r:")) != -1)
        rcvbuf = opt == 'r' ? atoi(optarg) : -1;
    if (optind != argc - 1 || rcvbuf < 0)
        die("usage: bulk sink PORT [-r RCVBUF]");
    int lfd = net_listen(atoi(argv[optind]), 16);
    if (lfd < 0)
        die("bulk sink: port %s", argv[optind]);
    if (rcvbuf > 0)                                    /* set on the listening socket: the connections inherit it, */
        tcp_tune(lfd, NULL, 0, rcvbuf);                /* and so it counts already in the window scale of the SYN */
    static char buf[1 << 16];
    for (;;) {
        int fd = accept(lfd, NULL, NULL);
        if (fd < 0)
            continue;
        double t0 = now_sec();
        long long n = 0;
        ssize_t r;
        while ((r = read(fd, buf, sizeof buf)) > 0)
            n += r;
        double t = now_sec() - t0;
        int rb;
        socklen_t rl = sizeof rb;
        getsockopt(fd, SOL_SOCKET, SO_RCVBUF, &rb, &rl);
        printf("sink: %lld bytes in %.2f s, %.2f Mbit/s (receive buffer %d bytes)\n", n, t, n * 8 / t / 1e6, rb);
        fflush(stdout);
        close(fd);
    }
}

static int send_main(int argc, char **argv) {
    const char *cc = NULL, *logname = "out/bulk.csv";
    int period = 10, sndbuf = 0, opt;
    while ((opt = getopt(argc, argv, "c:l:p:s:")) != -1) {
        if (opt == 'c')
            cc = optarg;
        else if (opt == 'l')
            logname = optarg;
        else if (opt == 'p')
            period = atoi(optarg);
        else if (opt == 's')
            sndbuf = atoi(optarg);
        else
            optind = argc + 1;
    }
    if (optind != argc - 3)
        die("usage: bulk send HOST PORT BYTES [-c CC] [-l LOG.csv] [-p PERIOD_MS] [-s SNDBUF]");
    int fd = net_connect(argv[optind], argv[optind + 1]);
    if (fd < 0)
        die("bulk send: cannot connect to %s port %s", argv[optind], argv[optind + 1]);
    if (tcp_tune(fd, cc, sndbuf, 0) < 0)               /* before any data: slow start begins with the first */
        die("bulk send: no congestion control %s here", cc);
    char used[16] = "";
    socklen_t ul = sizeof used;
    getsockopt(fd, IPPROTO_TCP, TCP_CONGESTION, used, &ul);
    FILE *log = fopen(logname, "w");
    if (!log)
        die("bulk send: cannot write %s", logname);
    long k = send_logged(fd, (size_t)atoll(argv[optind + 2]), log, period);
    fclose(log);
    close(fd);
    if (k < 0)
        die("bulk send: sending failed");
    static struct sample s[MAXS];
    int n = sample_read_csv(logname, s, MAXS);
    struct summary m;
    summarise(s, n, &m);
    summary_print(used, &m);
    return 0;
}

int main(int argc, char **argv) {
    signal(SIGPIPE, SIG_IGN);
    if (argc >= 2 && strcmp(argv[1], "sink") == 0)
        return sink(argc - 1, argv + 1);
    if (argc >= 2 && strcmp(argv[1], "send") == 0)
        return send_main(argc - 1, argv + 1);
    fprintf(stderr, "usage: %s sink PORT [-r RCVBUF] | send HOST PORT BYTES [-c CC] [-l LOG] [-p MS] [-s SNDBUF]\n",
            argv[0]);
    return 2;
}
