/* rdt_util.c: Lab 7, given. The checksum, setting up the receiver and the sender, building the packets of the
 * sender, the receiver's loop, and the reports. */
#include "rdt.h"
#include "labutil.h"
#include <errno.h>
#include <math.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

uint16_t checksum16(const uint8_t *b, size_t n) {
    uint32_t sum = 0;
    for (size_t i = 0; i + 1 < n; i += 2)
        sum += (uint32_t)(b[i] << 8 | b[i + 1]);       /* 16-bit words, in network byte order */
    if (n % 2)
        sum += (uint32_t)b[n - 1] << 8;                /* an odd byte, padded with a 0 */
    while (sum >> 16)
        sum = (sum & 0xffff) + (sum >> 16);            /* ones' complement: the carries go round */
    return (uint16_t)~sum;
}

void rcv_init(struct rcv *r, uint8_t *out, size_t cap) {
    memset(r, 0, sizeof *r);
    r->out = out, r->cap = cap;
    r->buf = malloc(MAXWIN * sizeof *r->buf);
    r->have = calloc(MAXWIN, 1);
    if (!r->buf || !r->have)
        die("rcv_init: out of memory");
}

void rcv_free(struct rcv *r) {
    free(r->buf), free(r->have);
    r->buf = NULL, r->have = NULL;
}

void snd_init(struct snd *s, const uint8_t *data, size_t len, int win) {
    memset(s, 0, sizeof *s);
    s->data = data, s->len = len;
    s->npkt = (uint32_t)((len + MAXDATA - 1) / MAXDATA);
    s->win = win < 1 ? 1 : win > MAXWIN ? MAXWIN : win;
    rto_init(&s->rto);
}

ssize_t snd_packet(struct snd *s, uint32_t seq, double now, uint8_t *buf, size_t cap) {
    struct pkt p = {.type = seq < s->npkt ? T_DATA : T_FIN, .seq = seq};
    if (seq > s->npkt)
        return -1;
    if (seq < s->npkt) {
        size_t off = (size_t)seq * MAXDATA;
        p.len = (uint16_t)(s->len - off < MAXDATA ? s->len - off : MAXDATA);
        memcpy(p.data, s->data + off, p.len);
    }
    ssize_t n = pkt_encode(&p, buf, cap);
    if (n < 0)
        return -1;
    s->sent++;
    if (seq < s->sent_hi) {                            /* sent before: a retransmission */
        s->resent[seq % MAXWIN] = 1;
        s->retrans++;
    } else {
        s->resent[seq % MAXWIN] = 0;
        s->sent_hi = seq + 1;
    }
    s->sent_at[seq % MAXWIN] = now;
    return n;
}

/* The receiver: each DATA or FIN packet is given to rcv_packet (7.2) and answered with an ACK, to whoever sent it.
 * After the FIN it lingers, answering any packet sent again (the sender's FIN, if our ACK of it was lost), until
 * linger seconds pass with nothing; as TCP's TIME_WAIT does. Before the FIN, 10 s of silence is an error. */
int rdt_recv(int fd, struct rcv *r, double linger) {
    uint8_t b[MAXPKT + 1], ab[HDR];
    struct pkt p, a = {.type = T_ACK};
    for (;;) {
        struct pollfd pf = {.fd = fd, .events = POLLIN};
        int ms = r->fin ? (int)(linger * 1000) : 10000;
        int k = poll(&pf, 1, ms);
        if (k < 0 && errno == EINTR)
            continue;
        if (k <= 0) {
            if (r->fin)
                return 0;
            errno = ETIMEDOUT;
            return -1;
        }
        struct sockaddr_storage from;
        socklen_t fl = sizeof from;
        ssize_t n = recvfrom(fd, b, sizeof b, 0, (struct sockaddr *)&from, &fl);
        if (n < 0)
            continue;
        if (pkt_decode(b, (size_t)n, &p) < 0 || (p.type != T_DATA && p.type != T_FIN)) {
            r->corrupt++;                              /* not a packet of ours, or damaged: no ACK */
            continue;
        }
        a.seq = rcv_packet(r, &p);
        ssize_t an = pkt_encode(&a, ab, sizeof ab);
        if (an > 0 && sendto(fd, ab, (size_t)an, 0, (struct sockaddr *)&from, fl) > 0)
            r->acks++;
    }
}

void snd_report(const struct snd *s, double secs) {
    printf("sent %zu bytes in %u packets and a FIN, window %d: %.2f s, %.3f MB/s (%.2f Mbit/s)\n", s->len, s->npkt,
           s->win, secs, s->len / secs / 1e6, s->len * 8 / secs / 1e6);
    printf("  %ld transmissions: %ld retransmitted (%ld by time-out, %ld fast); srtt %.1f ms, rto %.1f ms\n",
           s->sent, s->retrans, s->timeouts, s->fastrex, s->rto.srtt * 1000, s->rto.rto * 1000);
}

void rcv_report(const struct rcv *r) {
    printf("received %zu bytes: %ld packets, %ld duplicates, %ld kept early, %ld beyond the window, %ld damaged; "
           "%ld ACKs\n", r->len, r->pkts, r->dups, r->kept, r->beyond, r->corrupt, r->acks);
}
