/* route.c: Lab 11. Four steps: Dijkstra's shortest paths, the first hops of a forwarding table, a distance-vector
 * protocol (its start and its rounds, with poisoned reverse), and the link-state database that flooding fills. */
#include "route.h"
#include "labutil.h"
#include <string.h>

/* TODO 11.1: Dijkstra's algorithm */
void spf(const struct graph *g, int src, int *dist, int *prev) {
    (void)g, (void)src, (void)dist, (void)prev;
    TODO("11.1");
}

/* TODO 11.2: The first hops */
void first_hops(const struct graph *g, int src, const int *prev, int *hop) {
    (void)g, (void)src, (void)prev, (void)hop;
    TODO("11.2");
}

/* TODO 11.3: Distance vectors */
void dv_init(const struct graph *g, struct dv *s) {
    (void)g, (void)s;
    TODO("11.3");
}

int dv_round(const struct graph *g, struct dv *s, int poison) {
    (void)g, (void)s, (void)poison;
    TODO("11.3");
}

/* TODO 11.4: The link-state database */
int lsdb_receive(struct lsdb *db, const struct lsa *l) {
    (void)db, (void)l;
    TODO("11.4");
}

void lsdb_graph(const struct lsdb *db, const struct graph *names, struct graph *out) {
    (void)db, (void)names, (void)out;
    TODO("11.4");
}
