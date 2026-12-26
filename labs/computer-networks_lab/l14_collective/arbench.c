/* arbench.c: times the ring all-reduce and the parameter server on vectors from 4 KiB to 16 MiB (given).
 *
 *     ./arbench -l SIZE [-m MB]                 SIZE ranks, as processes on this machine, over 127.0.0.1
 *     ./arbench -r RANK -n SIZE -H HOSTS [-m MB] one rank of SIZE; HOSTS is h0,h1,...: rank r listens at hosts[r],
 *                                               port 7400 + r (one such command for each rank)
 *
 * Rank 0 prints, for each size and algorithm, the median of 3 runs of the time the slowest rank took (a rank's
 * call can return while its last bytes are still on their way), the algorithm bandwidth (the bytes of the
 * vector over the time) and the bus bandwidth: the algorithm bandwidth times 2 (p - 1) / p, the rate at which each
 * link carries data in a ring all-reduce (as nccl-tests reports it). Every sum is checked. */
#include "coll.h"
#include "labutil.h"
#include "netutil.h"
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static long max_mb = 16;

static int bench(struct comm *c, void *arg) {
    (void)arg;
    int p = c->size;
    size_t maxn = (size_t)max_mb << 18;                /* floats */
    float *x = malloc(maxn * sizeof *x), bar = 0;
    if (!x)
        return 1;
    if (c->rank == 0)
        printf("%d ranks\n%10s  %-6s %9s %11s %11s\n", p, "bytes", "alg", "time (ms)", "algbw MB/s", "busbw MB/s");
    for (size_t bytes = 4096; bytes <= maxn * sizeof *x; bytes *= 4) {
        size_t n = bytes / sizeof *x;
        for (int alg = ALG_RING; alg <= ALG_PS; alg++) {
            double t[3];
            for (int k = 0; k < 3; k++) {
                for (size_t i = 0; i < n; i++)
                    x[i] = (float)(c->rank + 1);
                ring_allreduce(c, &bar, 1);            /* a barrier: every rank starts together */
                double t0 = now_sec();
                if ((alg == ALG_RING ? ring_allreduce(c, x, n) : ps_allreduce(c, x, n)) < 0)
                    return 1;
                float tr[COMM_MAX] = {0};                  /* each rank's time in its own slot, summed: */
                tr[c->rank] = (float)(now_sec() - t0);    /* every rank learns every rank's time */
                if (ring_allreduce(c, tr, (size_t)p) < 0)
                    return 1;
                t[k] = 0;
                for (int r = 0; r < p; r++)             /* the all-reduce ends when the slowest rank has the sum */
                    t[k] = tr[r] > t[k] ? tr[r] : t[k];
                for (size_t i = 0; i < n; i += 1021)
                    if (x[i] != (float)(p * (p + 1) / 2)) {
                        fprintf(stderr, "arbench: rank %d: a wrong sum\n", c->rank);
                        return 1;
                    }
            }
            qsort(t, 3, sizeof t[0], cmp_double);
            double alg_bw = (double)bytes / t[1] / 1e6;
            if (c->rank == 0)
                printf("%10zu  %-6s %9.2f %11.1f %11.1f\n", bytes, alg == ALG_RING ? "ring" : "ps", t[1] * 1e3,
                       alg_bw, alg_bw * 2 * (p - 1) / p);
            fflush(stdout);
        }
    }
    free(x);
    return 0;
}

int main(int argc, char **argv) {
    int local = 0, rank = -1, size = 0, o;
    char *hostlist = NULL;
    while ((o = getopt(argc, argv, "l:r:n:H:m:")) != -1)
        switch (o) {
        case 'l': local = atoi(optarg); break;
        case 'r': rank = atoi(optarg); break;
        case 'n': size = atoi(optarg); break;
        case 'H': hostlist = optarg; break;
        case 'm': max_mb = atol(optarg); break;
        default: return 2;
        }
    signal(SIGPIPE, SIG_IGN);
    if (local > 0)
        return comm_run_local(local, bench, NULL) == 0 ? 0 : 1;
    const char *hosts[COMM_MAX];
    int ports[COMM_MAX], k = 0;
    for (char *h = strtok(hostlist ? hostlist : (char[]){""}, ","); h && k < COMM_MAX; h = strtok(NULL, ","))
        ports[k] = 7400 + k, hosts[k++] = h;
    if (rank < 0 || size < 1 || k != size) {
        fprintf(stderr, "usage: arbench -l SIZE [-m MB]  or  arbench -r RANK -n SIZE -H h0,h1,... [-m MB]\n");
        return 2;
    }
    struct comm c;
    int lfd = comm_listen(hosts[rank], ports[rank]);
    if (lfd < 0 || comm_init(&c, rank, size, lfd, hosts, ports) < 0) {
        fprintf(stderr, "arbench: rank %d could not join the others\n", rank);
        return 1;
    }
    close(lfd);
    int rc = bench(&c, NULL);
    comm_close(&c);
    return rc;
}
