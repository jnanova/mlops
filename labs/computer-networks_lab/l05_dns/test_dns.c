/* test_dns.c: the tests of Lab 5 (make test). Steps 5.1 to 5.3 are tested on bytes; for 5.4 and 5.5 the test starts
 * the three servers of the lab (dnsd.py, on 127.0.0.11, .12 and .13, on a free port), a server that answers with a
 * forged reply first (on 127.0.0.14), and one that never answers (on 127.0.0.15). */
#include "dns.h"
#include "labtest.h"
#include "labutil.h"
#include "netutil.h"
#include <arpa/inet.h>
#include <errno.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>

extern double cache_clock;                             /* dns_util.c: moves the clock of the cache on */
static int PORT;
static pid_t kids[8];
static int nkids;

static size_t unhex(const char *h, uint8_t *out) {
    size_t n = 0;
    for (; h[0] && h[1]; h += 2)
        sscanf(h, "%2hhx", &out[n++]);
    return n;
}

static int bind_udp(const char *addr, int port) {
    int fd = socket(AF_INET, SOCK_DGRAM, 0);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons((uint16_t)port)};
    inet_pton(AF_INET, addr, &a.sin_addr);
    if (fd < 0 || bind(fd, (struct sockaddr *)&a, sizeof a) < 0)
        die("test_dns: cannot bind %s port %d", addr, port);
    return fd;
}

static void start_dnsd(const char *addr, const char *zone) {
    char p[8];
    snprintf(p, sizeof p, "%d", PORT);
    pid_t pid = fork();
    if (pid == 0) {
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        execlp("python3", "python3", "dnsd.py", addr, p, zone, (char *)NULL);
        _exit(127);
    }
    kids[nkids++] = pid;
    for (int i = 0; i < 100; i++) {                    /* ready when it accepts a TCP connection */
        int fd = net_connect(addr, p);
        if (fd >= 0) {
            close(fd);
            return;
        }
        ms_sleep(50);
    }
    die("test_dns: dnsd.py did not start on %s", addr);
}

/* On 127.0.0.14: to each query, first a forged reply (another ID, address 6.6.6.6), then the true one (10.0.0.9). */
static void start_liar(void) {
    int fd = bind_udp("127.0.0.14", PORT);
    pid_t pid = fork();
    if (pid == 0) {
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        uint8_t b[512];
        struct sockaddr_storage from;
        for (;;) {
            socklen_t fl = sizeof from;
            ssize_t n = recvfrom(fd, b, sizeof b - 16, 0, (struct sockaddr *)&from, &fl);
            if (n < 12)
                continue;
            b[2] = 0x84, b[3] = 0;                     /* QR, AA, NOERROR; one answer, pointing at the question */
            b[6] = 0, b[7] = 1;
            uint8_t rr[16] = {0xc0, 12, 0, 1, 0, 1, 0, 0, 0, 60, 0, 4, 6, 6, 6, 6};
            memcpy(b + n, rr, 16);
            uint8_t id0 = b[0], id1 = b[1];
            b[0] ^= 0x5a, b[1] ^= 0xa5;                /* the forgery: someone who did not see the ID */
            sendto(fd, b, (size_t)n + 16, 0, (struct sockaddr *)&from, fl);
            b[0] = id0, b[1] = id1;
            b[n + 12] = 10, b[n + 13] = 0, b[n + 14] = 0, b[n + 15] = 9;
            ms_sleep(20);
            sendto(fd, b, (size_t)n + 16, 0, (struct sockaddr *)&from, fl);
        }
    }
    close(fd);
    kids[nkids++] = pid;
}

static void stop_all(void) {
    for (int i = 0; i < nkids; i++) {
        kill(kids[i], SIGTERM);
        waitpid(kids[i], NULL, 0);
    }
}

