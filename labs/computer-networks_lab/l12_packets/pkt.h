/* pkt.h: Lab 12, packets taken apart. Parsing a frame layer by layer (Ethernet, 802.1Q, IPv4 or IPv6, then TCP,
 * UDP, ICMP or ICMPv6), checking the checksum of its segment, counting flows, and capturing frames from a network
 * interface with a packet socket. */
#ifndef PKT_H
#define PKT_H
#include "pcap.h"
#include <stddef.h>
#include <stdint.h>

#define ETHERTYPE_IPV4 0x0800
#define ETHERTYPE_ARP 0x0806
#define ETHERTYPE_VLAN 0x8100   /* an 802.1Q tag: 2 more bytes of tag, then the real EtherType */
#define ETHERTYPE_QINQ 0x88A8   /* an 802.1ad (outer) tag, used the same way */
#define ETHERTYPE_IPV6 0x86DD

#define PROTO_ICMP 1
#define PROTO_TCP 6
#define PROTO_UDP 17
#define PROTO_ICMPV6 58

#define TCP_FIN 0x01
#define TCP_SYN 0x02
#define TCP_RST 0x04
#define TCP_PSH 0x08
#define TCP_ACK 0x10

struct pinfo {
    int vlan;                   /* the VLAN ID of the innermost 802.1Q tag, or -1 if there is none */
    uint16_t ethertype;         /* the EtherType after any tags: 0x0800 IPv4, 0x86DD IPv6, 0x0806 ARP ... */
    int family;                 /* AF_INET or AF_INET6; 0 if the frame is not IP */
    uint8_t src[16], dst[16];   /* the addresses (the first 4 bytes for IPv4) */
    uint8_t proto;              /* the protocol of the segment, after any IPv6 extension headers */
    uint8_t ttl;                /* the TTL (IPv4) or the hop limit (IPv6) */
    int frag;                   /* 1 if the packet is a fragment that is not the first: it has no L4 header */
    size_t l3_off, l4_off;      /* where the IP header and the segment begin in the frame */
    size_t l4_len;              /* the bytes of the segment, by the IP header (not by what was kept) */
    uint16_t sport, dport;      /* the ports of TCP and UDP; for an ICMP echo, its identifier in both */
    uint8_t tcp_flags;          /* the flags of TCP: FIN, SYN, RST, PSH, ACK above */
    uint8_t icmp_type, icmp_code;
    size_t payload_off;         /* where the data after the TCP, UDP or ICMP header begins */
    size_t payload_len;         /* the bytes of that data, by the IP header */
    int truncated;              /* 1 if the frame was not kept whole: some of the data is missing */
};

/* 12.2: takes a frame of caplen bytes apart into p. Returns 0 for an IP packet whose headers are all there, 1 for
 * a frame that is not IP (p->ethertype says what it is), and -1 for a frame that is malformed, or cut short before
 * the end of its headers. A frame may be longer than its packet: the bytes after it are Ethernet padding. */
int parse_packet(const uint8_t *f, size_t caplen, struct pinfo *p);

/* 12.3: the Internet checksum (RFC 1071) of n bytes, added to sum, folded to 16 bits but not complemented */
uint32_t csum_add(uint32_t sum, const uint8_t *b, size_t n);
/* 12.3: is the checksum of the TCP, UDP, ICMP or ICMPv6 segment right? 1 yes, 0 no, -1 if it cannot be checked
 * (another protocol, a fragment, or a segment not kept whole) */
int l4_checksum_ok(const uint8_t *f, size_t caplen, const struct pinfo *p);

/* the two ends of a flow, in a fixed order so that both directions have the same key: (a, pa) < (b, pb) */
struct flowkey {
    uint8_t family, proto;      /* 4 or 6, and the protocol */
    uint16_t pa, pb;            /* the ports (in host byte order) */
    uint8_t a[16], b[16];       /* the addresses (IPv4 in the first 4 bytes, the rest zero) */
};

struct flow {
    struct flowkey k;
    int used;                   /* 0: an empty slot of the table */
    uint64_t pkts[2], bytes[2]; /* [0] from a to b, [1] from b to a; bytes on the wire */
    double first, last;         /* the times of its first and its last packet */
    uint8_t flags;              /* the TCP flags seen, in either direction, ORed together */
};

struct flowtab {
    struct flow *slot;          /* cap slots, cap a power of two; open addressing with linear probing */
    size_t cap, n;              /* n slots used; the table doubles before n would pass 3/4 of cap */
};

uint32_t fnv1a(const void *data, size_t n);                    /* 12.4: the 32-bit FNV-1a hash */
int flow_key(const struct pinfo *p, struct flowkey *k);        /* 12.4: the key; returns 0 if p goes a to b, 1 if b to a */
/* 12.4: counts a packet of bytes bytes (on the wire), seen at time when, in its flow; the flow, or NULL if the
 * table could not grow */
struct flow *flow_add(struct flowtab *t, const struct pinfo *p, size_t bytes, double when);

/* 12.5: a packet socket that receives every frame on the interface ifname (in promiscuous mode if promisc);
 * the socket, or -1 with errno set (EPERM without root, ENODEV if there is no such interface) */
int cap_open(const char *ifname, int promisc);
/* 12.5: waits at most timeout_ms for the next frame; puts at most cap bytes of it into buf and fills r. Returns
 * the bytes put into buf, 0 if none came in time, -1 on an error. On the loopback interface, where every frame is
 * seen twice (going out, and coming back in), only the copy coming in is returned. */
long cap_next(int fd, uint8_t *buf, size_t cap, int timeout_ms, struct pcap_rec *r);

/* given, in pkt_util.c */
const char *addr_str(int family, const uint8_t *a, char *buf, size_t n);   /* "10.0.0.1" or "fd00::1" */
const char *pinfo_str(const struct pinfo *p, int rc, char *buf, size_t n); /* one line, as pktview prints it */
const char *flags_str(uint8_t flags, char *buf);                           /* "S", "S.", "F.", "P." ... (8 bytes) */
int flowtab_init(struct flowtab *t, size_t cap);                           /* cap a power of two; 0, or -1 */
void flowtab_free(struct flowtab *t);
size_t flow_sorted(const struct flowtab *t, const struct flow **out);      /* the used flows, most bytes first */
#endif
