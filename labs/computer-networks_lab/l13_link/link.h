/* link.h: Lab 13, the link layer. The CRC-32 of Ethernet, frames with their frame check sequence, ARP, and a
 * learning switch with VLANs. */
#ifndef LINK_H
#define LINK_H
#include <stddef.h>
#include <stdint.h>

#define MAC_LEN 6
#define ETH_HDR 14              /* destination, source, EtherType */
#define ETH_MIN 60              /* the least frame without its FCS: a shorter one is padded with zeros */
#define ETH_MTU 1500            /* the most data in a frame */
#define FCS_LEN 4
#define CRC32_CHECK 0xCBF43926u     /* the CRC-32 of the 9 bytes "123456789": every implementation must give it */
#define CRC32_RESIDUE 0x2144DF1Cu   /* the CRC-32 of a frame with its FCS, whatever the frame, if nothing changed */
#define ETYPE_IPV4 0x0800
#define ETYPE_ARP 0x0806
#define ETYPE_VLAN 0x8100

uint32_t crc32_bitwise(const uint8_t *b, size_t n);   /* 13.1: one bit at a time */
uint32_t crc32_fast(const uint8_t *b, size_t n);      /* 13.1: one byte at a time, from a table of 256 */

/* 13.2: a frame to dst from src of the given EtherType, carrying n bytes of data, padded to ETH_MIN, with its FCS
 * at the end. Its length (64 to 1518), or 0 if n is more than ETH_MTU. */
size_t eth_build(uint8_t *out, const uint8_t *dst, const uint8_t *src, uint16_t type, const uint8_t *data,
                 size_t n);
int eth_fcs_ok(const uint8_t *f, size_t n);           /* 13.2: is the FCS at the end of the n bytes right? */

struct arp {
    uint16_t op;                /* 1 request, 2 reply */
    uint8_t sha[MAC_LEN], spa[4];   /* the sender's hardware (MAC) and protocol (IPv4) addresses */
    uint8_t tha[MAC_LEN], tpa[4];   /* the target's; in a request tha is all zeros: it is what is asked */
};
/* 13.3: the Ethernet frame (42 bytes, no FCS) that carries a: to everyone (ff:ff:ff:ff:ff:ff) for a request, to
 * a->tha for a reply. Returns 42. */
size_t arp_build(uint8_t *f, const struct arp *a);
/* 13.3: an ARP message for IPv4 over Ethernet in the frame f: 0, or -1 if f is not one */
int arp_parse(const uint8_t *f, size_t n, struct arp *a);

#define SW_PORTS 16
#define SW_TABLE 256            /* MAC table entries: when it is full, the oldest is replaced */
#define FLOOD (-1)

struct swport {
    int vid;                    /* access port: its VLAN. trunk port: its native VLAN (sent and received untagged) */
    int trunk;                  /* 1: carries every VLAN, tagged with 802.1Q (but the native one) */
};

struct macent {
    uint8_t mac[MAC_LEN];
    uint16_t vid;               /* a MAC address is learnt in a VLAN: the same address may be in two */
    int port;
    double seen;                /* when a frame from it last came in */
    int used;
};

struct sw {
    int nports;
    struct swport port[SW_PORTS];
    double aging;               /* seconds after which an entry not refreshed is forgotten (300 in IEEE 802.1Q) */
    struct macent t[SW_TABLE];
    long learnt, moved, aged;   /* counts: entries made, entries whose port changed, entries forgotten */
};

/* 13.4: a frame from mac came in on port in VLAN vid at time now: remember where mac is */
void mac_learn(struct sw *s, const uint8_t *mac, int vid, int port, double now);
/* 13.4: the port where mac is in VLAN vid, or FLOOD if it is not known (or its entry is older than the aging
 * time: then the entry is removed) */
int mac_lookup(struct sw *s, const uint8_t *mac, int vid, double now);

/* 13.5: the frame f of n bytes (no FCS) came in on port in at time now. Puts its VLAN into *vid, and the ports it
 * goes out of into out (at most SW_PORTS); returns how many (0: it is dropped, or filtered) */
int sw_input(struct sw *s, int in, const uint8_t *f, size_t n, double now, int *vid, int *out);
/* 13.5: the frame f of n bytes, in VLAN vid, as it leaves port p: tagged on a trunk (but in its native VLAN),
 * untagged on an access port. Writes it to out (n + 4 bytes at most); returns its length. */
size_t vlan_egress(const struct sw *s, int p, int vid, const uint8_t *f, size_t n, uint8_t *out);

/* given, in link_util.c */
void sw_init(struct sw *s, int nports, double aging);           /* every port an access port of VLAN 1 */
void sw_age(struct sw *s, double now);                          /* removes the entries past the aging time */
const char *mac_str(const uint8_t *mac, char *buf);             /* "02:00:00:00:01:01" (18 bytes) */
int mac_parse(const char *s, uint8_t *mac);                     /* 0, or -1 */
int mac_is_group(const uint8_t *mac);                           /* broadcast or multicast: bit 0 of byte 0 */
void sw_print(const struct sw *s, double now, const char *const *names);   /* the MAC table, one entry a line */
#endif
