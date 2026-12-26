/* test_link.c: the tests of Lab 13 (make test). All are computations on frames made here: no network is used. */
#include "link.h"
#include "labtest.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const uint8_t A[6] = {2, 0, 0, 0, 1, 1}, B[6] = {2, 0, 0, 0, 1, 2}, C[6] = {2, 0, 0, 0, 1, 3},
                     D[6] = {2, 0, 0, 0, 1, 4}, E[6] = {2, 0, 0, 0, 1, 5}, ALL[6] = {255, 255, 255, 255, 255, 255};

/* an untagged frame (no FCS) from src to dst, 60 bytes */
static size_t frame(uint8_t *f, const uint8_t *dst, const uint8_t *src) {
    memset(f, 0, 60);
    memcpy(f, dst, 6), memcpy(f + 6, src, 6);
    f[12] = 0x08, f[13] = 0x00;
    return 60;
}

/* the same with an 802.1Q tag of VLAN vid: 64 bytes */
static size_t tagged(uint8_t *f, const uint8_t *dst, const uint8_t *src, int vid) {
    memset(f, 0, 64);
    memcpy(f, dst, 6), memcpy(f + 6, src, 6);
    f[12] = 0x81, f[13] = 0x00, f[14] = (uint8_t)(vid >> 8), f[15] = (uint8_t)vid, f[16] = 0x08, f[17] = 0x00;
    return 64;
}

static int same_set(const int *out, int k, const int *want, int n) {
    if (k != n)
        return 0;
    for (int i = 0; i < n; i++)
        if (out[i] != want[i])
            return 0;
    return 1;
}

