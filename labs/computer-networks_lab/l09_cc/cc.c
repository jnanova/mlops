/* cc.c: Lab 9. Four steps: Jain's fairness index, a round of window changes for flows sharing a link, the CoDel
 * queue manager, and a UDP probe of the round-trip time. */
#include "cc.h"
#include "labutil.h"
#include <math.h>
#include <poll.h>
#include <string.h>
#include <sys/socket.h>

/* TODO 9.1: Jain's fairness index */
double jain(const double *x, int n) {
    (void)x, (void)n;
    TODO("9.1");
}

/* TODO 9.2: A round of increases and decreases */
int cc_round(double *w, int n, double cap, const struct rule *r) {
    (void)w, (void)n, (void)cap, (void)r;
    TODO("9.2");
}

/* TODO 9.3: CoDel */
int codel_dequeue(struct codel *c, struct fifo *q, double now, struct qpkt *out) {
    (void)c, (void)q, (void)now, (void)out;
    TODO("9.3");
}

/* TODO 9.4: A probe of the round-trip time */
size_t probe_encode(const struct probe *p, uint8_t *buf) {
    (void)p, (void)buf;
    TODO("9.4");
}

int probe_decode(const uint8_t *buf, size_t n, struct probe *p) {
    (void)buf, (void)n, (void)p;
    TODO("9.4");
}

int ping_run(int fd, const struct sockaddr *to, socklen_t tl, int count, int interval_ms, int wait_ms,
             double *rtt_ms) {
    (void)fd, (void)to, (void)tl, (void)count, (void)interval_ms, (void)wait_ms, (void)rtt_ms;
    TODO("9.4");
}
