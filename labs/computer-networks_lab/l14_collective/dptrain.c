/* dptrain.c: data-parallel gradient descent on the products: energy = w . (fat, carbohydrate, protein) (given).
 *
 *     ./dptrain -l SIZE [-a ring|ps] [-e EPOCHS] [-x EXTRA]
 *     ./dptrain -r RANK -n SIZE -H HOSTS [-a ring|ps] [-e EPOCHS] [-x EXTRA]     (as for arbench)
 *
 * The samples are split into SIZE shards, and rank r trains on shard r alone; but every step sums the gradient
 * over all the shards with an all-reduce, so all the ranks keep the same weights, the ones a single process finds
 * on all the data. Each step uses every sample once (an epoch). -x adds EXTRA floats, all 0, to every all-reduce:
 * the gradient of a model with that many more parameters. Rank 0 prints the error every 50 epochs, the time of a
 * step, and the weights in kcal per gram. */
#include "coll.h"
#include "labutil.h"
#include <math.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static int epochs = 200, alg = ALG_RING;
static size_t extra;
static struct sample *smp;
static size_t nsmp;

static int train(struct comm *c, void *arg) {
    (void)arg;
    size_t lo, hi;
    chunk_bounds(nsmp, c->size, c->rank, &lo, &hi);
    float w[3] = {0, 0, 0};
    double t0 = now_sec(), m = 0;
    if (c->rank == 0)
        printf("%d ranks, %s all-reduce of %zu floats a step; rank 0 has samples %zu to %zu of %zu\n", c->size,
               alg == ALG_PS ? "parameter-server" : "ring", 5 + extra, lo, hi - 1, nsmp);
    for (int e = 0; e < epochs; e++) {
        if ((m = dp_step(c, smp + lo, hi - lo, w, 2.0f, extra, alg)) < 0)
            return 1;
        if (c->rank == 0 && (e % 50 == 0 || e == epochs - 1))
            printf("  epoch %3d  root mean squared error %6.1f kcal per 100 g\n", e, sqrt(m) * 100);
    }
    float bar = 0;                                     /* a barrier: rank 0 may finish before the others have */
    if (ring_allreduce(c, &bar, 1) < 0)                /* their last sums, so wait for all of them */
        return 1;
    double step = (now_sec() - t0) / epochs;
    float v[3];                                        /* rank 0's weights to all (a sum with zeros) ... */
    for (int j = 0; j < 3; j++)
        v[j] = c->rank == 0 ? w[j] : 0;
    ring_allreduce(c, v, 3);
    float differ = memcmp(v, w, sizeof v) != 0;        /* ... and how many ranks have others */
    ring_allreduce(c, &differ, 1);
    if (c->rank == 0) {
        printf("  %.2f ms a step; all %d ranks have the same weights: %s\n", step * 1e3, c->size,
               differ == 0 ? "yes" : "NO");
        printf("  energy (kcal) = %.3f x fat + %.3f x carbohydrate + %.3f x protein (g)\n", w[0], w[1], w[2]);
    }
    return differ != 0;
}

int main(int argc, char **argv) {
    int local = 0, rank = -1, size = 0, o;
    char *hostlist = NULL;
    while ((o = getopt(argc, argv, "l:r:n:H:a:e:x:")) != -1)
        switch (o) {
        case 'l': local = atoi(optarg); break;
        case 'r': rank = atoi(optarg); break;
        case 'n': size = atoi(optarg); break;
        case 'H': hostlist = optarg; break;
        case 'a': alg = strcmp(optarg, "ps") == 0 ? ALG_PS : ALG_RING; break;
        case 'e': epochs = atoi(optarg); break;
        case 'x': extra = (size_t)atol(optarg); break;
        default: return 2;
        }
    signal(SIGPIPE, SIG_IGN);
    if ((smp = samples_load("../data/products.bin", &nsmp)) == NULL) {
        perror("dptrain: ../data/products.bin");
        return 1;
    }
    if (local > 0)
        return comm_run_local(local, train, NULL) == 0 ? 0 : 1;
    const char *hosts[COMM_MAX];
    int ports[COMM_MAX], k = 0;
    for (char *h = strtok(hostlist ? hostlist : (char[]){""}, ","); h && k < COMM_MAX; h = strtok(NULL, ","))
        ports[k] = 7400 + k, hosts[k++] = h;
    if (rank < 0 || size < 1 || k != size) {
        fprintf(stderr, "usage: dptrain -l SIZE [options]  or  dptrain -r RANK -n SIZE -H h0,h1,... [options]\n");
        return 2;
    }
    struct comm c;
    int lfd = comm_listen(hosts[rank], ports[rank]);
    if (lfd < 0 || comm_init(&c, rank, size, lfd, hosts, ports) < 0) {
        fprintf(stderr, "dptrain: rank %d could not join the others\n", rank);
        return 1;
    }
    close(lfd);
    int rc = train(&c, NULL);
    comm_close(&c);
    return rc;
}
