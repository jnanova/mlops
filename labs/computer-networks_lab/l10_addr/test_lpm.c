/* test_lpm.c: the tests of Lab 10 (make test). */
#include "lpm.h"
#include "labtest.h"
#include <arpa/inet.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>

static const char *str(const struct prefix *p) {
    static char b[2][64];
    static int k;
    k ^= 1;
    return prefix_str(p, b[k], sizeof b[k]);
}

static uint8_t *a4(const char *s) {
    static uint8_t a[4][16];
    static int k;
    k = (k + 1) % 4;
    memset(a[k], 0, 16);
    inet_pton(strchr(s, ':') ? AF_INET6 : AF_INET, s, a[k]);
    return a[k];
}

int main(void) {
    struct prefix p;

    SECTION("10.1 prefix_parse");
    CHECK_INT(prefix_parse("10.1.0.0/16", &p), 0);
    CHECK(p.family == AF_INET && p.len == 16 && p.a[0] == 10 && p.a[1] == 1 && p.a[2] == 0);
    CHECK_INT(prefix_parse("192.168.1.7", &p), 0);
    CHECK(p.len == 32 && p.a[3] == 7);                 /* an address alone: all 32 bits */
    CHECK_INT(prefix_parse("0.0.0.0/0", &p), 0);
    CHECK_INT(p.len, 0);
    CHECK_INT(prefix_parse("2001:db8:a00::/40", &p), 0);
    CHECK(p.family == AF_INET6 && p.len == 40 && p.a[0] == 0x20 && p.a[1] == 0x01 && p.a[4] == 0x0a);
    CHECK_STR(str(&p), "2001:db8:a00::/40");
    CHECK_INT(prefix_parse("fd00::1", &p), 0);
    CHECK_INT(p.len, 128);
    CHECK_INT(prefix_parse("10.1.2.3/16", &p), -1);    /* bits set beyond the prefix */
    CHECK_INT(prefix_parse("10.1.0.0/33", &p), -1);
    CHECK_INT(prefix_parse("10.1.0.0/", &p), -1);
    CHECK_INT(prefix_parse("10.1.0.0/1x", &p), -1);
    CHECK_INT(prefix_parse("10.1.0/16", &p), -1);
    CHECK_INT(prefix_parse("2001:db8::/129", &p), -1);
    CHECK_INT(prefix_parse("2001:db8::1/64", &p), -1);
    CHECK_INT(prefix_parse("172.16.0.0/12", &p), 0);
    CHECK_INT(prefix_parse("172.31.0.0/12", &p), -1);  /* 172.31 has a bit set past the twelfth */

    SECTION("10.2 prefix_contains");
    prefix_parse("172.16.0.0/12", &p);
    CHECK_INT(prefix_contains(&p, AF_INET, a4("172.31.255.255")), 1);
    CHECK_INT(prefix_contains(&p, AF_INET, a4("172.32.0.0")), 0);
    CHECK_INT(prefix_contains(&p, AF_INET, a4("172.15.255.255")), 0);
    CHECK_INT(prefix_contains(&p, AF_INET6, a4("::ac10:1")), 0);         /* another family: never */
    prefix_parse("0.0.0.0/0", &p);
    CHECK_INT(prefix_contains(&p, AF_INET, a4("8.8.8.8")), 1);
    prefix_parse("2001:db8:a00::/40", &p);
    CHECK_INT(prefix_contains(&p, AF_INET6, a4("2001:db8:aff:1::9")), 1);
    CHECK_INT(prefix_contains(&p, AF_INET6, a4("2001:db8:b00::")), 0);
    prefix_parse("10.0.0.5", &p);
    CHECK_INT(prefix_contains(&p, AF_INET, a4("10.0.0.5")), 1);
    CHECK_INT(prefix_contains(&p, AF_INET, a4("10.0.0.4")), 0);

    SECTION("10.3 trie_insert and trie_lookup");
    struct trie t;
    trie_init(&t);
    const char *routes[] = {"0.0.0.0/0", "10.0.0.0/8", "10.1.0.0/16", "10.1.2.0/24", "10.1.2.128/25",
                            "192.168.0.0/16", "2001:db8::/32", "2001:db8:1::/48", "::/0"};
    for (int i = 0; i < 9; i++) {
        prefix_parse(routes[i], &p);
        CHECK_INT(trie_insert(&t, &p, (uint32_t)i), 0);
    }
    uint32_t h = 99;
    int len = -1;
    CHECK(trie_lookup(&t, AF_INET, a4("10.1.2.200"), &h, &len) == 1 && h == 4 && len == 25);
    CHECK(trie_lookup(&t, AF_INET, a4("10.1.2.100"), &h, &len) == 1 && h == 3 && len == 24);
    CHECK(trie_lookup(&t, AF_INET, a4("10.1.9.9"), &h, &len) == 1 && h == 2 && len == 16);
    CHECK(trie_lookup(&t, AF_INET, a4("10.200.0.1"), &h, &len) == 1 && h == 1 && len == 8);
    CHECK(trie_lookup(&t, AF_INET, a4("8.8.8.8"), &h, &len) == 1 && h == 0 && len == 0);   /* the default */
    CHECK(trie_lookup(&t, AF_INET6, a4("2001:db8:1:2::3"), &h, &len) == 1 && h == 7 && len == 48);
    CHECK(trie_lookup(&t, AF_INET6, a4("2001:db8:2::3"), &h, &len) == 1 && h == 6 && len == 32);
    CHECK(trie_lookup(&t, AF_INET6, a4("fe80::1"), &h, &len) == 1 && h == 8 && len == 0);
    prefix_parse("10.1.0.0/16", &p);
    trie_insert(&t, &p, 42);                           /* the same prefix again: replaced */
    CHECK(trie_lookup(&t, AF_INET, a4("10.1.9.9"), &h, &len) == 1 && h == 42);
    long nodes = t.nodes;
    prefix_parse("10.1.2.0/23", &p);
    trie_insert(&t, &p, 43);                           /* a node already on the path: no new node */
    CHECK_INT(t.nodes, nodes);
    prefix_parse("10.1.2.5", &p);
    trie_insert(&t, &p, 44);
    CHECK(trie_lookup(&t, AF_INET, a4("10.1.2.5"), &h, &len) == 1 && h == 44 && len == 32);
    CHECK(trie_lookup(&t, AF_INET, a4("10.1.3.5"), &h, &len) == 1 && h == 43 && len == 23);
    trie_free(&t);
    struct trie e;
    trie_init(&e);
    CHECK_INT(trie_lookup(&e, AF_INET, a4("1.2.3.4"), &h, &len), 0);    /* no routes, no default */
    prefix_parse("10.0.0.0/8", &p);
    trie_insert(&e, &p, 1);
    CHECK_INT(trie_lookup(&e, AF_INET, a4("11.0.0.1"), &h, &len), 0);
    CHECK_INT(trie_lookup(&e, AF_INET6, a4("::1"), &h, &len), 0);
    trie_free(&e);
    static struct route r[5001];                       /* against the linear search, on a made-up table */
    size_t n = routes_make(r, 5000, 3);
    trie_init(&t);
    for (size_t i = 0; i < n; i++)
        trie_insert(&t, &r[i].p, r[i].nexthop);
    int agree = 1;
    srand(1);
    for (int i = 0; i < 3000; i++) {
        uint8_t a[16] = {0};
        uint32_t v = (uint32_t)rand() << 1 ^ (uint32_t)rand(), h1 = 0, h2 = 0;
        int l1 = -1, l2 = -1;
        if (i % 3 == 0)                                /* an address inside a route, often */
            memcpy(&v, r[(size_t)i % n].p.a, 4), v ^= htonl((uint32_t)rand() & 0xff);
        else
            v = htonl(v);
        memcpy(a, &v, 4);
        agree = agree && trie_lookup(&t, AF_INET, a, &h1, &l1) == lpm_linear(r, n, AF_INET, a, &h2, &l2) &&
                h1 == h2 && l1 == l2;
    }
    CHECK(agree);
    trie_free(&t);

    SECTION("10.4 prefix_split and prefix_hosts");
    struct prefix out[300];
    prefix_parse("192.168.10.0/24", &p);
    CHECK_INT(prefix_split(&p, 26, out, 300), 4);
    CHECK_STR(str(&out[0]), "192.168.10.0/26");
    CHECK_STR(str(&out[1]), "192.168.10.64/26");
    CHECK_STR(str(&out[3]), "192.168.10.192/26");
    CHECK_INT(prefix_split(&p, 24, out, 300), 1);
    CHECK_INT(prefix_split(&p, 23, out, 300), -1);     /* shorter than the prefix */
    CHECK_INT(prefix_split(&p, 33, out, 300), -1);
    CHECK_INT(prefix_split(&p, 32, out, 300), 256);
    CHECK_STR(str(&out[255]), "192.168.10.255/32");
    CHECK_INT(prefix_split(&p, 32, out, 255), -1);     /* no room for all */
    prefix_parse("10.0.0.0/8", &p);
    CHECK_INT(prefix_split(&p, 10, out, 300), 4);
    CHECK_STR(str(&out[3]), "10.192.0.0/10");
    prefix_parse("2001:db8::/32", &p);
    CHECK_INT(prefix_split(&p, 34, out, 300), 4);
    CHECK_STR(str(&out[2]), "2001:db8:8000::/34");
    prefix_parse("2001:db8:a00::/40", &p);
    CHECK_INT(prefix_split(&p, 48, out, 300), 256);    /* a /40 gives 256 sites of /48 */
    CHECK_STR(str(&out[255]), "2001:db8:aff::/48");
    prefix_parse("192.168.10.0/24", &p);
    CHECK_INT(prefix_hosts(&p), 254);
    prefix_parse("192.168.10.0/30", &p);
    CHECK_INT(prefix_hosts(&p), 2);
    prefix_parse("192.168.10.0/31", &p);
    CHECK_INT(prefix_hosts(&p), 2);
    prefix_parse("192.168.10.9", &p);
    CHECK_INT(prefix_hosts(&p), 1);
    prefix_parse("10.0.0.0/8", &p);
    CHECK_INT(prefix_hosts(&p), 16777214);
    prefix_parse("0.0.0.0/0", &p);
    CHECK(prefix_hosts(&p) == 4294967294ULL);
    return report("test_lpm");
}
