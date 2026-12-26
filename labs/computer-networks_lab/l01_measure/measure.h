/* measure.h: Lab 1, the arithmetic of delay and the first look inside a frame. */
#ifndef MEASURE_H
#define MEASURE_H
#include <stddef.h>
#include <stdint.h>

/* 1.1 */
double packet_delay(size_t bytes, double rate_bps, double prop_s, int links);  /* store-and-forward over links */
double bdp_bytes(double rate_bps, double rtt_s);                               /* bandwidth-delay product */

/* 1.2 */
uint16_t inet_checksum(const void *buf, size_t len);                           /* RFC 1071 */

/* 1.3: the layers of one Ethernet frame that carries IPv4 */
struct layers {
    uint8_t  eth_dst[6], eth_src[6];
    uint16_t ethertype;            /* 0x0800 IPv4, 0x0806 ARP, 0x86dd IPv6 */
    int      ip_off;               /* where the IPv4 header starts (14) */
    int      ip_hlen;              /* its length in bytes (IHL x 4) */
    uint8_t  ttl, proto;           /* proto: 1 ICMP, 6 TCP, 17 UDP */
    uint32_t src, dst;             /* IPv4 addresses, in host byte order */
    uint16_t ip_total;             /* the IPv4 total length */
    int      l4_off;               /* where the TCP or UDP header starts */
    uint16_t sport, dport;         /* ports, host byte order (0 for other protocols) */
    uint8_t  tcp_flags;            /* the TCP flags byte: FIN 0x01, SYN 0x02, RST 0x04, PSH 0x08, ACK 0x10 */
    int      payload_off, payload_len;   /* the data of TCP or UDP */
};
int parse_frame(const uint8_t *f, size_t len, struct layers *out);    /* 0, or -1 if it is not a whole IPv4 frame */

/* 1.4 */
double predict_fetch(size_t bytes, double rate_bps, double rtt_s);    /* seconds to fetch bytes on a new connection */
#endif
