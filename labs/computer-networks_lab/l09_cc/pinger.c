/* pinger.c: the round-trip time, probed with UDP (given), built on step 9.4.
 *     ./pinger HOST PORT COUNT INTERVAL_MS [-o OUT.csv]
 * Sends COUNT probes, one every INTERVAL_MS, to an echo server (echod), and prints the percentiles of the RTT;
 * with -o, writes each probe's time and RTT to OUT.csv (an RTT of -1: lost).
 */
#include "cc.h"
#include "labutil.h"
#include "netutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char **argv) {
    const char *out = NULL;
    int opt;
    while ((opt = getopt(argc, argv, "o:")) != -1)
        out = opt == 'o' ? optarg : NULL;
    if (optind != argc - 4) {
        fprintf(stderr, "usage: %s HOST PORT COUNT INTERVAL_MS [-o OUT.csv]\n", argv[0]);
        return 2;
    }
    int count = atoi(argv[optind + 2]), interval = atoi(argv[optind + 3]);
    struct sockaddr_storage to;
    socklen_t tl;
    int fd = net_udp(argv[optind], argv[optind + 1], &to, &tl);
    if (fd < 0 || count < 1)
        die("pinger: %s port %s", argv[optind], argv[optind + 1]);
    double *rtt = malloc((size_t)count * sizeof *rtt), *ok = malloc((size_t)count * sizeof *ok);
    int got = ping_run(fd, (struct sockaddr *)&to, tl, count, interval, 1000, rtt);
    if (got < 0)
        die("pinger: sending failed");
    int n = 0;
    for (int i = 0; i < count; i++)
        if (rtt[i] >= 0)
            ok[n++] = rtt[i];
    qsort(ok, (size_t)n, sizeof *ok, cmp_double);
    printf("%d probes, %d lost; RTT (ms) ", count, count - got);
    if (n > 0)
        printf("p50 %.1f  p90 %.1f  p99 %.1f  max %.1f\n", percentile(ok, (size_t)n, 50), percentile(ok, (size_t)n, 90),
               percentile(ok, (size_t)n, 99), ok[n - 1]);
    else
        printf("none came back\n");
    if (out) {
        FILE *f = fopen(out, "w");
        if (!f)
            die("pinger: cannot write %s", out);
        fprintf(f, "t_s,rtt_ms\n");
        for (int i = 0; i < count; i++)
            fprintf(f, "%.3f,%.3f\n", i * interval / 1000.0, rtt[i]);
        fclose(f);
    }
    return 0;
}
