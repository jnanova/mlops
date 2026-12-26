/* test_coll.c: the tests of Lab 14 (make test). The ranks are processes forked by comm_run_local and joined over
 * 127.0.0.1; each writes what it found into memory shared with this process, which checks it. */
#include "coll.h"
#include "labtest.h"
#include "labutil.h"
#include <linux/tcp.h>
#include <math.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/socket.h>
#include <unistd.h>

#define NMAX 5000

struct shared {
    float out[COMM_MAX][NMAX];
    float w[COMM_MAX][3];
    double mse0[COMM_MAX], mse[COMM_MAX];
    long sent[COMM_MAX];
    int bad[COMM_MAX];
};
static struct shared *sh;

struct job {
    size_t n;
    int alg, epochs, random;
    size_t extra;
};

static int run_allreduce(struct comm *c, void *arg) {
    const struct job *j = arg;
    alarm(30);                                         /* a deadlock ends the test, as a failure */
    float *x = malloc((j->n ? j->n : 1) * sizeof *x);
    if (!x)
        return 1;
    srand(1000 + (unsigned)c->rank);
    for (size_t i = 0; i < j->n; i++)                  /* whole numbers add exactly; random ones show the order */
        x[i] = j->random ? (float)rand() / RAND_MAX : (float)((c->rank + 1) * (int)(i % 7 + 1));
    struct tcp_info ti;
    socklen_t tl = sizeof ti;
    long before = 0;
    if (c->right >= 0 && getsockopt(c->right, IPPROTO_TCP, TCP_INFO, &ti, &tl) == 0)
        before = (long)ti.tcpi_bytes_acked;
    int rc = j->alg == ALG_PS ? ps_allreduce(c, x, j->n) : ring_allreduce(c, x, j->n);
    usleep(100000);                                    /* time for the last ACKs */
    tl = sizeof ti;
    if (c->right >= 0 && getsockopt(c->right, IPPROTO_TCP, TCP_INFO, &ti, &tl) == 0)
        sh->sent[c->rank] = (long)ti.tcpi_bytes_acked - before;
    memcpy(sh->out[c->rank], x, (j->n < NMAX ? j->n : NMAX) * sizeof *x);
    if (j->n > NMAX) {                                 /* a big vector: checked here, at a few places */
        long p = c->size;
        for (size_t i = 0; i < j->n; i += 997)
            sh->bad[c->rank] += x[i] != (float)(p * (p + 1) / 2 * (long)(i % 7 + 1));
    }
    free(x);
    return rc;
}

static int run_exchange(struct comm *c, void *arg) {
    (void)arg;
    alarm(30);
    size_t n = 32u << 20;                              /* 32 MB each way: far more than the socket buffers hold */
    uint8_t *s = malloc(n), *r = malloc(n);
    if (!s || !r)
        return 1;
    for (size_t i = 0; i < n; i++)
        s[i] = (uint8_t)(i * 7 + (size_t)c->rank);
    int rc = exchange(c->right, s, n, c->left, r, n);
    int other = (c->rank + 1) % 2;
    for (size_t i = 0; rc == 0 && i < n; i += 4093)
        sh->bad[c->rank] += r[i] != (uint8_t)(i * 7 + (size_t)other);
    free(s), free(r);
    return rc;
}

static struct sample *smp;
static size_t nsmp;

static int run_train(struct comm *c, void *arg) {
    const struct job *j = arg;
    alarm(60);
    size_t lo, hi;
    chunk_bounds(nsmp, c->size, c->rank, &lo, &hi);
    float w[3] = {0, 0, 0};
    for (int e = 0; e < j->epochs; e++) {
        double m = dp_step(c, smp + lo, hi - lo, w, 2.0f, j->extra, j->alg);
        if (m < 0)
            return 1;
        if (e == 0)
            sh->mse0[c->rank] = m;
        sh->mse[c->rank] = m;
    }
    memcpy(sh->w[c->rank], w, sizeof w);
    return 0;
}

