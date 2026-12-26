/* flows.c: the flows in a pcap file, most bytes first (given).
 *
 *     ./flows FILE                 for example  ./flows sample.pcap
 *
 * A flow is the packets between two ends (address and port) with one protocol, in either direction; a ping is a
 * flow by its identifier. a is the end that is first by the order of flow_key (not always the one that began). */
#include "pkt.h"
#include <stdio.h>
#include <stdlib.h>
#include <sys/socket.h>

static const char *proto_name(const struct flowkey *k, char *b) {
    switch (k->proto) {
    case PROTO_TCP: return k->family == 4 ? "TCP" : "TCP6";
    case PROTO_UDP: return k->family == 4 ? "UDP" : "UDP6";
    case PROTO_ICMP: return "ICMP";
    case PROTO_ICMPV6: return "ICMP6";
    }
    sprintf(b, "%d", k->proto);
    return b;
}

static const char *end(const struct flowkey *k, const uint8_t *a, int port, char *b, size_t n) {
    char s[64];
    int fam = k->family == 4 ? AF_INET : AF_INET6;
    addr_str(fam, a, s, sizeof s);
    if (k->proto != PROTO_TCP && k->proto != PROTO_UDP)
        snprintf(b, n, "%s", s);                       /* ICMP has no ports: the id is shown apart */
    else
        snprintf(b, n, fam == AF_INET6 ? "[%s]:%d" : "%s:%d", s, port);
    return b;
}

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: flows FILE\n");
        return 2;
    }
    struct pcap_file pf;
    if (pcap_open(&pf, argv[1]) < 0) {
        fprintf(stderr, "flows: %s is not a pcap file\n", argv[1]);
        return 1;
    }
    struct flowtab t;
    if (flowtab_init(&t, 16) < 0)
        return 1;
    static uint8_t buf[65536];
    struct pcap_rec r;
    long n, frames = 0, notip = 0, bad = 0;
    while ((n = pcap_next(&pf, buf, sizeof buf, &r)) > 0) {
        struct pinfo p;
        int rc = parse_packet(buf, (size_t)n, &p);
        frames++;
        if (rc == 1)
            notip++;
        else if (rc < 0)
            bad++;
        else if (flow_add(&t, &p, r.len, r.t) == NULL)
            return 1;
    }
    pcap_close(&pf);
    const struct flow **fl = malloc((t.n ? t.n : 1) * sizeof *fl);
    if (!fl)
        return 1;
    size_t k = flow_sorted(&t, fl);
    printf("%-5s %-21s %-21s %11s %15s %8s  %s\n", "", "end a", "end b", "packets", "bytes", "seconds", "flags or id");
    printf("%-5s %-21s %-21s %5s %5s %7s %7s\n", "", "", "", "a>b", "b>a", "a>b", "b>a");
    for (size_t i = 0; i < k; i++) {
        const struct flow *f = fl[i];
        char pb[8], a[64], b[64], fs[8], extra[24] = "";
        if (f->k.proto == PROTO_TCP)
            snprintf(extra, sizeof extra, "  %s", flags_str(f->flags, fs));
        else if ((f->k.proto == PROTO_ICMP || f->k.proto == PROTO_ICMPV6) && f->k.pa != 0)
            snprintf(extra, sizeof extra, "  id %d", f->k.pa);
        else if (f->k.proto == PROTO_ICMP || f->k.proto == PROTO_ICMPV6)
            snprintf(extra, sizeof extra, "  not echoes");   /* errors, for example: they have no id */
        printf("%-5s %-21s %-21s %5llu %5llu %7llu %7llu %8.3f%s\n", proto_name(&f->k, pb),
               end(&f->k, f->k.a, f->k.pa, a, sizeof a), end(&f->k, f->k.b, f->k.pb, b, sizeof b),
               (unsigned long long)f->pkts[0], (unsigned long long)f->pkts[1], (unsigned long long)f->bytes[0],
               (unsigned long long)f->bytes[1], f->last - f->first, extra);
    }
    printf("%ld frames, %zu flows; frames not IP: %ld, malformed: %ld\n", frames, t.n, notip, bad);
    free(fl);
    flowtab_free(&t);
    return n < 0;
}
