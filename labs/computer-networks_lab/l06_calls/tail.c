/* tail.c: Lab 6, given. The product-lookup server of the lab, made to behave like a real one: most replies take a
 * millisecond or two, a few are slow (a cold cache, a pause for garbage collection, a busy disk), fewer still stall
 * for a second, and now and then the connection is lost. Each request is one frame holding a barcode; the reply is
 * one frame, "CODE|NAME|ENERGY kcal|GRADE" or "CODE|not found", as in Lab 3. For the tests a request may begin with an order to the server:
 *     fast:CODE   no delay       slow:CODE   slow_ms        stall:CODE   stall_ms        drop:CODE   close at once
 *     first:CODE  the first such request for CODE closes the connection; the later ones are answered at once
 */
#include "calls.h"
#include "labutil.h"
#include "netutil.h"
#include "product.h"
#include <math.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static const struct tail_cfg *cfg;
static struct product *prods;
static size_t nprods;
static char *names;
static pthread_mutex_t rng_lock = PTHREAD_MUTEX_INITIALIZER;
static unsigned rng;
static char firsts[64][24];                         /* the codes of first: orders seen so far */
static int nfirsts;

static int first_time(const char *code) {          /* 1 the first time code is seen here */
    pthread_mutex_lock(&rng_lock);
    int seen = 0;
    for (int i = 0; i < nfirsts && !seen; i++)
        seen = strcmp(firsts[i], code) == 0;
    if (!seen && nfirsts < 64)
        snprintf(firsts[nfirsts++], sizeof firsts[0], "%.23s", code);
    pthread_mutex_unlock(&rng_lock);
    return !seen;
}

static double uniform(void) {                       /* in [0, 1), from one generator shared by the threads */
    pthread_mutex_lock(&rng_lock);
    double u = rand_r(&rng) / (RAND_MAX + 1.0);
    pthread_mutex_unlock(&rng_lock);
    return u;
}

static void *conn(void *arg) {
    int fd = (int)(intptr_t)arg;
    char req[128], resp[256];
    ssize_t n;
    while ((n = frame_recv(fd, req, sizeof req - 1)) > 0) {
        req[n] = '\0';
        char *code = req, *colon = strchr(req, ':');
        double ms = 1.0 - 0.5 * log(1.0 - uniform());         /* 1 ms of work, and an exponential 0.5 ms more */
        double u = uniform() * 100;
        int drop = 0;
        if (colon) {                                          /* an order from a test */
            *colon = '\0', code = colon + 1;
            ms = strcmp(req, "slow") == 0 ? cfg->slow_ms : strcmp(req, "stall") == 0 ? cfg->stall_ms : 0;
            drop = strcmp(req, "drop") == 0 || (strcmp(req, "first") == 0 && first_time(code));
        } else if (u < cfg->drop_pct) {
            drop = 1;
        } else if (u < cfg->drop_pct + cfg->stall_pct) {
            ms = cfg->stall_ms * (0.8 + 0.4 * uniform());
        } else if (u < cfg->drop_pct + cfg->stall_pct + cfg->slow_pct) {
            ms = cfg->slow_ms * (0.5 + uniform());
        }
        if (drop)
            break;
        ms_sleep(ms);
        const struct product *p = prod_find(prods, nprods, code);
        char name[160];
        int len = p ? snprintf(resp, sizeof resp, "%.20s|%s|%.0f kcal|%c", code,
                               prod_name(p, names, name, sizeof name)[0] ? name : "(no name)",
                               isnan(p->nutr[N_ENERGY]) ? 0.0 : p->nutr[N_ENERGY], p->nutriscore)
                    : snprintf(resp, sizeof resp, "%.20s|not found", code);
        if (frame_send(fd, resp, (uint32_t)len) < 0)
            break;                                            /* the client gave up and closed: fine */
    }
    close(fd);
    return NULL;
}

void tail_serve(int lfd, const struct tail_cfg *c) {
    cfg = c;
    rng = c->seed;
    size_t nlen;
    if (prods == NULL && ((prods = prod_load("../data/products.bin", &nprods)) == NULL ||
                          (names = names_load("../data/products.names", &nlen)) == NULL))
        die("tail: cannot load the products of ../data");
    for (;;) {
        int fd = accept(lfd, NULL, NULL);
        pthread_t t;
        if (fd >= 0 && pthread_create(&t, NULL, conn, (void *)(intptr_t)fd) == 0)
            pthread_detach(t);
        else if (fd >= 0)
            close(fd);
    }
}
