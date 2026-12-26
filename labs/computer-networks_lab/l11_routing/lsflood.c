/* lsflood.c: link-state routing, by flooding (given), built on steps 11.1 and 11.4.
 *     ./lsflood TOPO [-f A:B]
 * Every router makes its LSA and sends it to its neighbours; a router that receives an LSA it did not have keeps it
 * and sends it on to its other neighbours. When no message is left, every database should be the same, and every
 * router's Dijkstra on its own database should give what Dijkstra on the true topology gives. With -f, the link A-B
 * then fails: its two ends make new LSAs (a higher sequence number), which are flooded in turn.
 */
#include "route.h"
#include "labutil.h"
#include <stdio.h>
#include <string.h>
#include <unistd.h>

enum { QMAX = 1 << 16 };
static struct graph g;
static struct lsdb db[MAXN];
static struct { int from, to; struct lsa l; } q[QMAX];
static int qh, qt;

static void send_all(int r, int except, const struct lsa *l) {
    for (int k = 0; k < g.n; k++)
        if (g.cost[r][k] > 0 && k != except && qt < QMAX)
            q[qt].from = r, q[qt].to = k, q[qt++].l = *l;
}

static long flood(void) {
    long msgs = 0;
    while (qh < qt) {
        int from = q[qh].from, to = q[qh].to;
        struct lsa l = q[qh++].l;
        msgs++;
        if (lsdb_receive(&db[to], &l))
            send_all(to, from, &l);
    }
    qh = qt = 0;
    return msgs;
}

static int check(void) {                       /* every router's own Dijkstra against the truth */
    int ok = 1;
    for (int r = 0; r < g.n; r++) {
        static struct graph mine;
        int d1[MAXN], p1[MAXN], d2[MAXN], p2[MAXN];
        lsdb_graph(&db[r], &g, &mine);
        spf(&mine, r, d1, p1);
        spf(&g, r, d2, p2);
        ok = ok && memcmp(d1, d2, sizeof(int) * (size_t)g.n) == 0;
    }
    return ok;
}

int main(int argc, char **argv) {
    char *fail = NULL;
    int opt;
    while ((opt = getopt(argc, argv, "f:")) != -1)
        fail = opt == 'f' ? optarg : NULL;
    if (optind != argc - 1 || graph_load(argv[optind], &g) < 0)
        die("usage: lsflood TOPO [-f A:B]");
    int links = 0;
    for (int i = 0; i < g.n; i++)
        for (int j = i + 1; j < g.n; j++)
            links += g.cost[i][j] > 0;
    for (int r = 0; r < g.n; r++) {
        struct lsa l;
        lsa_make(&g, r, 1, &l);
        lsdb_receive(&db[r], &l);
        send_all(r, -1, &l);
    }
    long m = flood();
    printf("%d routers, %d links: %ld messages to flood %d LSAs; every router's paths are right: %s\n", g.n, links, m,
           g.n, check() ? "yes" : "NO");
    if (fail) {
        char a[NAMELEN], b[NAMELEN];
        if (sscanf(fail, "%15[^:]:%15s", a, b) != 2 || graph_find(&g, a) < 0 || graph_find(&g, b) < 0)
            die("lsflood: -f wants A:B, two routers");
        int i = graph_find(&g, a), j = graph_find(&g, b);
        g.cost[i][j] = g.cost[j][i] = 0;
        int ends[2] = {i, j};
        for (int k = 0; k < 2; k++) {
            struct lsa l;
            lsa_make(&g, ends[k], 2, &l);
            lsdb_receive(&db[ends[k]], &l);
            send_all(ends[k], -1, &l);
        }
        m = flood();
        printf("the link %s-%s fails: %ld messages to flood the 2 new LSAs; every router's paths are right: %s\n", a,
               b, m, check() ? "yes" : "NO");
    }
    return 0;
}