/* runs the all-reduce of n elements on p ranks; 1 if every rank has the right sum, and the same bytes */
static int allreduce_ok(int p, size_t n, int alg) {
    struct job j = {.n = n, .alg = alg};
    memset(sh, 0, sizeof *sh);
    if (comm_run_local(p, run_allreduce, &j) != 0)
        return 0;
    int ok = 1;
    for (int r = 0; r < p; r++)
        for (size_t i = 0; i < n; i++)
            ok = ok && sh->out[r][i] == (float)(p * (p + 1) / 2 * (int)(i % 7 + 1));
    return ok;
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    sh = mmap(NULL, sizeof *sh, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    if (sh == MAP_FAILED)
        return 1;
    size_t lo, hi;

    SECTION("14.1 chunk_bounds");
    chunk_bounds(10, 3, 0, &lo, &hi);
    CHECK(lo == 0 && hi == 4);                         /* 10 = 4 + 3 + 3: the first part has the extra one */
    chunk_bounds(10, 3, 1, &lo, &hi);
    CHECK(lo == 4 && hi == 7);
    chunk_bounds(10, 3, 2, &lo, &hi);
    CHECK(lo == 7 && hi == 10);
    chunk_bounds(2, 5, 1, &lo, &hi);
    CHECK(lo == 1 && hi == 2);
    chunk_bounds(2, 5, 4, &lo, &hi);
    CHECK(lo == 2 && hi == 2);                         /* more parts than elements: the last ones are empty */
    chunk_bounds(0, 4, 3, &lo, &hi);
    CHECK(lo == 0 && hi == 0);
    int tiled = 1;
    for (size_t n = 0; n < 60; n++)
        for (int parts = 1; parts <= COMM_MAX; parts++) {
            size_t at = 0;
            for (int i = 0; i < parts; i++) {
                chunk_bounds(n, parts, i, &lo, &hi);
                tiled = tiled && lo == at && hi >= lo && hi - lo <= n / (size_t)parts + 1 &&
                        hi - lo >= n / (size_t)parts;
                at = hi;
            }
            tiled = tiled && at == n;
        }
    CHECK(tiled);                                      /* the parts follow one another, cover all, differ by <= 1 */

    SECTION("14.2 exchange");
    int sp[2];
    socketpair(AF_UNIX, SOCK_STREAM, 0, sp);
    size_t big = 4u << 20;
    uint8_t *a = malloc(big), *b = malloc(big);
    for (size_t i = 0; i < big; i++)
        a[i] = (uint8_t)(i % 251);
    alarm(30);
    CHECK_INT(exchange(sp[0], a, big, sp[1], b, big), 0);   /* to itself: 4 MB out, and in, by turns */
    CHECK(memcmp(a, b, big) == 0);
    alarm(0);
    CHECK_INT(exchange(sp[0], a, 0, sp[1], b, 0), 0);
    close(sp[1]);
    CHECK_INT(exchange(sp[0], a, 100, sp[0], b, 0), -1);   /* the peer has gone: EPIPE, and no SIGPIPE */
    CHECK_INT(exchange(sp[0], a, 0, sp[0], b, 10), -1);    /* nothing will come: the end of the stream */
    close(sp[0]);
    free(a), free(b);
    memset(sh, 0, sizeof *sh);
    CHECK_INT(comm_run_local(2, run_exchange, NULL), 0);   /* both ranks send 32 MB to each other at once */
    CHECK(sh->bad[0] == 0 && sh->bad[1] == 0);

    SECTION("14.3 ring_allreduce");
    CHECK(allreduce_ok(1, 10, ALG_RING));
    CHECK(allreduce_ok(2, 10, ALG_RING));
    CHECK(allreduce_ok(3, 10, ALG_RING));
    CHECK(allreduce_ok(5, 2, ALG_RING));               /* fewer elements than ranks */
    CHECK(allreduce_ok(5, 4099, ALG_RING));
    CHECK(allreduce_ok(4, 0, ALG_RING));
    struct job j = {.n = 4096, .alg = ALG_RING, .random = 1};
    memset(sh, 0, sizeof *sh);
    CHECK_INT(comm_run_local(4, run_allreduce, &j), 0);
    int same = 1;
    for (int r = 1; r < 4; r++)
        same = same && memcmp(sh->out[r], sh->out[0], 4096 * sizeof(float)) == 0;
    CHECK(same);                                       /* not just nearly equal: the same bits on every rank */
    double sum = 0;
    for (int r = 0; r < 4; r++) {
        srand(1000 + (unsigned)r);
        sum += (float)rand() / RAND_MAX;
    }
    CHECK_NEAR(sh->out[0][0], sum, 1e-5);
    j = (struct job){.n = 1u << 20, .alg = ALG_RING};  /* 4 MB: each rank sends 2 (p - 1) / p of it, 6 MB */
    memset(sh, 0, sizeof *sh);
    CHECK_INT(comm_run_local(4, run_allreduce, &j), 0);
    int bad = 0, near = 1;
    for (int r = 0; r < 4; r++)
        bad += sh->bad[r], near = near && labs(sh->sent[r] - 6 * (1L << 20)) < (1L << 20) / 100;
    CHECK_INT(bad, 0);
    CHECK(near);

    SECTION("14.4 ps_allreduce");
    CHECK(allreduce_ok(1, 10, ALG_PS));
    CHECK(allreduce_ok(2, 10, ALG_PS));
    CHECK(allreduce_ok(5, 2, ALG_PS));
    CHECK(allreduce_ok(5, 4099, ALG_PS));
    CHECK(allreduce_ok(3, 0, ALG_PS));
    j = (struct job){.n = 1u << 20, .alg = ALG_PS};
    memset(sh, 0, sizeof *sh);
    CHECK_INT(comm_run_local(3, run_allreduce, &j), 0);
    CHECK(sh->bad[0] + sh->bad[1] + sh->bad[2] == 0);
    j = (struct job){.n = 4096, .alg = ALG_PS, .random = 1};
    memset(sh, 0, sizeof *sh);
    CHECK_INT(comm_run_local(3, run_allreduce, &j), 0);
    CHECK(memcmp(sh->out[1], sh->out[0], 4096 * sizeof(float)) == 0 &&
          memcmp(sh->out[2], sh->out[0], 4096 * sizeof(float)) == 0);

    SECTION("14.5 dp_step");
    smp = samples_load("../data/products.bin", &nsmp);
    CHECK(smp != NULL && nsmp == 10428);
    if (!smp)
        return report("test_coll");
    double y2 = 0;
    for (size_t i = 0; i < nsmp; i++)
        y2 += (double)smp[i].y * smp[i].y;
    j = (struct job){.alg = ALG_RING, .epochs = 200};
    memset(sh, 0, sizeof *sh);
    CHECK_INT(comm_run_local(1, run_train, &j), 0);
    float one[3];
    memcpy(one, sh->w[0], sizeof one);
    CHECK_NEAR(sh->mse0[0], y2 / nsmp, 1e-4 * y2 / nsmp);    /* the first step, from w = 0: the mean of y^2 */
    CHECK_NEAR(one[0], 8.957, 0.01);                   /* kcal per g of fat */
    CHECK_NEAR(one[1], 3.961, 0.01);                   /* of carbohydrate */
    CHECK_NEAR(one[2], 3.998, 0.01);                   /* of protein */
    CHECK_NEAR(sh->mse[0], 0.1119, 0.001);
    memset(sh, 0, sizeof *sh);
    CHECK_INT(comm_run_local(3, run_train, &j), 0);    /* three ranks, a third of the data each */
    CHECK(memcmp(sh->w[1], sh->w[0], sizeof one) == 0 && memcmp(sh->w[2], sh->w[0], sizeof one) == 0);
    CHECK(fabsf(sh->w[0][0] - one[0]) < 1e-4f && fabsf(sh->w[0][1] - one[1]) < 1e-4f &&
          fabsf(sh->w[0][2] - one[2]) < 1e-4f);        /* what one rank finds on all the data */
    CHECK_NEAR(sh->mse0[2], y2 / nsmp, 1e-4 * y2 / nsmp);    /* the error over all the data, not one shard */
    j = (struct job){.alg = ALG_PS, .epochs = 200, .extra = 1000};
    memset(sh, 0, sizeof *sh);
    CHECK_INT(comm_run_local(4, run_train, &j), 0);
    CHECK(memcmp(sh->w[3], sh->w[0], sizeof one) == 0);
    CHECK(fabsf(sh->w[0][0] - one[0]) < 1e-4f && fabsf(sh->w[0][2] - one[2]) < 1e-4f);
    free(smp);
    return report("test_coll");
}
