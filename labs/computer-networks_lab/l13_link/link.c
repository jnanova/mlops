/* link.c: Lab 13. Five steps: the CRC-32 of Ethernet, a frame with its FCS, ARP, the MAC table of a learning
 * switch, and forwarding with VLANs. */
#include "link.h"
#include "labutil.h"
#include <string.h>

/* TODO 13.1: The CRC-32 of Ethernet */
uint32_t crc32_bitwise(const uint8_t *b, size_t n) {
    (void)b, (void)n;
    TODO("13.1");
}

uint32_t crc32_fast(const uint8_t *b, size_t n) {
    (void)b, (void)n;
    TODO("13.1");
}

/* TODO 13.2: A frame and its FCS */
size_t eth_build(uint8_t *out, const uint8_t *dst, const uint8_t *src, uint16_t type, const uint8_t *data,
                 size_t n) {
    (void)out, (void)dst, (void)src, (void)type, (void)data, (void)n;
    TODO("13.2");
}

int eth_fcs_ok(const uint8_t *f, size_t n) {
    (void)f, (void)n;
    TODO("13.2");
}

/* TODO 13.3: ARP */
size_t arp_build(uint8_t *f, const struct arp *a) {
    (void)f, (void)a;
    TODO("13.3");
}

int arp_parse(const uint8_t *f, size_t n, struct arp *a) {
    (void)f, (void)n, (void)a;
    TODO("13.3");
}

/* TODO 13.4: The MAC table: learning and aging */
void mac_learn(struct sw *s, const uint8_t *mac, int vid, int port, double now) {
    (void)s, (void)mac, (void)vid, (void)port, (void)now;
    TODO("13.4");
}

int mac_lookup(struct sw *s, const uint8_t *mac, int vid, double now) {
    (void)s, (void)mac, (void)vid, (void)now;
    TODO("13.4");
}

/* TODO 13.5: Forwarding, with VLANs */
int sw_input(struct sw *s, int in, const uint8_t *f, size_t n, double now, int *vid, int *out) {
    (void)s, (void)in, (void)f, (void)n, (void)now, (void)vid, (void)out;
    TODO("13.5");
}

size_t vlan_egress(const struct sw *s, int p, int vid, const uint8_t *f, size_t n, uint8_t *out) {
    (void)s, (void)p, (void)vid, (void)f, (void)n, (void)out;
    TODO("13.5");
}
