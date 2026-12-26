/* test_measure.c: the tests of Lab 1 (make test). The two frames were captured by tcpdump in make run. */
#include "labtest.h"
#include "measure.h"
#include <stdlib.h>
#include <string.h>

static size_t unhex(const char *h, uint8_t *out) {
    size_t n = 0;
    for (; h[0] && h[1]; h += 2) {
        char b[3] = {h[0], h[1], 0};
        out[n++] = (uint8_t)strtoul(b, NULL, 16);
    }
    return n;
}

/* a SYN from 10.0.0.1 port 40938 to 10.0.0.2 port 5001, and the request "10000\n" that followed it */
static const char *SYN = "eed76325da17e64bea02540108004500003c3b6440004006eb550a0000010a0000029fea13896e8bf07600000000"
                         "a002faf002de0000020405b40402080ad2ca50eb000000000103030a";
static const char *REQ = "eed76325da17e64bea02540108004500003a3b6640004006eb550a0000010a0000029fea13896e8bf077a4c4c285"
                         "8018003f0d8700000101080ad2ca51145cb5c92631303030300a";

int main(void) {
    SECTION("1.1 packet_delay and bdp_bytes");
    CHECK_NEAR(packet_delay(1500, 10e6, 0.020, 1), 0.0212, 1e-12);
    CHECK_NEAR(packet_delay(1500, 10e6, 0.020, 3), 0.0636, 1e-12);
    CHECK_NEAR(packet_delay(64, 1e9, 0.0, 1), 512e-9, 1e-15);
    CHECK_NEAR(bdp_bytes(10e6, 0.040), 50000, 1e-6);
    CHECK_NEAR(bdp_bytes(400e9, 10e-6), 500000, 1e-3);

    SECTION("1.2 inet_checksum");
    const uint8_t rfc[] = {0x00, 0x01, 0xf2, 0x03, 0xf4, 0xf5, 0xf6, 0xf7};     /* the example of RFC 1071 */
    CHECK_INT(inet_checksum(rfc, sizeof rfc), 0x220d);
    const uint8_t odd[] = {0x01};
    CHECK_INT(inet_checksum(odd, 1), 0xfeff);
    CHECK_INT(inet_checksum(rfc, 0), 0xffff);
    uint8_t f[256];
    size_t n = unhex(SYN, f);
    CHECK_INT(inet_checksum(f + 14, 20), 0);              /* a correct header sums to zero */
    f[14 + 10] = f[14 + 11] = 0;                           /* the checksum field cleared: computed again */
    CHECK_INT(inet_checksum(f + 14, 20), 0xeb55);

    SECTION("1.3 parse_frame");
    struct layers L;
    n = unhex(SYN, f);
    CHECK_INT(parse_frame(f, n, &L), 0);
    CHECK_INT(L.ethertype, 0x0800);
    CHECK_INT(L.eth_src[0], 0xe6);
    CHECK_INT(L.eth_dst[5], 0x17);
    CHECK_INT(L.ip_off, 14);
    CHECK_INT(L.ip_hlen, 20);
    CHECK_INT(L.ip_total, 60);
    CHECK_INT(L.ttl, 64);
    CHECK_INT(L.proto, 6);
    CHECK_INT(L.src, 0x0a000001);
    CHECK_INT(L.dst, 0x0a000002);
    CHECK_INT(L.l4_off, 34);
    CHECK_INT(L.sport, 40938);
    CHECK_INT(L.dport, 5001);
    CHECK_INT(L.tcp_flags, 0x02);
    CHECK_INT(L.payload_off, 74);
    CHECK_INT(L.payload_len, 0);
    n = unhex(REQ, f);
    CHECK_INT(parse_frame(f, n, &L), 0);
    CHECK_INT(L.tcp_flags, 0x18);
    CHECK_INT(L.payload_off, 66);
    CHECK_INT(L.payload_len, 6);
    CHECK(L.payload_off + L.payload_len <= (int)n && memcmp(f + L.payload_off, "10000\n", 6) == 0);
    CHECK_INT(parse_frame(f, 66, &L), 0);                 /* cut after the TCP header: still parsed */
    CHECK_INT(L.payload_len, 6);
    CHECK_INT(parse_frame(f, 30, &L), -1);                /* cut inside the IP header */
    CHECK_INT(parse_frame(f, 40, &L), -1);                /* cut inside the TCP header */
    CHECK_INT(parse_frame(f, 60, &L), -1);                /* cut inside the TCP options */
    f[12] = 0x08, f[13] = 0x06;                            /* an ARP frame is not IPv4 */
    CHECK_INT(parse_frame(f, n, &L), -1);
    /* a UDP datagram of 5 bytes from 10.0.0.2 port 53 to 10.0.0.1 port 33000, written by hand */
    n = unhex("0000000000010000000000020800450000210001000040110000" "0a0000020a000001" "003580e8000d0000" "68656c6c6f", f);
    CHECK_INT(parse_frame(f, n, &L), 0);
    CHECK_INT(L.proto, 17);
    CHECK_INT(L.sport, 53);
    CHECK_INT(L.dport, 33000);
    CHECK_INT(L.payload_off, 42);
    CHECK_INT(L.payload_len, 5);

    SECTION("1.4 predict_fetch");
    CHECK_NEAR(predict_fetch(10000, 10e6, 0.040), 0.0883696, 1e-9);
    CHECK_NEAR(predict_fetch(1448, 10e6, 0.040), 0.08 + 1514 * 8 / 10e6, 1e-12);
    CHECK_NEAR(predict_fetch(1000000, 1e9, 0.001), 0.002 + (1000000 + 691 * 66) * 8 / 1e9, 1e-12);
    return report("test_measure");
}
