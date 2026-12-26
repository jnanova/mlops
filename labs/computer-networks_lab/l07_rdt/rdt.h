/* rdt.h: Lab 7, reliable transfer over UDP: a sliding window with cumulative ACKs, as TCP has, on a channel that
 * loses, duplicates, reorders and delays datagrams. Sequence numbers count packets, from 0; after the last packet
 * of data the sender sends a FIN, whose sequence number is the number of data packets. */
#ifndef RDT_H
#define RDT_H
#include <stddef.h>
#include <stdint.h>
#include <sys/socket.h>
#include <sys/types.h>

enum { HDR = 10, MAXDATA = 1024, MAXPKT = HDR + MAXDATA, MAXWIN = 256 };
enum { T_DATA = 1, T_ACK = 2, T_FIN = 3 };
#define RTO_INIT 1.0                    /* seconds: before the first sample (RFC 6298) */
#define RTO_MIN 0.020                   /* the lab's floor (RFC 6298 says 1 s; Linux uses 0.2 s) */
#define RTO_MAX 4.0

/* On the wire: type (1 byte), 0 (1), checksum (2), seq (4), len (2), then len bytes of data; network byte order.
 * The checksum is the Internet checksum (RFC 1071) of the whole packet, computed with the checksum field 0. An ACK
 * carries no data; its seq is the cumulative acknowledgement: the next packet the receiver expects. */
struct pkt {
    uint8_t type;
    uint32_t seq;
    uint16_t len;
    uint8_t data[MAXDATA];
};

struct rcv {                            /* the receiver */
    uint32_t next;                      /* the next packet it expects: all before it have been delivered */
    uint8_t *out;                       /* the data delivered, in order: len bytes so far, at most cap */
    size_t cap, len;
    int fin;                            /* 1 once the FIN has been delivered */
    struct pkt *buf;                    /* packets that came early, kept at buf[seq % MAXWIN] ... */
    uint8_t *have;                      /* ... with have[seq % MAXWIN] = 1 */
    long pkts, dups, kept, beyond;      /* packets seen; duplicates; kept early; dropped as beyond the window */
    long corrupt, acks;                 /* (given code) datagrams that were not packets; ACKs sent */
};

struct rto {                            /* the retransmission time-out (RFC 6298), in seconds */
    double srtt, rttvar, rto;
    int samples;
};

struct snd {                            /* the sender */
    const uint8_t *data;                /* what it sends: len bytes, in npkt packets, then the FIN (seq npkt) */
    size_t len;
    uint32_t npkt;
    uint32_t base, next;                /* the oldest packet not yet ACKed; the next new packet to send */
    int win;                            /* the window: at most win packets sent and not ACKed */
    double sent_at[MAXWIN];             /* when packet seq was last sent, at [seq % MAXWIN] */
    uint8_t resent[MAXWIN];             /* 1 if it has been sent more than once */
    int dupacks;                        /* ACKs in a row that acknowledged nothing new */
    uint32_t recover;                   /* during a recovery: the next packet when it began; 0 when none */
    double timer;                       /* when the oldest packet out times out; 0 when none is out */
    struct rto rto;
    long sent, retrans, timeouts, fastrex;
    uint32_t sent_hi;                   /* (given code) one past the highest packet sent so far */
};

/* 7.1 The packet as bytes: its length, or -1 if cap is too small or p->len > MAXDATA */
ssize_t pkt_encode(const struct pkt *p, uint8_t *buf, size_t cap);
/* 7.1 The bytes as a packet: 0, or -1 if they are not one (too short, a wrong length or a wrong checksum) */
int pkt_decode(const uint8_t *buf, size_t n, struct pkt *p);
/* 7.2 The receiver takes one DATA or FIN packet and returns the cumulative ACK to send back */
uint32_t rcv_packet(struct rcv *r, const struct pkt *p);
/* 7.3 */
void rto_init(struct rto *r);                       /* no samples yet: RTO_INIT */
void rto_sample(struct rto *r, double rtt);         /* a new round-trip time measured */
void rto_backoff(struct rto *r);                    /* a time-out: twice as long, at most RTO_MAX */
/* 7.4 The sender takes an ACK at time now. It returns 1 when the packet at base must be retransmitted at once: on
 * the third duplicate ACK (a fast retransmit, which begins a recovery), and on a partial ACK during a recovery,
 * one that acknowledges new packets but not all that were out when the recovery began (as TCP NewReno does,
 * RFC 6582: the next hole is sent at once, without waiting for three more duplicates or a time-out) */
int snd_ack(struct snd *s, uint32_t ack, double now);
/* 7.5 Sends the whole of data to the receiver at to, win packets at most in flight; 0 when the FIN is ACKed. A
 * time-out also begins a recovery. */
int rdt_send(int fd, const struct sockaddr *to, socklen_t tolen, struct snd *s);

/* given (rdt_util.c) */
uint16_t checksum16(const uint8_t *b, size_t n);    /* the Internet checksum of n bytes */
void rcv_init(struct rcv *r, uint8_t *out, size_t cap);
void rcv_free(struct rcv *r);
void snd_init(struct snd *s, const uint8_t *data, size_t len, int win);
ssize_t snd_packet(struct snd *s, uint32_t seq, double now, uint8_t *buf, size_t cap);  /* builds packet seq and
                                       records it as sent at now (a retransmission if it was sent before) */
int rdt_recv(int fd, struct rcv *r, double linger);  /* receives until the FIN, then lingers: 0, or -1 on an error */
void snd_report(const struct snd *s, double secs);
void rcv_report(const struct rcv *r);

/* given (channel.c): the channel, a UDP relay on 127.0.0.1 that loses, duplicates, reorders, delays and limits the
 * rate, in each direction on its own */
struct chan_cfg {
    int port;                           /* it listens here ... */
    const char *dest_host, *dest_port;  /* ... and sends on to here; the replies go back to whoever sent last */
    double loss, dup, reorder;          /* percent */
    double delay_ms, rate_mbit;         /* one way; rate 0 means no limit */
    int queue;                          /* packets waiting for the link at most (with a rate); more are dropped */
    unsigned long long seed;
    int quiet;                          /* 1: print nothing at the end */
};
void chan_run(const struct chan_cfg *c);    /* runs until SIGINT or SIGTERM, then prints what it did */
#endif
