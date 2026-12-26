/* caller.c: the client of Lab 6 (given). N calls, C at a time, to two servers in turn, in one of four ways:
 *     plain    call_deadline with a deadline of 10 s: in effect, no time-out
 *     timeout  call_deadline with a deadline of 50 ms
 *     retry    call_retry: up to 3 attempts of 25 ms each, back-off from 5 ms (at most 50 ms), all within 200 ms
 *     hedge    call_hedged: the other server is asked too if no reply came within 10 ms; all within 200 ms
 *     ./caller [-n N] [-c C] MODE HOST:PORT HOST:PORT
 * It prints how many calls failed, how many requests were sent, the percentiles of the latency of the calls that
 * succeeded, and what a request that fans out to 10 such calls in parallel would see (by resampling: each fan-out
 * takes 10 of the measured calls at random; it is as slow as the slowest, and fails if any of them failed).
 */
#include "calls.h"
#include "labutil.h"
#include "netutil.h"
#include "product.h"
#include <math.h>
#include <pthread.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

enum { FANOUT = 10 };
static const char *mode;
static char host[2][64], port[2][16];
static int N = 2000, C = 8;
static double *lat;                                  /* ms; INFINITY for a call that failed */
static int *sentv;
static struct product *P;
static size_t NP;

static void *worker(void *arg) {
    int w = (int)(long)arg;
    struct target t[2] = {{host[0], port[0], -1}, {host[1], port[1], -1}};
    struct policy pol = {.tries = 3, .attempt_ms = 25, .deadline_ms = 200, .base_ms = 5, .cap_ms = 50,
                         .seed = (unsigned)w + 1};
    unsigned seed = 1000u + (unsigned)w;
    char resp[256];
    for (int i = w; i < N; i += C) {
        const char *code = P[(size_t)rand_r(&seed) % NP].code;
        struct target *a = &t[i % 2], *b = &t[1 - i % 2];
        double t0 = now_sec();
        ssize_t n = -1;
        int sent = 1, which;
        if (strcmp(mode, "plain") == 0)
            n = call_deadline(a, code, resp, sizeof resp, t0 + 10);
        else if (strcmp(mode, "timeout") == 0)
            n = call_deadline(a, code, resp, sizeof resp, t0 + 0.050);
        else if (strcmp(mode, "retry") == 0)
            n = call_retry(a, code, resp, sizeof resp, &pol, &sent);
        else
            n = call_hedged(a, b, code, resp, sizeof resp, 10, 200, &which, &sent);
        lat[i] = n >= 0 ? (now_sec() - t0) * 1000 : INFINITY;
        sentv[i] = sent;
    }
    for (int k = 0; k < 2; k++)
        if (t[k].fd >= 0)
            close(t[k].fd);
    return NULL;
}

int main(int argc, char **argv) {
    int opt;
    while ((opt = getopt(argc, argv, "n:c:")) != -1) {
        if (opt == 'n')
            N = atoi(optarg);
        else if (opt == 'c')
            C = atoi(optarg);
        else
            optind = argc + 1;
    }
    if (optind != argc - 3 || N < 1 || C < 1 || C > 64) {
        fprintf(stderr, "usage: %s [-n N] [-c C] plain|timeout|retry|hedge HOST:PORT HOST:PORT\n", argv[0]);
        return 2;
    }
    mode = argv[optind];
    if (strcmp(mode, "plain") && strcmp(mode, "timeout") && strcmp(mode, "retry") && strcmp(mode, "hedge"))
        die("caller: unknown mode %s", mode);
    for (int k = 0; k < 2; k++)
        if (sscanf(argv[optind + 1 + k], "%63[^:]:%15s", host[k], port[k]) != 2)
            die("caller: %s is not HOST:PORT", argv[optind + 1 + k]);
    if ((P = prod_load("../data/products.bin", &NP)) == NULL)
        die("caller: cannot load ../data/products.bin");
    signal(SIGPIPE, SIG_IGN);
    lat = malloc((size_t)N * sizeof *lat);
    sentv = malloc((size_t)N * sizeof *sentv);
    pthread_t th[64];
    double t0 = now_sec();
    for (long w = 0; w < C; w++)
        pthread_create(&th[w], NULL, worker, (void *)w);
    for (int w = 0; w < C; w++)
        pthread_join(th[w], NULL);
    double secs = now_sec() - t0;
    int fails = 0;
    long sent = 0;
    double *ok = malloc((size_t)N * sizeof *ok);
    int nok = 0;
    for (int i = 0; i < N; i++) {
        sent += sentv[i];
        if (isinf(lat[i]))
            fails++;
        else
            ok[nok++] = lat[i];
    }
    qsort(ok, (size_t)nok, sizeof *ok, cmp_double);
    printf("%-8s %d calls in %.1f s: %d failed (%.2f%%); %ld requests sent (%+.1f%%)\n", mode, N, secs, fails,
           100.0 * fails / N, sent, 100.0 * (sent - N) / N);
    if (nok > 0)
        printf("         latency (ms) p50 %.1f  p90 %.1f  p99 %.1f  p99.9 %.1f  max %.1f\n", percentile(ok, nok, 50),
               percentile(ok, nok, 90), percentile(ok, nok, 99), percentile(ok, nok, 99.9), ok[nok - 1]);
    enum { S = 20000 };                                /* the fan-outs, resampled */
    double *fan = malloc(S * sizeof *fan);
    unsigned seed = 7;
    int ffail = 0, nfan = 0, slow = 0;
    for (int s = 0; s < S; s++) {
        double m = 0;
        for (int k = 0; k < FANOUT; k++) {
            double x = lat[(size_t)rand_r(&seed) % (size_t)N];
            m = x > m ? x : m;
        }
        if (isinf(m))
            ffail++;
        else
            fan[nfan++] = m, slow += m > 20;
    }
    qsort(fan, (size_t)nfan, sizeof *fan, cmp_double);
    if (nfan > 0)
        printf("         fan-out to %d: p50 %.1f  p99 %.1f ms; %.1f%% wait over 20 ms; %.1f%% fail\n", FANOUT,
               percentile(fan, nfan, 50), percentile(fan, nfan, 99), 100.0 * slow / S, 100.0 * ffail / S);
    free(ok), free(fan), free(lat), free(sentv), free(P);
    return 0;
}
