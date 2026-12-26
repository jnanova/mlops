/* cc.h: Lab 9, congestion control and queues: how flows that react to loss share a link (AIMD, Jain's index),
 * the CoDel queue manager (RFC 8289), and a UDP probe that measures the delay a queue adds. */
#ifndef CC_H
#define CC_H
#include <stddef.h>
#include <stdint.h>
#include <sys/socket.h>

struct rule {                           /* how a flow changes its window each round (one RTT) */
    double add, mul;                    /* no loss: w = w * mul + add */
    double dec_mul, dec_sub;            /* a loss:  w = w * dec_mul - dec_sub, but never below 1 */
};

#define CODEL_TARGET 0.005              /* seconds: the delay CoDel lets a queue keep */
#define CODEL_INTERVAL 0.100            /* seconds: how long the delay may stay above target before a drop */
enum { MTU = 1514, QCAP = 4096 };

struct qpkt { double enq; int bytes; long id; };     /* a packet in the queue: when it came, its size */
struct fifo { struct qpkt p[QCAP]; int head, n; long bytes; };
struct codel {                          /* the state of CoDel (RFC 8289, 5.1) */
    double first_above;                 /* when the delay will have been above target for an interval; 0: not */
    double drop_next;                   /* when to drop next, while dropping */
    int dropping;
    unsigned count, lastcount;          /* drops since dropping began; count when it last ended */
    long drops;
};

struct probe { uint32_t seq; double sent; };          /* 9.4: 12 bytes on the wire */

/* 9.1 Jain's fairness index of n shares: (sum x)^2 / (n * sum x^2); 1 when all are equal, 1/n when one has all */
double jain(const double *x, int n);
/* 9.2 One round for n flows sharing a link of capacity cap: if the windows add up to more than cap, every flow
 * sees a loss and decreases; else every flow increases. Returns 1 if the round had a loss. */
int cc_round(double *w, int n, double cap, const struct rule *r);
/* 9.3 CoDel at the head of the queue, at time now: the packet to send in *out (1), or 0 if the queue is empty (or
 * CoDel dropped all that was left). Dropped packets are counted in c->drops. */
int codel_dequeue(struct codel *c, struct fifo *q, double now, struct qpkt *out);
/* 9.4 Sends count probes, one every interval_ms, to an echo server at to, and waits wait_ms after the last for
 * the echoes. rtt_ms[i] is probe i's round trip, or -1 if no echo came. Returns how many came back, or -1. */
int ping_run(int fd, const struct sockaddr *to, socklen_t tl, int count, int interval_ms, int wait_ms,
             double *rtt_ms);
size_t probe_encode(const struct probe *p, uint8_t *buf);           /* 9.4: 12 bytes, network byte order */
int probe_decode(const uint8_t *buf, size_t n, struct probe *p);    /* 9.4: 0, or -1 if n is not 12 */

/* given (cc_util.c) */
void fifo_push(struct fifo *q, struct qpkt p);                      /* at the tail (the caller checks for room) */
int fifo_pop(struct fifo *q, struct qpkt *p);                       /* from the head: 1, or 0 if empty */
#endif
