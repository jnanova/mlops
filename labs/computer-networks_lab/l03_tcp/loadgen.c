/* loadgen.c: a load generator for the lookup server (given). C clients, each a thread with its own connection,
 * send R requests each, one after another (each waits for its answer), for barcodes taken in turn from the products
 * table; then it prints the requests per second, the percentiles of the latency of a request, and the longest that
 * a client waited for its first answer (from the start of its connect).
 *     ./loadgen HOST PORT CLIENTS REQUESTS [DATA_DIR]
 */
#include "labutil.h"
#include "netutil.h"
#include "product.h"
#include "tcp.h"
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static const char *HOST, *PORT;
static int R;
static struct product *P;
static size_t N;
static double *LAT;                            /* the latency of every request, in seconds */
static int failed;
static double *FIRST;                          /* each client: from the start of connect to its first answer */

static void *client(void *arg) {
    int id = (int)(intptr_t)arg;
    double tc = now_sec();
    int fd = tcp_connect(HOST, PORT);
    if (fd < 0) {
        __atomic_add_fetch(&failed, 1, __ATOMIC_RELAXED);
        return NULL;
    }
    char rep[MAXMSG];
    for (int i = 0; i < R; i++) {
        const char *code = P[((size_t)id * 7919 + (size_t)i * 104729) % N].code;
        double t0 = now_sec();
        if (msg_send(fd, code, (uint32_t)strnlen(code, sizeof P->code)) < 0 || msg_recv(fd, rep, sizeof rep) <= 0) {
            __atomic_add_fetch(&failed, 1, __ATOMIC_RELAXED);
            break;
        }
        LAT[(size_t)id * (size_t)R + (size_t)i] = now_sec() - t0;
        if (i == 0)
            FIRST[id] = now_sec() - tc;
    }
    close(fd);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 5) {
        fprintf(stderr, "usage: %s HOST PORT CLIENTS REQUESTS [DATA_DIR]\n", argv[0]);
        return 2;
    }
    HOST = argv[1], PORT = argv[2];
    int C = atoi(argv[3]);
    R = atoi(argv[4]);
    char path[512];
    snprintf(path, sizeof path, "%s/products.bin", argc > 5 ? argv[5] : "../data");
    if ((P = prod_load(path, &N)) == NULL)
        die("loadgen: %s", path);
    LAT = calloc((size_t)C * (size_t)R, sizeof *LAT);
    FIRST = calloc((size_t)C, sizeof *FIRST);
    pthread_t *t = malloc((size_t)C * sizeof *t);
    double t0 = now_sec();
    for (int i = 0; i < C; i++)
        pthread_create(&t[i], NULL, client, (void *)(intptr_t)i);
    for (int i = 0; i < C; i++)
        pthread_join(t[i], NULL);
    double wall = now_sec() - t0;
    size_t n = (size_t)C * (size_t)R;
    qsort(LAT, n, sizeof *LAT, cmp_double);
    qsort(FIRST, (size_t)C, sizeof *FIRST, cmp_double);
    printf("%2d clients x %4d: %7.0f requests/s; latency p50 %6.3f ms, p99 %6.3f ms; first answer within %7.1f ms%s\n",
           C, R, n / wall, percentile(LAT, n, 50) * 1e3, percentile(LAT, n, 99) * 1e3, FIRST[C - 1] * 1e3,
           failed ? "  (some clients failed)" : "");
    free(FIRST);
    free(LAT);
    free(t);
    free(P);
    return failed != 0;
}
