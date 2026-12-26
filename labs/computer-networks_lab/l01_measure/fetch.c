/* fetch.c: fetches SIZE bytes from serve on a new TCP connection and compares the time with predict_fetch (1.4).
 *     ./fetch HOST PORT RATE_MBIT RTT_MS SIZE...
 * For each size: the predicted time, the measured time (from connect to the last byte) and their ratio.
 */
#include "labutil.h"
#include "measure.h"
#include "netutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

static double fetch_once(const char *host, const char *port, long long size) {
    static char buf[65536];
    double t0 = now_sec();
    int fd = net_connect(host, port);
    if (fd < 0)
        die("fetch: connect to %s port %s", host, port);
    char req[32];
    int n = snprintf(req, sizeof req, "%lld\n", size);
    if (io_write_all(fd, req, (size_t)n) != n)
        die("fetch: write");
    long long got = 0;
    ssize_t r;
    while ((r = read(fd, buf, sizeof buf)) > 0)
        got += r;
    double t = now_sec() - t0;
    close(fd);
    if (got != size)
        die("fetch: got %lld bytes, expected %lld", got, size);
    return t;
}

int main(int argc, char **argv) {
    if (argc < 6) {
        fprintf(stderr, "usage: %s HOST PORT RATE_MBIT RTT_MS SIZE...\n", argv[0]);
        return 2;
    }
    double rate = atof(argv[3]) * 1e6, rtt = atof(argv[4]) / 1000;
    printf("%10s %12s %12s %7s\n", "bytes", "predicted", "measured", "ratio");
    for (int i = 5; i < argc; i++) {
        long long size = atoll(argv[i]);
        double p = predict_fetch((size_t)size, rate, rtt);
        double m = fetch_once(argv[1], argv[2], size);
        printf("%10lld %9.1f ms %9.1f ms %7.2f\n", size, p * 1e3, m * 1e3, m / p);
        fflush(stdout);
    }
    return 0;
}
