/* measure.c: Lab 1. Four steps: the delay of a packet and the bandwidth-delay product, the Internet checksum, the
 * layers of a frame, and a prediction of the time a download takes. */
#include "measure.h"
#include "labutil.h"
#include <arpa/inet.h>
#include <math.h>
#include <string.h>

/* TODO 1.1: The delay of one packet, and the bandwidth-delay product */
double packet_delay(size_t bytes, double rate_bps, double prop_s, int links) {
    (void)bytes, (void)rate_bps, (void)prop_s, (void)links;
    TODO("1.1");
}

double bdp_bytes(double rate_bps, double rtt_s) {
    (void)rate_bps, (void)rtt_s;
    TODO("1.1");
}

/* TODO 1.2: The Internet checksum */
uint16_t inet_checksum(const void *buf, size_t len) {
    (void)buf, (void)len;
    TODO("1.2");
}

static uint16_t be16(const uint8_t *p) { return (uint16_t)(p[0] << 8 | p[1]); }
static uint32_t be32(const uint8_t *p) { return (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3]; }

/* TODO 1.3: The layers of a frame */
int parse_frame(const uint8_t *f, size_t len, struct layers *out) {
    (void)f, (void)len, (void)be32;
    memset(out, 0, sizeof *out);
    TODO("1.3");
}

/* TODO 1.4: Predict a download */
double predict_fetch(size_t bytes, double rate_bps, double rtt_s) {
    (void)bytes, (void)rate_bps, (void)rtt_s, (void)be16;
    TODO("1.4");
}
