/* pkt_util.c: the given parts of Lab 12: the pcap writer, printing a packet and its flow, and the table's memory. */
#include "pkt.h"
#include <arpa/inet.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>

static void put32le(uint8_t *b, uint32_t x) {
    for (int i = 0; i < 4; i++)
        b[i] = (uint8_t)(x >> (8 * i));
}

int pcap_create(struct pcap_file *p, const char *path, uint32_t snaplen) {
    memset(p, 0, sizeof *p);
    if ((p->f = fopen(path, "wb")) == NULL)
        return -1;
    uint8_t h[24] = {0};
    put32le(h, 0xa1b2c3d4);
    h[4] = 2, h[6] = 4;                                /* version 2.4 */
    put32le(h + 16, snaplen);
    put32le(h + 20, LINKTYPE_ETHERNET);
    p->snaplen = snaplen, p->linktype = LINKTYPE_ETHERNET;
    if (fwrite(h, 1, sizeof h, p->f) != sizeof h) {
        fclose(p->f);
        p->f = NULL;
        return -1;
    }
    return 0;
}

int pcap_write(struct pcap_file *p, const uint8_t *buf, const struct pcap_rec *r) {
    uint8_t h[16];
    uint32_t sec = (uint32_t)r->t, usec = (uint32_t)((r->t - sec) * 1e6 + 0.5);
    if (usec >= 1000000)
        sec++, usec -= 1000000;
    put32le(h, sec), put32le(h + 4, usec), put32le(h + 8, r->caplen), put32le(h + 12, r->len);
    if (fwrite(h, 1, sizeof h, p->f) != sizeof h || fwrite(buf, 1, r->caplen, p->f) != r->caplen)
        return -1;
    return 0;
}

void pcap_close(struct pcap_file *p) {
    if (p->f)
        fclose(p->f);
    p->f = NULL;
}

const char *addr_str(int family, const uint8_t *a, char *buf, size_t n) {
    if (!inet_ntop(family == AF_INET6 ? AF_INET6 : AF_INET, a, buf, (socklen_t)n))
        snprintf(buf, n, "?");
    return buf;
}

const char *flags_str(uint8_t flags, char *buf) {
    static const struct { uint8_t bit; char c; } f[] = {
        {TCP_FIN, 'F'}, {TCP_SYN, 'S'}, {TCP_RST, 'R'}, {TCP_PSH, 'P'}, {0x20, 'U'}, {TCP_ACK, '.'}};
    int k = 0;
    for (size_t i = 0; i < sizeof f / sizeof f[0]; i++)
        if (flags & f[i].bit)
            buf[k++] = f[i].c;                         /* as tcpdump writes them: "." is ACK */
    buf[k] = '\0';
    if (k == 0)
        strcpy(buf, "none");
    return buf;
}

static const char *icmp_name(int v6, int type) {
    static const struct { int v6, type; const char *name; } t[] = {
        {0, 0, "echo reply"}, {0, 3, "destination unreachable"}, {0, 8, "echo request"}, {0, 11, "time exceeded"},
        {1, 1, "destination unreachable"}, {1, 2, "packet too big"}, {1, 3, "time exceeded"},
        {1, 128, "echo request"}, {1, 129, "echo reply"}, {1, 133, "router solicitation"},
        {1, 134, "router advertisement"}, {1, 135, "neighbour solicitation"}, {1, 136, "neighbour advertisement"}};
    for (size_t i = 0; i < sizeof t / sizeof t[0]; i++)
        if (t[i].v6 == v6 && t[i].type == type)
            return t[i].name;
    return NULL;
}

/* "10.0.0.1:40000", or "[fd00::1]:443" for IPv6 */
static const char *end_str(int family, const uint8_t *a, int port, char *buf, size_t n) {
    char s[INET6_ADDRSTRLEN];
    addr_str(family, a, s, sizeof s);
    if (port < 0)
        snprintf(buf, n, "%s", s);
    else
        snprintf(buf, n, family == AF_INET6 ? "[%s]:%d" : "%s:%d", s, port);
    return buf;
}

