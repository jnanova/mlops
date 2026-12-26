/* coll.h: Lab 14, the network of distributed training. Ranks (processes, one for each GPU in a real cluster) joined
 * by TCP connections; the all-reduce that sums a vector across them, by a ring and by a parameter server; and
 * data-parallel gradient descent, which needs one all-reduce at every step. */
#ifndef COLL_H
#define COLL_H
#include <stddef.h>
#include <stdint.h>

#define COMM_MAX 16             /* the most ranks */

struct comm {
    int rank, size;
    int left, right;            /* the ring: the connection from rank - 1, and the one to rank + 1 (mod size) */
    int star[COMM_MAX];         /* rank 0: star[r] goes to rank r. Another rank: star[0] goes to rank 0 */
};

/* 14.1: the part i of parts nearly equal parts of n elements is [*lo, *hi); the first n % parts parts have one
 * element more than the others */
void chunk_bounds(size_t n, int parts, int i, size_t *lo, size_t *hi);
/* 14.2: sends sn bytes from sb on sfd while it receives rn bytes into rb from rfd, at the same time, so that
 * neither waits for the other. 0, or -1 (an error, or the peer closed) */
int exchange(int sfd, const void *sb, size_t sn, int rfd, void *rb, size_t rn);
/* 14.3: x (n floats) becomes the sum of the x of all the ranks: a reduce-scatter, then an all-gather, round the
 * ring. Every rank ends with the same bytes. 0, or -1 */
int ring_allreduce(struct comm *c, float *x, size_t n);
/* 14.4: the same by a parameter server: every rank sends x to rank 0, which adds them up and sends the sum back */
int ps_allreduce(struct comm *c, float *x, size_t n);

/* a product as a sample: x = fat, carbohydrates, protein and y = energy, each per 100 g and divided by 100 */
struct sample {
    float x[3], y;
};
enum { ALG_RING, ALG_PS };
/* 14.5: one step of data-parallel gradient descent for y = w . x, on this rank's n samples s. The gradient of the
 * mean squared error over all the ranks' samples is summed by an all-reduce (algorithm alg) of a vector of 5 +
 * extra floats, extra of them 0 (they stand for the gradients of a bigger model); then w -= lr * gradient. Every
 * rank makes the same step. Returns the mean squared error before the step, or -1. */
double dp_step(struct comm *c, const struct sample *s, size_t n, float *w, float lr, size_t extra, int alg);

/* given, in coll_util.c */
int comm_listen(const char *host, int port);           /* a listening socket; port 0: any free port */
int listen_port(int lfd);                              /* the port a listening socket has */
/* joins rank to the others: lfd is its listening socket, and rank r listens at hosts[r] port ports[r].
 * 0, or -1 (it waits at most 20 s for the others to listen) */
int comm_init(struct comm *c, int rank, int size, int lfd, const char *const *hosts, const int *ports);
void comm_close(struct comm *c);
/* runs fn(c, arg) in size processes, one for each rank, joined over 127.0.0.1. 0 if every one returned 0 */
int comm_run_local(int size, int (*fn)(struct comm *, void *), void *arg);
/* the products of ../data with an energy and the three nutrients, as samples; NULL if the file cannot be read */
struct sample *samples_load(const char *path, size_t *n);
#endif
