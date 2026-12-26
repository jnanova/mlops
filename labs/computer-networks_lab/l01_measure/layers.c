/* layers.c: one line for each frame of a pcap file, read with parse_frame (1.3), with the length the frame had on
 * the wire (the capture may keep only its first bytes); the IPv4 header checksum is
 * checked with inet_checksum (1.2): over a correct header, checksum field included, it gives 0.
 *     ./layers FILE.pcap [MAX]
 */
#include "labutil.h"
#include "measure.h"
#include "pcaplite.h"
#include <arpa/inet.h>
#include <stdio.h>
#include <stdlib.h>

static void flags(uint8_t f, char *s) {
    const char *names = "FSRPAU";
    int k = 0;
    for (int i = 0; i < 6; i++)
        if (f & (1 << i))
            s[k++] = names[i];
    s[k] = '\0';
}

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: %s FILE.pcap [MAX]\n", argv[0]);
        return 2;
    }
    int max = argc > 2 ? atoi(argv[2]) : 1000000;
    struct pcap_in p;
    if (pcap_open_in(&p, argv[1]) < 0)
        die("layers: %s is not a pcap file", argv[1]);
    uint8_t f[65536];
    double t, t0 = -1;
    long len;
    int n = 0;
    while (n < max && (len = pcap_next_frame(&p, f, sizeof f, &t)) > 0) {
        n++;
        if (t0 < 0)
            t0 = t;
        struct layers L;
        if (parse_frame(f, (size_t)len, &L) < 0) {
            printf("%3d %8.3f ms %5ld B  (not IPv4)\n", n, (t - t0) * 1e3, len);
            continue;
        }
        char s[INET_ADDRSTRLEN], d[INET_ADDRSTRLEN], fl[8] = "";
        uint32_t sa = htonl(L.src), da = htonl(L.dst);
        inet_ntop(AF_INET, &sa, s, sizeof s);
        inet_ntop(AF_INET, &da, d, sizeof d);
        int ok = inet_checksum(f + L.ip_off, (size_t)L.ip_hlen) == 0;
        if (L.proto == 6)
            flags(L.tcp_flags, fl);
        printf("%3d %8.3f ms %5d B  %s:%u > %s:%u  %s %-3s  ttl %u  ip-sum %s  data %d B\n", n, (t - t0) * 1e3,
               14 + L.ip_total,
               s, L.sport, d, L.dport, L.proto == 6 ? "TCP" : L.proto == 17 ? "UDP" : "IP?", fl, L.ttl,
               ok ? "ok" : "BAD", L.payload_len);
    }
    pcap_close_in(&p);
    return 0;
}