int main(void) {
    srand(503);

    SECTION("13.1 crc32_bitwise and crc32_fast");
    CHECK_INT(crc32_bitwise((const uint8_t *)"123456789", 9), CRC32_CHECK);
    CHECK_INT(crc32_fast((const uint8_t *)"123456789", 9), CRC32_CHECK);
    CHECK_INT(crc32_bitwise((const uint8_t *)"", 0), 0);
    CHECK_INT(crc32_fast((const uint8_t *)"a", 1), 0xe8b7be43);
    const char *fox = "The quick brown fox jumps over the lazy dog";
    CHECK_INT(crc32_fast((const uint8_t *)fox, strlen(fox)), 0x414fa339);
    static const uint8_t z[2] = {0, 0};
    CHECK(crc32_bitwise(z, 1) != crc32_bitwise(z, 2));     /* leading zeros count: the register starts at ones */
    static uint8_t r[2048];
    int agree = 1;
    for (int t = 0; t < 300; t++) {
        size_t n = (size_t)(rand() % 2000);
        for (size_t i = 0; i < n; i++)
            r[i] = (uint8_t)rand();
        agree = agree && crc32_bitwise(r, n) == crc32_fast(r, n);
    }
    CHECK(agree);

    SECTION("13.2 eth_build and eth_fcs_ok");
    uint8_t f[1600], g[1600];
    CHECK_INT(eth_build(f, B, A, 0x0800, (const uint8_t *)"hello", 5), 64);
    CHECK(memcmp(f, B, 6) == 0 && memcmp(f + 6, A, 6) == 0 && f[12] == 0x08 && f[13] == 0x00);
    CHECK(memcmp(f + 14, "hello", 5) == 0);
    int zeros = 1;
    for (int i = 19; i < 60; i++)
        zeros = zeros && f[i] == 0;
    CHECK(zeros);                                      /* padded with zeros to 60 bytes */
    uint32_t c = crc32_bitwise(f, 60);
    CHECK(f[60] == (c & 0xff) && f[61] == (c >> 8 & 0xff) && f[62] == (c >> 16 & 0xff) && f[63] == c >> 24);
    CHECK_INT(eth_fcs_ok(f, 64), 1);
    static const uint8_t arpreq[28] = {0, 1, 8, 0, 6, 4, 0, 1, 2, 0, 0, 0, 1, 1, 10, 0, 1, 1,
                                       0, 0, 0, 0, 0, 0, 10, 0, 1, 2};
    CHECK_INT(eth_build(f, ALL, A, 0x0806, arpreq, 28), 64);
    CHECK(f[60] == 0x61 && f[61] == 0xff && f[62] == 0xf9 && f[63] == 0x01);   /* as zlib.crc32 computes it */
    for (int i = 0; i < 1500; i++)
        r[i] = (uint8_t)rand();
    CHECK_INT(eth_build(f, B, A, 0x0800, r, 1500), 1518);
    CHECK_INT(eth_build(f, B, A, 0x0800, r, 1501), 0);
    CHECK_INT(eth_build(f, B, A, 0x0800, r, 1500), 1518);
    CHECK_INT(eth_fcs_ok(f, 1518), 1);
    CHECK_INT(crc32_fast(f, 1518), CRC32_RESIDUE);
    int caught = 1;
    for (int bit = 0; bit < 1518 * 8; bit++) {         /* every one-bit error */
        f[bit / 8] ^= (uint8_t)(1 << bit % 8);
        caught = caught && !eth_fcs_ok(f, 1518);
        f[bit / 8] ^= (uint8_t)(1 << bit % 8);
    }
    CHECK(caught);
    caught = 1;
    for (int len = 2; len <= 32; len++)                /* every burst of 2 to 32 bits, in the first 100 bytes */
        for (int at = 0; at + len <= 800; at++) {
            memcpy(g, f, 1518);
            for (int i = 0; i < len; i++)
                if (i == 0 || i == len - 1 || rand() % 2)   /* a burst: its first and last bits are wrong */
                    g[(at + i) / 8] ^= (uint8_t)(1 << (at + i) % 8);
            caught = caught && !eth_fcs_ok(g, 1518);
        }
    CHECK(caught);
    CHECK_INT(eth_fcs_ok(f, 63), 0);                   /* a runt */
    CHECK_INT(eth_build(g, B, A, 0x0800, r, 46), 64);  /* 46 bytes of data: no padding needed */
    CHECK(memcmp(g + 14, r, 46) == 0 && eth_fcs_ok(g, 64));

    SECTION("13.3 arp_build and arp_parse");
    struct arp a = {.op = 1, .spa = {10, 0, 1, 1}, .tpa = {10, 0, 1, 2}}, b2;
    memcpy(a.sha, A, 6);
    uint8_t af[64];
    CHECK_INT(arp_build(af, &a), 42);
    CHECK(memcmp(af, ALL, 6) == 0 && memcmp(af + 6, A, 6) == 0 && af[12] == 0x08 && af[13] == 0x06);
    CHECK(memcmp(af + 14, arpreq, 28) == 0);           /* byte for byte the request above */
    CHECK_INT(arp_parse(af, 42, &b2), 0);
    CHECK(b2.op == 1 && memcmp(&a, &b2, sizeof a) == 0);
    struct arp rep = {.op = 2, .spa = {10, 0, 1, 2}, .tpa = {10, 0, 1, 1}};
    memcpy(rep.sha, B, 6), memcpy(rep.tha, A, 6);
    CHECK_INT(arp_build(af, &rep), 42);
    CHECK(memcmp(af, A, 6) == 0 && memcmp(af + 6, B, 6) == 0);   /* a reply goes back to the asker alone */
    memset(af + 42, 0, 18);
    CHECK(arp_parse(af, 60, &b2) == 0 && b2.op == 2 && memcmp(b2.sha, B, 6) == 0 && b2.spa[3] == 2);
    CHECK_INT(arp_parse(af, 41, &b2), -1);
    uint8_t bad[60];
    memcpy(bad, af, 60), bad[13] = 0x00;               /* EtherType 0x0800 */
    CHECK_INT(arp_parse(bad, 60, &b2), -1);
    memcpy(bad, af, 60), bad[15] = 6;                  /* hardware type 6 */
    CHECK_INT(arp_parse(bad, 60, &b2), -1);
    memcpy(bad, af, 60), bad[16] = 0x86, bad[17] = 0xdd;   /* protocol IPv6 */
    CHECK_INT(arp_parse(bad, 60, &b2), -1);
    memcpy(bad, af, 60), bad[21] = 3;                  /* operation 3 */
    CHECK_INT(arp_parse(bad, 60, &b2), -1);

    SECTION("13.4 mac_learn and mac_lookup");
    static struct sw s;
    sw_init(&s, 4, 300);
    mac_learn(&s, A, 1, 0, 0);
    CHECK_INT(mac_lookup(&s, A, 1, 0), 0);
    CHECK_INT(mac_lookup(&s, B, 1, 0), FLOOD);
    mac_learn(&s, A, 1, 2, 1);                         /* A moved to port 2 */
    CHECK(mac_lookup(&s, A, 1, 1) == 2 && s.moved == 1 && s.learnt == 1);
    CHECK_INT(mac_lookup(&s, A, 1, 301), 2);           /* 300 s since it was heard: not yet more than the aging */
    CHECK_INT(mac_lookup(&s, A, 1, 301.5), FLOOD);     /* forgotten */
    CHECK(s.aged == 1 && mac_lookup(&s, A, 1, 301.5) == FLOOD && s.aged == 1);
    mac_learn(&s, A, 10, 1, 400);
    CHECK(mac_lookup(&s, A, 10, 400) == 1 && mac_lookup(&s, A, 20, 400) == FLOOD);   /* learnt in VLAN 10 only */
    long before = s.learnt;
    mac_learn(&s, ALL, 1, 3, 400);
    static const uint8_t mcast[6] = {0x01, 0x00, 0x5e, 0x00, 0x00, 0xfb};
    mac_learn(&s, mcast, 1, 3, 400);
    CHECK_INT(s.learnt, before);                       /* group addresses are never learnt */
    CHECK(mac_lookup(&s, ALL, 1, 400) == FLOOD && mac_lookup(&s, mcast, 1, 400) == FLOOD);
    mac_learn(&s, B, 10, 3, 401), mac_learn(&s, B, 10, 3, 500);
    CHECK(mac_lookup(&s, B, 10, 750) == 3);            /* the second frame refreshed it: 250 s, not 349 */
    sw_init(&s, 4, 300);
    uint8_t m[6] = {2, 0, 0, 0, 0, 0};
    for (int i = 0; i < SW_TABLE + 10; i++) {          /* more stations than entries */
        m[4] = (uint8_t)(i >> 8), m[5] = (uint8_t)i;
        mac_learn(&s, m, 1, i % 4, i * 0.01);
    }
    CHECK_INT(s.learnt, SW_TABLE + 10);
    int gone = 1, kept = 1;
    for (int i = 0; i < SW_TABLE + 10; i++) {
        m[4] = (uint8_t)(i >> 8), m[5] = (uint8_t)i;
        if (i < 10)
            gone = gone && mac_lookup(&s, m, 1, 3) == FLOOD;   /* the 10 oldest made room */
        else
            kept = kept && mac_lookup(&s, m, 1, 3) == i % 4;
    }
    CHECK(gone && kept);

    SECTION("13.5 sw_input and vlan_egress");
    uint8_t x[64], y[80];
    int out[SW_PORTS], vid = -1, k;
    sw_init(&s, 4, 300);
    s.port[0].vid = 10, s.port[1].vid = 10, s.port[2].vid = 20;     /* 0, 1 in VLAN 10; 2 in VLAN 20 */
    s.port[3].vid = 1, s.port[3].trunk = 1;                         /* 3 a trunk, native VLAN 1 */
    k = sw_input(&s, 0, x, frame(x, ALL, A), 1, &vid, out);
    CHECK(vid == 10 && same_set(out, k, (int[]){1, 3}, 2));         /* a broadcast in VLAN 10: not to port 2 */
    k = sw_input(&s, 1, x, frame(x, A, B), 2, &vid, out);
    CHECK(vid == 10 && same_set(out, k, (int[]){0}, 1));            /* A is known: to its port alone */
    k = sw_input(&s, 0, x, frame(x, B, A), 3, &vid, out);
    CHECK(same_set(out, k, (int[]){1}, 1));
    k = sw_input(&s, 2, x, frame(x, A, C), 4, &vid, out);
    CHECK(vid == 20 && same_set(out, k, (int[]){3}, 1));            /* A is not known in VLAN 20: flooded there */
    CHECK_INT(sw_input(&s, 0, x, tagged(x, B, A, 10), 5, &vid, out), 0);   /* a tag on an access port */
    k = sw_input(&s, 3, x, tagged(x, A, D, 10), 6, &vid, out);
    CHECK(vid == 10 && same_set(out, k, (int[]){0}, 1));            /* from the trunk, in VLAN 10, to A */
    CHECK_INT(mac_lookup(&s, D, 10, 6), 3);
    k = sw_input(&s, 0, x, frame(x, D, A), 7, &vid, out);
    CHECK(same_set(out, k, (int[]){3}, 1));
    k = sw_input(&s, 3, x, frame(x, ALL, D), 8, &vid, out);
    CHECK(vid == 1 && k == 0);                         /* untagged on the trunk: VLAN 1, which no other port has */
    k = sw_input(&s, 3, x, tagged(x, ALL, D, 0), 9, &vid, out);
    CHECK(vid == 1 && k == 0);                         /* a priority tag (VLAN 0): the native VLAN too */
    CHECK_INT(sw_input(&s, 3, x, tagged(x, ALL, D, 4095), 10, &vid, out), 0);
    mac_learn(&s, E, 10, 0, 11);                       /* E is on port 0, as A is (a hub, or a host behind one) */
    CHECK_INT(sw_input(&s, 0, x, frame(x, E, A), 11, &vid, out), 0);   /* filtered: E has it already */
    CHECK_INT(sw_input(&s, 4, x, frame(x, E, A), 11, &vid, out), 0);   /* no port 4 */
    size_t n = frame(x, B, A);
    x[20] = 0x5a, x[59] = 0xa5;
    size_t yn = vlan_egress(&s, 3, 10, x, n, y);
    CHECK(yn == 64 && memcmp(y, x, 12) == 0 && y[12] == 0x81 && y[13] == 0x00 && y[14] == 0 && y[15] == 10);
    CHECK(memcmp(y + 16, x + 12, 48) == 0);            /* the rest moved along by the 4 bytes of the tag */
    uint8_t w[80];
    CHECK_INT(vlan_egress(&s, 0, 10, y, yn, w), 60);   /* the tag taken off for an access port */
    CHECK(memcmp(w, x, 60) == 0);
    CHECK(vlan_egress(&s, 1, 10, x, n, w) == 60 && memcmp(w, x, 60) == 0);   /* untagged stays untagged */
    CHECK(vlan_egress(&s, 3, 1, x, n, w) == 60 && memcmp(w, x, 60) == 0);    /* the native VLAN: untagged */
    yn = vlan_egress(&s, 3, 300, x, n, y);
    CHECK(yn == 64 && y[14] == 0x01 && y[15] == 0x2c); /* VLAN 300: 0x12c, in the 12 low bits */
    return report("test_link");
}
