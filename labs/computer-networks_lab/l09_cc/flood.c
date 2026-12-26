/* flood.c: TCP flows to fill a link (given).
 *     ./flood sink PORT                       takes flows (a thread each), reads all, prints each one's rate
 *     ./flood send HOST PORT SECONDS CC [-o FILE]   sends for SECONDS with congestion control CC, prints the rate
 *                                             (with -o, also writes the rate in Mbit/s, alone, to FILE)
 * The sender's rate counts the bytes the receiver has acknowledged (TCP_INFO), not the bytes written: what is
 * written may still wait in the send buffer, which can hold seconds of data at these rates.
 */
#include "labutil.h"
#include "netutil.h"
#include <linux/tcp.h>
#include <netinet/in.h>
#include <pthread.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static void *drain(void *arg) {
    int fd = (int)(intptr_t)arg;
    static _Thread_local char b[1 << 16];
    double t0 = now_sec();
    long long n = 0;
    ssize_t r;
    while ((r = read(fd, b, sizeof b)) > 0)
        n += r;
    double t = now_sec() - t0;
    printf("sink: a flow of %lld bytes in %.1f s, %.2f Mbit/s\n", n, t, n * 8 / t / 1e6);
    fflush(stdout);
    close(fd);
    return NULL;
}

int main(int argc, char **argv) {
    signal(SIGPIPE, SIG_IGN);
    if (argc == 3 && strcmp(argv[1], "sink") == 0) {
        int lfd = net_listen(atoi(argv[2]), 16);
        if (lfd < 0)
            die("flood sink: port %s", argv[2]);
        for (;;) {
            int fd = accept(lfd, NULL, NULL);
            pthread_t t;
            if (fd >= 0 && pthread_create(&t, NULL, drain, (void *)(intptr_t)fd) == 0)
                pthread_detach(t);
        }
    }
    if ((argc != 6 && argc != 8) || strcmp(argv[1], "send") != 0 || (argc == 8 && strcmp(argv[6], "-o") != 0)) {
        fprintf(stderr, "usage: %s sink PORT | send HOST PORT SECONDS CC [-o FILE]\n", argv[0]);
        return 2;
    }
    int fd = net_connect(argv[2], argv[3]);
    if (fd < 0)
        die("flood send: cannot connect to %s port %s", argv[2], argv[3]);
    if (setsockopt(fd, IPPROTO_TCP, TCP_CONGESTION, argv[5], (socklen_t)strlen(argv[5])) < 0)
        die("flood send: no congestion control %s", argv[5]);
    static char b[1 << 16];
    double t0 = now_sec(), secs = atof(argv[4]);
    while (now_sec() - t0 < secs)
        if (write(fd, b, sizeof b) <= 0)
            die("flood send: the connection broke");
    struct tcp_info ti = {0};
    socklen_t tl = sizeof ti;
    getsockopt(fd, IPPROTO_TCP, TCP_INFO, &ti, &tl);
    double t = now_sec() - t0, mbit = (double)(ti.tcpi_bytes_acked - 1) * 8 / t / 1e6;   /* less the SYN */
    printf("%-5s %.2f Mbit/s over %.1f s\n", argv[5], mbit, t);
    if (argc == 8) {
        FILE *f = fopen(argv[7], "w");
        if (f)
            fprintf(f, "%.2f\n", mbit), fclose(f);
    }
    close(fd);
    return 0;
}
