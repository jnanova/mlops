/* coll.c: Lab 14. Five steps: splitting a vector into chunks, sending and receiving at once, the ring all-reduce,
 * the parameter-server all-reduce, and a step of data-parallel gradient descent. */
#include "coll.h"
#include "labutil.h"
#include <errno.h>
#include <poll.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>

/* TODO 14.1: Chunks */
void chunk_bounds(size_t n, int parts, int i, size_t *lo, size_t *hi) {
    (void)n, (void)parts, (void)i, (void)lo, (void)hi;
    TODO("14.1");
}

/* TODO 14.2: Sending and receiving at once */
int exchange(int sfd, const void *sb, size_t sn, int rfd, void *rb, size_t rn) {
    (void)sfd, (void)sb, (void)sn, (void)rfd, (void)rb, (void)rn;
    TODO("14.2");
}

/* TODO 14.3: The ring all-reduce */
int ring_allreduce(struct comm *c, float *x, size_t n) {
    (void)c, (void)x, (void)n;
    TODO("14.3");
}

/* TODO 14.4: The parameter server */
int ps_allreduce(struct comm *c, float *x, size_t n) {
    (void)c, (void)x, (void)n;
    TODO("14.4");
}

/* TODO 14.5: A step of data-parallel gradient descent */
double dp_step(struct comm *c, const struct sample *s, size_t n, float *w, float lr, size_t extra,
               int alg) {
    (void)c, (void)s, (void)n, (void)w, (void)lr, (void)extra, (void)alg;
    TODO("14.5");
}
