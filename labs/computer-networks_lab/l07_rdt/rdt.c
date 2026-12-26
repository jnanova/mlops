/* rdt.c: Lab 7. Five steps: a packet with a checksum, the receiver, the retransmission time-out, the sender's
 * handling of ACKs, and the sender's loop of sending, waiting and retransmitting. */
#include "rdt.h"
#include "labutil.h"
#include <errno.h>
#include <math.h>
#include <poll.h>
#include <string.h>
#include <sys/socket.h>

/* TODO 7.1: A packet with a checksum */
ssize_t pkt_encode(const struct pkt *p, uint8_t *buf, size_t cap) {
    (void)p, (void)buf, (void)cap;
    TODO("7.1");
}

int pkt_decode(const uint8_t *buf, size_t n, struct pkt *p) {
    (void)buf, (void)n, (void)p;
    TODO("7.1");
}

/* TODO 7.2: The receiver */
uint32_t rcv_packet(struct rcv *r, const struct pkt *p) {
    (void)r, (void)p;
    TODO("7.2");
}

/* TODO 7.3: The retransmission time-out */
void rto_init(struct rto *r) {
    (void)r;
    TODO("7.3");
}

void rto_sample(struct rto *r, double rtt) {
    (void)r, (void)rtt;
    TODO("7.3");
}

void rto_backoff(struct rto *r) {
    (void)r;
    TODO("7.3");
}

/* TODO 7.4: The sender takes an ACK: sliding, duplicates, partial ACKs */
int snd_ack(struct snd *s, uint32_t ack, double now) {
    (void)s, (void)ack, (void)now;
    TODO("7.4");
}

/* TODO 7.5: The sender's loop */
int rdt_send(int fd, const struct sockaddr *to, socklen_t tolen, struct snd *s) {
    (void)fd, (void)to, (void)tolen, (void)s;
    TODO("7.5");
}
