/* livecap.c: captures the frames on a network interface, prints each as pktview does, and may write them to a
 * pcap file that tcpdump and Wireshark read (given; needs root, or CAP_NET_RAW).
 *
 *     sudo ./livecap IFNAME [-c COUNT] [-t SECONDS] [-w FILE] [-p]
 *
 * It stops after COUNT frames, after SECONDS, or on Ctrl-C (or SIGTERM). -p puts the interface in promiscuous
 * mode while it runs, so that frames for other MAC addresses are seen too. */
#include "pkt.h"
#include "labutil.h"
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static volatile sig_atomic_t stop;
static void on_signal(int s) { (void)s, stop = 1; }

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: livecap IFNAME [-c COUNT] [-t SECONDS] [-w FILE] [-p]\n");
        return 2;
    }
    const char *ifname = argv[1], *out = NULL;
    long count = 0;
    double secs = 0;
    int promisc = 0, o;
    optind = 2;
    while ((o = getopt(argc, argv, "c:t:w:p")) != -1)
        switch (o) {
        case 'c': count = atol(optarg); break;
        case 't': secs = atof(optarg); break;
        case 'w': out = optarg; break;
        case 'p': promisc = 1; break;
        default: return 2;
        }
    int fd = cap_open(ifname, promisc);
    if (fd < 0) {
        perror("livecap: cap_open");
        return 1;
    }
    struct pcap_file pf = {0};
    if (out && pcap_create(&pf, out, 65535) < 0) {
        perror(out);
        return 1;
    }
    struct sigaction sa = {.sa_handler = on_signal};   /* no SA_RESTART: a signal ends the wait in poll */
    sigaction(SIGINT, &sa, NULL), sigaction(SIGTERM, &sa, NULL);
    setvbuf(stdout, NULL, _IOLBF, 0);
    static uint8_t buf[65535];
    double start = now_sec(), t0 = -1;
    long i = 0;
    while (!stop && (count == 0 || i < count) && (secs == 0 || now_sec() - start < secs)) {
        struct pcap_rec r;
        long n = cap_next(fd, buf, sizeof buf, 200, &r);
        if (n < 0) {
            perror("livecap: cap_next");
            break;
        }
        if (n == 0)
            continue;
        if (t0 < 0)
            t0 = r.t;
        struct pinfo p;
        char line[256];
        int rc = parse_packet(buf, (size_t)n, &p);
        printf("%3ld %9.6f %5u  %s\n", ++i, r.t - t0, r.len, pinfo_str(&p, rc, line, sizeof line));
        if (out && pcap_write(&pf, buf, &r) < 0) {
            perror(out);
            break;
        }
    }
    pcap_close(&pf);
    close(fd);
    fprintf(stderr, "livecap: %ld frames on %s%s%s\n", i, ifname, out ? ", written to " : "", out ? out : "");
    return 0;
}
