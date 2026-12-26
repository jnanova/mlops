/* test_pkt.c: the tests of Lab 12 (make test). 12.1 to 12.4 read the frames of sample.pcap (made by mkpcap.py) and
 * frames changed from them; 12.5 captures on the loopback interface if it runs as root, and checks that it is
 * refused (EPERM) to a user who is not. */
#include "pkt.h"
#include "labtest.h"
#include "labutil.h"
#include <arpa/inet.h>
#include <errno.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define NF 21
static uint8_t fr[NF][2048];
static size_t cl[NF];
static struct pcap_rec rec[NF];

static void put(const char *path, const void *b, size_t n) {
    FILE *f = fopen(path, "wb");
    if (f) {
        fwrite(b, 1, n, f);
        fclose(f);
    }
}

static long next_of(const char *path, uint8_t *buf, size_t cap, struct pcap_rec *r, int *open_rc) {
    struct pcap_file p;
    *open_rc = pcap_open(&p, path);
    if (*open_rc < 0)
        return -9;
    long n = pcap_next(&p, buf, cap, r);
    pcap_close(&p);
    return n;
}

/* a copy of frame i with n bytes put in at offset at (n may be 0); its length */
static size_t widen(int i, size_t at, const uint8_t *ins, size_t n, uint8_t *out) {
    memcpy(out, fr[i], at);
    memcpy(out + at, ins, n);
    memcpy(out + at + n, fr[i] + at, cl[i] - at);
    return cl[i] + n;
}

static void set16(uint8_t *b, unsigned v) { b[0] = (uint8_t)(v >> 8), b[1] = (uint8_t)v; }
static unsigned get16t(const uint8_t *b) { return (unsigned)(b[0] << 8 | b[1]); }