static int has(const struct dns_result *r, uint16_t type, const char *data) {
    for (int i = 0; i < r->nrr; i++)
        if (r->rr[i].type == type && strcmp(r->rr[i].data, data) == 0)
            return 1;
    return 0;
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    uint8_t q[600], b[DNS_MAXMSG];
    char s[DNS_NAMELEN];
    static struct dns_msg m;

    SECTION("5.1 dns_build_query");
    static const uint8_t want[] = {0x12, 0x34, 0x01, 0x00, 0, 1, 0, 0, 0, 0, 0, 0, 3, 'w', 'w', 'w', 4, 'f', 'o',
                                   'o', 'd', 4, 't', 'e', 's', 't', 0, 0, 1, 0, 1};
    CHECK_INT(dns_build_query(0x1234, "www.food.test", DNS_A, 1, q, sizeof q), 31);
    CHECK(memcmp(q, want, 31) == 0);
    CHECK_INT(dns_build_query(0x1234, "www.food.test.", DNS_A, 1, q, sizeof q), 31);   /* the final dot: optional */
    CHECK(memcmp(q, want, 31) == 0);
    CHECK_INT(dns_build_query(7, "food.test", DNS_MX, 0, q, sizeof q), 12 + 11 + 4);
    CHECK(q[2] == 0 && q[3] == 0 && q[23] == 0 && q[24] == 15);                       /* no RD; type 15, MX */
    CHECK_INT(dns_build_query(7, ".", DNS_NS, 0, q, sizeof q), 17);                   /* the root: one 0 byte */
    CHECK_INT(q[12], 0);
    char l63[64], l64[65], longname[512];
    memset(l63, 'a', 63), l63[63] = '\0';
    memset(l64, 'a', 64), l64[64] = '\0';
    CHECK_INT(dns_build_query(7, l63, DNS_A, 0, q, sizeof q), 12 + 65 + 4);
    CHECK_INT(dns_build_query(7, l64, DNS_A, 0, q, sizeof q), -1);                   /* a label of 64 bytes */
    CHECK_INT(dns_build_query(7, "a..b", DNS_A, 0, q, sizeof q), -1);                /* an empty label */
    CHECK_INT(dns_build_query(7, "", DNS_A, 0, q, sizeof q), -1);
    snprintf(longname, sizeof longname, "%s.%s.%s.%.60s", l63, l63, l63, l63);       /* 4 + 249 + 1 = 254 bytes */
    CHECK_INT(dns_build_query(7, longname, DNS_A, 0, q, sizeof q), 12 + 255 - 1 + 4);
    snprintf(longname, sizeof longname, "%s.%s.%s.%.62s", l63, l63, l63, l63);       /* 256 bytes: too long */
    CHECK_INT(dns_build_query(7, longname, DNS_A, 0, q, sizeof q), -1);
    CHECK_INT(dns_build_query(7, "www.food.test", DNS_A, 0, q, 30), -1);             /* no room */

    SECTION("5.2 dns_read_name");
    /* a reply of the food.test server: www.food.test CNAME api.food.test, and two A records; names compressed */
    size_t n1 = unhex("1234840000010003000000000377777704666f6f6404746573740000010001c00c000500010000012c000603"
                      "617069c010c02b000100010000003c00040a000002c02b000100010000003c00040a000003", b);
    CHECK_INT(n1, 81);
    CHECK_INT(dns_read_name(b, n1, 12, s, sizeof s), 15);
    CHECK_STR(s, "www.food.test.");
    CHECK_INT(dns_read_name(b, n1, 31, s, sizeof s), 2);       /* c0 0c: a pointer to offset 12 */
    CHECK_STR(s, "www.food.test.");
    CHECK_INT(dns_read_name(b, n1, 43, s, sizeof s), 6);       /* 3 api, then c0 10: food.test at offset 16 */
    CHECK_STR(s, "api.food.test.");
    CHECK_INT(dns_read_name(b, n1, 26, s, sizeof s), 1);       /* the 0 byte alone: the root */
    CHECK_STR(s, ".");
    uint8_t loop[] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 'a', 0xc0, 12};
    CHECK_INT(dns_read_name(loop, sizeof loop, 12, s, sizeof s), -1);   /* a, then back to a, for ever */
    uint8_t self[] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0xc0, 12};
    CHECK_INT(dns_read_name(self, sizeof self, 12, s, sizeof s), -1);   /* a pointer to itself */
    uint8_t fwd[] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0xc0, 14, 1, 'a', 0};
    CHECK_INT(dns_read_name(fwd, sizeof fwd, 12, s, sizeof s), -1);     /* a pointer forward */
    CHECK_INT(dns_read_name(b, 20, 12, s, sizeof s), -1);               /* the message ends inside the name */
    uint8_t up[] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 'W', 'w', 'W', 0};
    CHECK_INT(dns_read_name(up, sizeof up, 12, s, sizeof s), 5);
    CHECK_STR(s, "www.");                                               /* names have no case */
    CHECK_INT(dns_read_name(b, n1, 12, s, 10), -1);                     /* no room for the text */

    SECTION("5.3 dns_parse");
    CHECK_INT(dns_parse(b, n1, &m), 0);
    CHECK_INT(m.id, 0x1234);
    CHECK(m.qr && m.aa && !m.tc && !m.rd && m.rcode == DNS_NOERROR);
    CHECK_STR(m.qname, "www.food.test.");
    CHECK_INT(m.qtype, DNS_A);
    CHECK(m.an == 3 && m.ns == 0 && m.ar == 0);
    CHECK_STR(m.rr[0].name, "www.food.test.");
    CHECK_INT(m.rr[0].type, DNS_CNAME);
    CHECK_INT(m.rr[0].ttl, 300);
    CHECK_STR(m.rr[0].data, "api.food.test.");
    CHECK_STR(m.rr[2].name, "api.food.test.");
    CHECK_STR(m.rr[2].data, "10.0.0.3");
    /* a referral of the root server: test. NS ns1.nic.test., and its address as glue */
    size_t n2 = unhex("1234800000010000000100010377777704666f6f6404746573740000010001c015000200010002a300000a03"
                      "6e7331036e6963c015c02b000100010002a30000047f00000c", b);
    CHECK_INT(dns_parse(b, n2, &m), 0);
    CHECK(!m.aa && m.an == 0 && m.ns == 1 && m.ar == 1);
    CHECK(m.rr[0].section == 1 && m.rr[0].type == DNS_NS && m.rr[0].ttl == 172800);
    CHECK_STR(m.rr[0].name, "test.");
    CHECK_STR(m.rr[0].data, "ns1.nic.test.");
    CHECK(m.rr[1].section == 2 && m.rr[1].type == DNS_A);
    CHECK_STR(m.rr[1].data, "127.0.0.12");
    CHECK_INT(dns_parse(b, n2 - 1, &m), -1);                   /* cut short inside the last record */
    CHECK_INT(dns_parse(b, 11, &m), -1);                       /* shorter than a header */
    b[7] = 70;                                                 /* says 70 answers: more than there can be */
    CHECK_INT(dns_parse(b, n2, &m), -1);

    struct sockaddr_in a = {.sin_family = AF_INET};
    socklen_t al = sizeof a;
    int pfd = bind_udp("127.0.0.11", 0);                       /* a free port, for every server of the test */
    getsockname(pfd, (struct sockaddr *)&a, &al);
    PORT = ntohs(a.sin_port);
    close(pfd);
    start_dnsd("127.0.0.11", "zones/root.zone");
    start_dnsd("127.0.0.12", "zones/test.zone");
    start_dnsd("127.0.0.13", "zones/food.zone");
    start_liar();
    int silent = bind_udp("127.0.0.15", PORT);

    SECTION("5.4 dns_ask");
    int tcp;
    ssize_t ql = dns_build_query(0x4242, "api.food.test", DNS_A, 0, q, sizeof q);
    ssize_t n = dns_ask("127.0.0.13", PORT, q, (size_t)ql, b, sizeof b, &tcp);
    CHECK(n > 12 && tcp == 0);
    CHECK(n > 12 && dns_parse(b, (size_t)n, &m) == 0 && m.id == 0x4242 && m.an == 2 && m.aa);
    ql = dns_build_query(0x4343, "big.food.test", DNS_TXT, 0, q, sizeof q);
    n = dns_ask("127.0.0.13", PORT, q, (size_t)ql, b, sizeof b, &tcp);
    CHECK(n > 512 && tcp == 1);                                /* truncated over UDP, then whole over TCP */
    CHECK(n > 512 && dns_parse(b, (size_t)n, &m) == 0 && m.an == 10 && !m.tc);
    ql = dns_build_query(0x4444, "x.test", DNS_A, 0, q, sizeof q);
    n = dns_ask("127.0.0.14", PORT, q, (size_t)ql, b, sizeof b, &tcp);
    CHECK(n > 12 && dns_parse(b, (size_t)n, &m) == 0 && m.an == 1);
    CHECK_STR(m.rr[0].data, "10.0.0.9");                       /* not the forgery, 6.6.6.6, that came first */
    double t0 = now_sec();
    errno = 0;
    n = dns_ask("127.0.0.15", PORT, q, (size_t)ql, b, sizeof b, &tcp);
    double t = now_sec() - t0;
    CHECK(n == -1 && errno == ETIMEDOUT);
    CHECK(t > 2.0 && t < 3.0);                                 /* three tries: 0.3 + 0.6 + 1.2 seconds */
    t0 = now_sec();
    n = dns_ask("127.0.0.16", PORT, q, (size_t)ql, b, sizeof b, &tcp);
    CHECK(n == -1 && errno == ECONNREFUSED && now_sec() - t0 < 1.0);   /* nobody there: no need to wait */

    SECTION("5.5 dns_resolve");
    static struct dns_result r;
    cache_clear();
    CHECK_INT(dns_resolve("www.food.test", DNS_A, "127.0.0.11", PORT, &r, 0), 0);
    CHECK_INT(r.queries, 3);                                   /* the root, test., then food.test */
    CHECK_INT(r.nrr, 3);
    CHECK(r.rr[0].type == DNS_CNAME && has(&r, DNS_A, "10.0.0.2") && has(&r, DNS_A, "10.0.0.3"));
    CHECK_INT(dns_resolve("WWW.Food.Test.", DNS_A, "127.0.0.11", PORT, &r, 0), 0);
    CHECK(r.queries == 0 && r.nrr == 3);                       /* from the cache, CNAME and all */
    CHECK_INT(dns_resolve("food.test", DNS_MX, "127.0.0.11", PORT, &r, 0), 0);
    CHECK(r.queries == 1 && r.nrr == 1 && has(&r, DNS_MX, "10 mail.food.test."));   /* straight to food.test */
    CHECK_INT(dns_resolve("api.food.test", DNS_AAAA, "127.0.0.11", PORT, &r, 0), 0);
    CHECK(r.queries == 1 && has(&r, DNS_AAAA, "fd00::2"));
    CHECK_INT(dns_resolve("big.food.test", DNS_TXT, "127.0.0.11", PORT, &r, 0), 0);
    CHECK_INT(r.nrr, 10);
    CHECK_INT(dns_resolve("nothere.food.test", DNS_A, "127.0.0.11", PORT, &r, 0), 0);
    CHECK(r.rcode == DNS_NXDOMAIN && r.nrr == 0 && r.queries == 1);
    CHECK_INT(dns_resolve("www.nowhere.test", DNS_A, "127.0.0.11", PORT, &r, 0), 0);
    CHECK(r.rcode == DNS_NXDOMAIN && r.queries == 1);          /* the test. server, known from the first referral */
    CHECK_INT(dns_resolve("example.org", DNS_A, "127.0.0.11", PORT, &r, 0), 0);
    CHECK(r.rcode == DNS_NXDOMAIN && r.queries == 1);          /* only the root can say so */
    CHECK_INT(dns_resolve("mail.food.test", DNS_MX, "127.0.0.11", PORT, &r, 0), 0);
    CHECK(r.rcode == DNS_NOERROR && r.nrr == 0);               /* the name exists, but has no MX */
    cache_clock += 61;                                         /* a minute on: the A records (TTL 60) are gone */
    CHECK_INT(dns_resolve("www.food.test", DNS_A, "127.0.0.11", PORT, &r, 0), 0);
    CHECK(r.queries == 1 && r.nrr == 3 && r.rr[0].type == DNS_CNAME);   /* the CNAME (TTL 300) is still there */
    CHECK_INT(dns_resolve("api.food.test", DNS_A, "127.0.0.15", PORT, &(struct dns_result){0}, 0), 0);
    cache_clear();
    CHECK_INT(dns_resolve("www.food.test", DNS_A, "127.0.0.16", PORT, &r, 0), -1);   /* no root server */
    close(silent);
    stop_all();
    return report("test_dns");
}