const char *pinfo_str(const struct pinfo *p, int rc, char *buf, size_t n) {
    if (rc < 0) {
        snprintf(buf, n, "malformed, or cut short in its headers");
        return buf;
    }
    char vl[24] = "";
    if (p->vlan >= 0)
        snprintf(vl, sizeof vl, "vlan %d ", p->vlan);
    if (rc == 1) {
        const char *what = p->ethertype == ETHERTYPE_ARP ? "ARP" : p->ethertype == 0x88CC ? "LLDP" : "?";
        snprintf(buf, n, "%s%s (EtherType 0x%04x), not IP", vl, what, p->ethertype);
        return buf;
    }
    char s[64], d[64], fl[8], rest[96];
    int ports = !p->frag && (p->proto == PROTO_TCP || p->proto == PROTO_UDP);
    end_str(p->family, p->src, ports ? p->sport : -1, s, sizeof s);
    end_str(p->family, p->dst, ports ? p->dport : -1, d, sizeof d);
    if (p->frag)
        snprintf(rest, sizeof rest, "proto %d, a later fragment", p->proto);
    else if (p->proto == PROTO_TCP)
        snprintf(rest, sizeof rest, "TCP [%s] len %zu", flags_str(p->tcp_flags, fl), p->payload_len);
    else if (p->proto == PROTO_UDP)
        snprintf(rest, sizeof rest, "UDP len %zu", p->payload_len);
    else if (p->proto == PROTO_ICMP || p->proto == PROTO_ICMPV6) {
        int v6 = p->proto == PROTO_ICMPV6;
        const char *name = icmp_name(v6, p->icmp_type);
        int echo = p->sport != 0 || p->dport != 0;
        if (name && echo)
            snprintf(rest, sizeof rest, "%s %s id %d", v6 ? "ICMPv6" : "ICMP", name, p->sport);
        else if (name)
            snprintf(rest, sizeof rest, "%s %s, code %d", v6 ? "ICMPv6" : "ICMP", name, p->icmp_code);
        else
            snprintf(rest, sizeof rest, "%s type %d code %d", v6 ? "ICMPv6" : "ICMP", p->icmp_type, p->icmp_code);
    } else
        snprintf(rest, sizeof rest, "proto %d", p->proto);
    snprintf(buf, n, "%s%s %s > %s %s, %s %d%s", vl, p->family == AF_INET ? "IPv4" : "IPv6", s, d, rest,
             p->family == AF_INET ? "ttl" : "hlim", p->ttl, p->truncated ? " [cut short]" : "");
    return buf;
}

int flowtab_init(struct flowtab *t, size_t cap) {
    if (cap == 0 || (cap & (cap - 1)) != 0)
        return -1;                                     /* a power of two, so that hash & (cap - 1) is a slot */
    t->slot = calloc(cap, sizeof *t->slot);
    t->cap = cap, t->n = 0;
    return t->slot ? 0 : -1;
}

void flowtab_free(struct flowtab *t) {
    free(t->slot);
    t->slot = NULL, t->cap = t->n = 0;
}

static int by_bytes(const void *x, const void *y) {
    const struct flow *a = *(const struct flow *const *)x, *b = *(const struct flow *const *)y;
    uint64_t ba = a->bytes[0] + a->bytes[1], bb = b->bytes[0] + b->bytes[1];
    if (ba != bb)
        return ba < bb ? 1 : -1;                       /* the most bytes first */
    return (a->first > b->first) - (a->first < b->first);
}

size_t flow_sorted(const struct flowtab *t, const struct flow **out) {
    size_t k = 0;
    for (size_t i = 0; i < t->cap; i++)
        if (t->slot[i].used)
            out[k++] = &t->slot[i];
    qsort(out, k, sizeof *out, by_bytes);
    return k;
}