int main(void) {
    mkdir("out", 0755);
    struct pcap_file pf;
    struct pcap_rec r;
    uint8_t b[2048];
    long n;
    int orc;

    SECTION("12.1 pcap_open and pcap_next");
    CHECK_INT(pcap_open(&pf, "sample.pcap"), 0);
    CHECK(pf.big == 0 && pf.nanos == 0 && pf.snaplen == 65535 && pf.linktype == 1);
    int k = 0;
    while (k < NF && (n = pcap_next(&pf, fr[k], sizeof fr[k], &rec[k])) > 0)
        cl[k++] = (size_t)n;
    CHECK_INT(k, NF);
    CHECK_INT(pcap_next(&pf, b, sizeof b, &r), 0);     /* the end */
    pcap_close(&pf);
    CHECK_NEAR(rec[0].t, 1764547200.0, 1e-6);
    CHECK_NEAR(rec[1].t - rec[0].t, 0.00025, 1e-6);    /* a double holds 1.7e9 s to about 0.2 us */
    CHECK(cl[0] == 60 && rec[0].caplen == 60 && rec[0].len == 60);
    CHECK(cl[3] == 113 && rec[3].len == 113);
    CHECK(cl[NF - 1] == 96 && rec[NF - 1].caplen == 96 && rec[NF - 1].len == 1454);   /* kept in part */
    CHECK(fr[0][12] == 0x08 && fr[0][13] == 0x00 && fr[18][12] == 0x08 && fr[18][13] == 0x06);
    pcap_open(&pf, "sample.pcap");
    for (int i = 0; i < 3; i++)
        pcap_next(&pf, b, sizeof b, &r);
    CHECK_INT(pcap_next(&pf, b, 20, &r), 20);          /* frame 4, 113 bytes: 20 kept, the rest skipped */
    CHECK(r.caplen == 20 && r.len == 113);
    CHECK(pcap_next(&pf, b, sizeof b, &r) == 110 && r.len == 110);   /* frame 5 read whole, from its start */
    pcap_close(&pf);
    static const uint8_t be[] = {0xa1, 0xb2, 0x3c, 0x4d, 0, 2, 0, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0xff, 0xff,
                                 0, 0, 0, 1,                                       /* big-endian, nanoseconds */
                                 0, 0, 0x03, 0xe8, 0x1d, 0xcd, 0x65, 0x00, 0, 0, 0, 4, 0, 0, 0, 60,
                                 0xde, 0xad, 0xbe, 0xef};
    put("out/be.pcap", be, sizeof be);
    CHECK_INT(pcap_open(&pf, "out/be.pcap"), 0);
    CHECK(pf.big == 1 && pf.nanos == 1 && pf.snaplen == 65535 && pf.linktype == 1);
    CHECK_INT(pcap_next(&pf, b, sizeof b, &r), 4);
    CHECK(r.caplen == 4 && r.len == 60 && b[0] == 0xde && b[3] == 0xef);
    CHECK_NEAR(r.t, 1000.5, 1e-9);                     /* 1000 s and 500,000,000 ns */
    CHECK_INT(pcap_next(&pf, b, sizeof b, &r), 0);
    pcap_close(&pf);
    uint8_t le[24 + 16 + 60];
    FILE *sf = fopen("sample.pcap", "rb");
    if (!sf || fread(le, 1, sizeof le, sf) != sizeof le)
        return 1;
    fclose(sf);
    put("out/cut1.pcap", le, 24 + 10);                 /* cut in a frame header */
    CHECK(next_of("out/cut1.pcap", b, sizeof b, &r, &orc) == -1 && orc == 0);
    put("out/cut2.pcap", le, 24 + 16 + 30);            /* cut in a frame */
    CHECK(next_of("out/cut2.pcap", b, sizeof b, &r, &orc) == -1 && orc == 0);
    uint8_t huge[24 + 16 + 60];
    memcpy(huge, le, sizeof huge);
    huge[24 + 8 + 3] = 0x7f;                           /* bytes kept: 0x7f00003c, more than any frame */
    put("out/huge.pcap", huge, sizeof huge);
    CHECK(next_of("out/huge.pcap", b, sizeof b, &r, &orc) == -1 && orc == 0);
    put("out/empty.pcap", le, 0);
    CHECK_INT(pcap_open(&pf, "out/empty.pcap"), -1);
    uint8_t notpcap[24];
    memcpy(notpcap, "%PDF-1.7 this is no pcap", 24);
    put("out/no.pcap", notpcap, 24);
    CHECK_INT(pcap_open(&pf, "out/no.pcap"), -1);
    CHECK_INT(pcap_open(&pf, "out/no-such-file.pcap"), -1);
    struct pcap_file w;                                /* the given writer: what it writes, 12.1 reads back */
    CHECK_INT(pcap_create(&w, "out/copy.pcap", 65535), 0);
    for (int i = 0; i < NF; i++)
        pcap_write(&w, fr[i], &rec[i]);
    pcap_close(&w);
    int same = pcap_open(&pf, "out/copy.pcap") == 0;
    for (int i = 0; same && i < NF; i++)
        same = pcap_next(&pf, b, sizeof b, &r) == (long)cl[i] && memcmp(b, fr[i], cl[i]) == 0 &&
               r.len == rec[i].len && r.t > rec[i].t - 1e-6 && r.t < rec[i].t + 1e-6;
    CHECK(same && pcap_next(&pf, b, sizeof b, &r) == 0);
    pcap_close(&pf);

    SECTION("12.2 parse_packet");
    struct pinfo p;
    uint8_t x[2048];
    size_t xn;
    CHECK_INT(parse_packet(fr[0], cl[0], &p), 0);      /* the SYN */
    CHECK(p.family == AF_INET && p.vlan == -1 && p.ethertype == 0x0800 && p.proto == 6 && p.ttl == 64);
    CHECK(p.l3_off == 14 && p.l4_off == 34 && p.sport == 40000 && p.dport == 8080 && p.tcp_flags == TCP_SYN);
    CHECK(p.src[0] == 10 && p.src[3] == 1 && p.dst[3] == 2 && p.frag == 0 && p.truncated == 0);
    CHECK(p.l4_len == 24 && p.payload_off == 58 && p.payload_len == 0);   /* 60 bytes, of which 2 are padding */
    CHECK(parse_packet(fr[1], cl[1], &p) == 0 && p.tcp_flags == (TCP_SYN | TCP_ACK) && p.sport == 8080);
    CHECK(parse_packet(fr[3], cl[3], &p) == 0 && p.payload_len == 59 && p.tcp_flags == (TCP_PSH | TCP_ACK));
    CHECK(memcmp(fr[3] + p.payload_off, "GET /api/product/", 17) == 0);
    CHECK(parse_packet(fr[8], cl[8], &p) == 0 && p.proto == 17 && p.sport == 53000 && p.dport == 53);
    CHECK(p.l4_len == 39 && p.payload_len == 31);
    CHECK(parse_packet(fr[10], cl[10], &p) == 0 && p.proto == 1 && p.icmp_type == 8 && p.icmp_code == 0);
    CHECK(p.sport == 0x4242 && p.dport == 0x4242 && p.l4_len == 40 && p.payload_len == 32);
    CHECK(parse_packet(fr[11], cl[11], &p) == 0 && p.icmp_type == 0 && p.ttl == 63);
    CHECK_INT(parse_packet(fr[12], cl[12], &p), 0);    /* with a VLAN tag */
    CHECK(p.vlan == 20 && p.ethertype == 0x0800 && p.l3_off == 18 && p.l4_off == 38 && p.dport == 5001);
    CHECK(p.payload_len == 12 && memcmp(fr[12] + p.payload_off, "telemetry 42", 12) == 0);
    CHECK_INT(parse_packet(fr[13], cl[13], &p), 0);    /* IPv6 */
    CHECK(p.family == AF_INET6 && p.ethertype == 0x86DD && p.l4_off == 54 && p.proto == 6 && p.ttl == 64);
    CHECK(p.src[0] == 0xfd && p.src[15] == 1 && p.dst[15] == 2 && p.sport == 40001 && p.dport == 443);
    CHECK(parse_packet(fr[16], cl[16], &p) == 0 && p.proto == 17 && p.l4_len == 39 && p.dport == 53);
    CHECK(parse_packet(fr[17], cl[17], &p) == 0 && p.proto == 58 && p.icmp_type == 128 && p.sport == 7);
    CHECK(p.payload_len == 14 && memcmp(fr[17] + p.payload_off, "ping over IPv6", 14) == 0);
    CHECK(parse_packet(fr[18], cl[18], &p) == 1 && p.ethertype == 0x0806 && p.family == 0);   /* ARP */
    CHECK_INT(parse_packet(fr[20], cl[20], &p), 0);    /* kept in part: the headers are all there */
    CHECK(p.truncated == 1 && p.l4_len == 1420 && p.payload_len == 1400 && p.dport == 40003);
    static const uint8_t opts[4] = {1, 1, 1, 0};       /* IPv4 options: three NOPs and an end of list */
    xn = widen(8, 34, opts, 4, x);
    x[14] = 0x46, set16(x + 16, get16t(x + 16) + 4);   /* IHL 6, and 4 more bytes in all */
    CHECK(parse_packet(x, xn, &p) == 0 && p.l4_off == 38 && p.sport == 53000 && p.l4_len == 39);
    memcpy(x, fr[0], cl[0]);
    x[14] = 0x44;                                      /* IHL 4: a header shorter than 20 bytes */
    CHECK_INT(parse_packet(x, cl[0], &p), -1);
    x[14] = 0x65;                                      /* says IPv4 in Ethernet, IPv6 in the header */
    CHECK_INT(parse_packet(x, cl[0], &p), -1);
    x[14] = 0x45, set16(x + 16, 16);                   /* a total length shorter than the header */
    CHECK_INT(parse_packet(x, cl[0], &p), -1);
    memcpy(x, fr[0], cl[0]);
    x[46] = 0x40;                                      /* TCP data offset 4 */
    CHECK_INT(parse_packet(x, cl[0], &p), -1);
    CHECK_INT(parse_packet(fr[0], 13, &p), -1);        /* not even an Ethernet header */
    CHECK_INT(parse_packet(fr[0], 30, &p), -1);        /* cut in the IP header */
    CHECK_INT(parse_packet(fr[0], 40, &p), -1);        /* cut in the TCP header */
    memcpy(x, fr[8], cl[8]);
    set16(x + 20, 0x2003);                             /* more fragments, and an offset of 3 x 8 bytes */
    CHECK(parse_packet(x, cl[8], &p) == 0 && p.frag == 1 && p.sport == 0 && p.l4_off == 34);
    memcpy(x, fr[8], cl[8]);
    set16(x + 20, 0x2000);                             /* the first fragment: it has the UDP header */
    CHECK(parse_packet(x, cl[8], &p) == 0 && p.frag == 0 && p.sport == 53000);
    static const uint8_t hbh[8] = {17, 0, 1, 4, 0, 0, 0, 0};   /* hop-by-hop: next UDP, 8 bytes, a PadN */
    xn = widen(16, 54, hbh, 8, x);
    x[20] = 0, set16(x + 18, get16t(x + 18) + 8);      /* next header 0, and 8 more bytes of payload */
    CHECK(parse_packet(x, xn, &p) == 0 && p.proto == 17 && p.l4_off == 62 && p.l4_len == 39 && p.sport == 53001);
    static const uint8_t outer[4] = {0x88, 0xa8, 0x00, 0x64};  /* an 802.1ad tag (VLAN 100) outside the 802.1Q */
    xn = widen(12, 12, outer, 4, x);
    CHECK(parse_packet(x, xn, &p) == 0 && p.vlan == 20 && p.l3_off == 22 && p.sport == 5000);

    SECTION("12.3 csum_add and l4_checksum_ok");
    static const uint8_t rfc[8] = {0x00, 0x01, 0xf2, 0x03, 0xf4, 0xf5, 0xf6, 0xf7};   /* RFC 1071, section 3 */
    CHECK_INT(csum_add(0, rfc, 8), 0xddf2);
    CHECK_INT(csum_add(0, rfc, 7), 0xddf2 - 0xf7);     /* the odd byte: as if a zero followed */
    static const uint8_t carry[4] = {0xff, 0xff, 0x00, 0x01};
    CHECK_INT(csum_add(0, carry, 4), 0x0001);          /* 0xffff + 1 = 0x10000: the carry goes back in */
    CHECK_INT(csum_add(0xddf2, rfc, 0), 0xddf2);
    int good = 1;
    for (int i = 0; i < 18; i++)
        good = good && parse_packet(fr[i], cl[i], &p) == 0 && l4_checksum_ok(fr[i], cl[i], &p) == 1;
    CHECK(good);                                       /* TCP, UDP, ICMP over IPv4 and IPv6, with a VLAN tag */
    parse_packet(fr[19], cl[19], &p);
    CHECK_INT(l4_checksum_ok(fr[19], cl[19], &p), 0);  /* the bit flipped on the way */
    parse_packet(fr[20], cl[20], &p);
    CHECK_INT(l4_checksum_ok(fr[20], cl[20], &p), -1); /* not kept whole */
    parse_packet(fr[18], cl[18], &p);
    CHECK_INT(l4_checksum_ok(fr[18], cl[18], &p), -1); /* ARP */
    memcpy(x, fr[0], cl[0]);
    x[33] ^= 1;                                        /* the destination address: TCP covers it (pseudo-header) */
    parse_packet(x, cl[0], &p);
    CHECK_INT(l4_checksum_ok(x, cl[0], &p), 0);
    memcpy(x, fr[10], cl[10]);
    x[33] ^= 1;                                        /* ICMP over IPv4 does not */
    parse_packet(x, cl[10], &p);
    CHECK_INT(l4_checksum_ok(x, cl[10], &p), 1);
    x[50] ^= 1;                                        /* but it covers its own data */
    CHECK_INT(l4_checksum_ok(x, cl[10], &p), 0);
    memcpy(x, fr[17], cl[17]);
    x[53] ^= 1;                                        /* ICMPv6 has a pseudo-header */
    parse_packet(x, cl[17], &p);
    CHECK_INT(l4_checksum_ok(x, cl[17], &p), 0);
    memcpy(x, fr[12], cl[12]);
    x[44] = x[45] = 0, x[50] ^= 1;                     /* UDP over IPv4, no checksum: the data is not checked */
    parse_packet(x, cl[12], &p);
    CHECK_INT(l4_checksum_ok(x, cl[12], &p), 1);
    memcpy(x, fr[16], cl[16]);
    x[60] = x[61] = 0;                                 /* over IPv6 the UDP checksum must be there */
    parse_packet(x, cl[16], &p);
    CHECK_INT(l4_checksum_ok(x, cl[16], &p), 0);
    xn = widen(8, 34, opts, 4, x);
    x[14] = 0x46, set16(x + 16, get16t(x + 16) + 4);
    parse_packet(x, xn, &p);
    CHECK_INT(l4_checksum_ok(x, xn, &p), 1);           /* IPv4 options are not in the pseudo-header */
    xn = widen(16, 54, hbh, 8, x);
    x[20] = 0, set16(x + 18, get16t(x + 18) + 8);
    parse_packet(x, xn, &p);
    CHECK_INT(l4_checksum_ok(x, xn, &p), 1);           /* nor are IPv6 extension headers: UDP's length, 17 */
    memcpy(x, fr[8], cl[8]);
    set16(x + 20, 0x0003);
    parse_packet(x, cl[8], &p);
    CHECK_INT(l4_checksum_ok(x, cl[8], &p), -1);       /* a later fragment */

    SECTION("12.4 fnv1a, flow_key and flow_add");
    CHECK_INT(fnv1a("", 0), 0x811c9dc5);
    CHECK_INT(fnv1a("a", 1), 0xe40c292c);
    CHECK_INT(fnv1a("foobar", 6), 0xbf9cf968);
    struct flowkey k0, k1;
    struct pinfo q;
    parse_packet(fr[0], cl[0], &p), parse_packet(fr[1], cl[1], &q);
    CHECK_INT(flow_key(&p, &k0), 0);                   /* 10.0.0.1 is before 10.0.0.2: the SYN goes a to b */
    CHECK_INT(flow_key(&q, &k1), 1);                   /* and the SYN-ACK b to a */
    CHECK(memcmp(&k0, &k1, sizeof k0) == 0);
    CHECK(k0.family == 4 && k0.proto == 6 && k0.pa == 40000 && k0.pb == 8080 && k0.a[3] == 1 && k0.b[3] == 2);
    int zero = 1;
    for (int i = 4; i < 16; i++)
        zero = zero && k0.a[i] == 0 && k0.b[i] == 0;
    CHECK(zero);
    memset(&q, 0, sizeof q);
    q.family = AF_INET, q.proto = 6, q.sport = 9000, q.dport = 80;
    q.src[0] = q.dst[0] = 127, q.src[3] = q.dst[3] = 1;
    CHECK(flow_key(&q, &k1) == 1 && k1.pa == 80 && k1.pb == 9000);   /* the same address: the ports decide */
    struct flowtab t;
    flowtab_init(&t, 4);
    for (int i = 0; i < NF; i++)
        if (parse_packet(fr[i], cl[i], &p) == 0)
            flow_add(&t, &p, rec[i].len, rec[i].t);
    CHECK(t.n == 9 && t.cap == 16);                    /* 4 -> 8 -> 16, never more than 3/4 full */
    parse_packet(fr[0], cl[0], &p);
    struct flow *f = flow_add(&t, &p, 0, rec[7].t);    /* nothing more: just to find it */
    CHECK(f != NULL && t.n == 9);
    CHECK(f && f->pkts[0] == 6 && f->pkts[1] == 3 && f->bytes[0] == 353 && f->bytes[1] == 230);
    CHECK(f && f->flags == (TCP_SYN | TCP_FIN | TCP_PSH | TCP_ACK));
    CHECK(f && f->first == rec[0].t && f->last == rec[7].t);
    parse_packet(fr[11], cl[11], &p);
    f = flow_add(&t, &p, 0, 0);
    CHECK(f && f->k.proto == 1 && f->k.pa == 0x4242 && f->pkts[0] == 1 && f->pkts[1] == 2);
    flowtab_free(&t);
    flowtab_init(&t, 1);
    memset(&q, 0, sizeof q);
    q.family = AF_INET, q.proto = 17, q.dport = 53;
    q.src[0] = 10, q.dst[0] = 192, q.dst[1] = 168, q.dst[3] = 1;
    for (int i = 0; i < 10000; i++) {
        q.src[2] = (uint8_t)(i >> 8), q.src[3] = (uint8_t)i, q.sport = (uint16_t)(40000 + i % 7);
        flow_add(&t, &q, 100, i);
    }
    CHECK(t.n == 10000 && t.cap == 16384);
    int found = 1;
    for (int i = 0; i < 10000; i++) {                  /* each one again, from the other end */
        struct pinfo rq = q;
        memcpy(rq.src, q.dst, 4), memset(rq.dst, 0, 4);
        rq.dst[0] = 10, rq.dst[2] = (uint8_t)(i >> 8), rq.dst[3] = (uint8_t)i;
        rq.sport = 53, rq.dport = (uint16_t)(40000 + i % 7);
        f = flow_add(&t, &rq, 60, i + 0.5);
        found = found && f && f->pkts[0] == 1 && f->pkts[1] == 1 && f->bytes[0] == 100 && f->bytes[1] == 60;
    }
    CHECK(found && t.n == 10000);
    flowtab_free(&t);

    SECTION("12.5 cap_open and cap_next");
    errno = 0;
    CHECK(cap_open("nosuchif0", 0) == -1 && errno == ENODEV);
    int st = 1;
    if (geteuid() == 0) {                              /* as root: a child that gives it up must be refused */
        pid_t pid = fork();
        if (pid == 0) {
            if (setgid(65534) < 0 || setuid(65534) < 0)
                _exit(2);
            errno = 0;
            int rc = cap_open("lo", 0);
            _exit(rc == -1 && errno == EPERM ? 0 : 1);
        }
        waitpid(pid, &st, 0);
        CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 0);
    } else {
        errno = 0;
        CHECK(cap_open("lo", 0) == -1 && errno == EPERM);
    }
    int u = socket(AF_INET, SOCK_DGRAM, 0);
    double t0 = now_sec();
    CHECK_INT(cap_next(u, b, sizeof b, 100, &r), 0);   /* nothing comes: it waits 100 ms, then gives up */
    CHECK(now_sec() - t0 > 0.09 && now_sec() - t0 < 0.3);
    close(u);
    if (geteuid() != 0) {
        printf("test_pkt: 12.5 captured nothing: run sudo ./test_pkt to test capturing on lo\n");
        return report("test_pkt");
    }
    int fd = cap_open("lo", 0);
    CHECK(fd >= 0);
    int rx = socket(AF_INET, SOCK_DGRAM, 0), tx = socket(AF_INET, SOCK_DGRAM, 0);
    struct sockaddr_in me = {.sin_family = AF_INET, .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    socklen_t ml = sizeof me;
    bind(rx, (struct sockaddr *)&me, sizeof me);       /* a port of its own, so that nothing else is counted */
    getsockname(rx, (struct sockaddr *)&me, &ml);
    unsigned port = ntohs(me.sin_port);
    static char msg[500];
    memset(msg, 'z', sizeof msg);
    memcpy(msg, "probe 12.5", 10);
    sendto(tx, msg, 10, 0, (struct sockaddr *)&me, sizeof me);
    sendto(tx, msg, sizeof msg, 0, (struct sockaddr *)&me, sizeof me);
    int seen = 0, seen_big = 0, ok = 1;
    double until = now_sec() + 0.5;
    while (now_sec() < until) {                        /* half a second of whatever lo carries */
        n = cap_next(fd, b, 64, 100, &r);
        if (n <= 0 || parse_packet(b, (size_t)n, &p) != 0 || p.proto != 17 || p.dport != port)
            continue;
        if (r.len == 14 + 20 + 8 + 10) {
            seen++;
            ok = ok && n == 52 && r.caplen == 52 && memcmp(b + p.payload_off, "probe 12.5", 10) == 0;
        } else if (r.len == 14 + 20 + 8 + sizeof msg) {
            seen_big++;
            ok = ok && n == 64 && r.caplen == 64 && p.truncated == 1;   /* 64 of the 542 bytes kept */
        }
        ok = ok && fabs(r.t - (double)time(NULL)) < 5;  /* the time of day, as in a pcap file */
    }
    CHECK_INT(seen, 1);                                /* once: lo's copy going out is left out */
    CHECK_INT(seen_big, 1);
    CHECK(ok);
    close(fd), close(rx), close(tx);
    return report("test_pkt");
}
