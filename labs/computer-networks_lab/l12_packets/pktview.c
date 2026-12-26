/* pktview.c: prints each frame of a pcap file on one line, as parse_packet takes it apart, with the checksum of its
 * segment (given).
 *
 *     ./pktview FILE [COUNT]       for example  ./pktview sample.pcap
 *
 * The columns: the frame's number, its time after the first frame (seconds), its length on the wire, and what it
 * is. "sum ok" or "SUM BAD" is the checksum of the TCP, UDP or ICMP segment, when it could be checked. */
#include "pkt.h"
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: pktview FILE [COUNT]\n");
        return 2;
    }
    long count = argc > 2 ? atol(argv[2]) : 0;
    struct pcap_file pf;
    if (pcap_open(&pf, argv[1]) < 0 || pf.linktype != LINKTYPE_ETHERNET) {
        fprintf(stderr, "pktview: %s is not a pcap file of Ethernet frames\n", argv[1]);
        return 1;
    }
    static uint8_t buf[65536];
    struct pcap_rec r;
    long n = 0, i = 0;
    double t0 = -1;
    while ((count == 0 || i < count) && (n = pcap_next(&pf, buf, sizeof buf, &r)) > 0) {
        if (t0 < 0)
            t0 = r.t;
        struct pinfo p;
        char line[256];
        int rc = parse_packet(buf, (size_t)n, &p), sum = rc == 0 ? l4_checksum_ok(buf, (size_t)n, &p) : -1;
        printf("%3ld %9.6f %5u  %s%s\n", ++i, r.t - t0, r.len, pinfo_str(&p, rc, line, sizeof line),
               sum == 1 ? "  sum ok" : sum == 0 ? "  SUM BAD" : "");
    }
    if (n < 0)
        fprintf(stderr, "pktview: %s is broken after frame %ld\n", argv[1], i);
    pcap_close(&pf);
    return n < 0;
}
