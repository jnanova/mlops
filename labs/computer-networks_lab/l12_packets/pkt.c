/* pkt.c: Lab 12. Four steps: taking a frame apart, the checksum of a segment, a table of flows, and a packet
 * socket that captures frames from an interface. Every field is read from the bytes of the frame, in network byte
 * order, and every read is checked against the bytes that are there. */
#include "pkt.h"
#include "labutil.h"
#include <arpa/inet.h>
#include <errno.h>
#include <linux/if_ether.h>
#include <linux/if_packet.h>
#include <net/if.h>
#include <net/if_arp.h>
#include <poll.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

static inline uint16_t get16(const uint8_t *b) { return (uint16_t)(b[0] << 8 | b[1]); }

/* TODO 12.2: Taking a frame apart */
int parse_packet(const uint8_t *f, size_t caplen, struct pinfo *p) {
    (void)f, (void)caplen, (void)p;
    TODO("12.2");
}

/* TODO 12.3: The checksum of a segment */
uint32_t csum_add(uint32_t sum, const uint8_t *b, size_t n) {
    (void)sum, (void)b, (void)n;
    TODO("12.3");
}

int l4_checksum_ok(const uint8_t *f, size_t caplen, const struct pinfo *p) {
    (void)f, (void)caplen, (void)p;
    TODO("12.3");
}

/* TODO 12.4: A table of flows */
uint32_t fnv1a(const void *data, size_t n) {
    (void)data, (void)n;
    TODO("12.4");
}

int flow_key(const struct pinfo *p, struct flowkey *k) {
    (void)p, (void)k;
    TODO("12.4");
}

struct flow *flow_add(struct flowtab *t, const struct pinfo *p, size_t bytes, double when) {
    (void)t, (void)p, (void)bytes, (void)when;
    TODO("12.4");
}

/* TODO 12.5: Capturing from an interface */
int cap_open(const char *ifname, int promisc) {
    (void)ifname, (void)promisc;
    TODO("12.5");
}

long cap_next(int fd, uint8_t *buf, size_t cap, int timeout_ms, struct pcap_rec *r) {
    (void)fd, (void)buf, (void)cap, (void)timeout_ms, (void)r;
    TODO("12.5");
}
