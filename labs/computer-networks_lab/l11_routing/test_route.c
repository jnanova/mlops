/* test_route.c: the tests of Lab 11 (make test). */
#include "route.h"
#include "labtest.h"
#include <string.h>

static struct graph g;
static struct dv s;

static int id(const char *n) { return graph_find(&g, n); }

static int converge(int poison) {                    /* rounds until one changes nothing (that one counted) */
    for (int r = 1; r <= 60; r++)
        if (dv_round(&g, &s, poison) == 0)
            return r;
    return -1;
}

static void cut(const char *a, const char *b) {      /* a link fails; its two ends notice at once */
    int i = id(a), j = id(b);
    g.cost[i][j] = g.cost[j][i] = 0;
    for (int d = 0; d < g.n; d++) {
        if (s.via[i][d] == j)
            s.dist[i][d] = INF, s.via[i][d] = -1;
        if (s.via[j][d] == i)
            s.dist[j][d] = INF, s.via[j][d] = -1;
    }
}

int main(void) {
    int dist[MAXN], prev[MAXN], hop[MAXN];

    SECTION("11.1 spf");
    CHECK_INT(graph_load("topo/square.topo", &g), 0);
    spf(&g, id("A"), dist, prev);
    CHECK(dist[id("A")] == 0 && dist[id("B")] == 1 && dist[id("C")] == 2 && dist[id("D")] == 3);
    CHECK(prev[id("D")] == id("C") && prev[id("C")] == id("B") && prev[id("A")] == -1);   /* not the direct 5 */
    struct graph tie = {.n = 4};
    strcpy(tie.name[0], "A"), strcpy(tie.name[1], "B"), strcpy(tie.name[2], "C"), strcpy(tie.name[3], "D");
    tie.cost[0][1] = tie.cost[1][0] = tie.cost[0][2] = tie.cost[2][0] = 1;
    tie.cost[1][3] = tie.cost[3][1] = tie.cost[2][3] = tie.cost[3][2] = 1;
    spf(&tie, 0, dist, prev);
    CHECK(dist[3] == 2 && prev[3] == 1);               /* two paths of 2: the one through B, found first */
    tie.cost[1][3] = tie.cost[3][1] = tie.cost[2][3] = tie.cost[3][2] = 0;
    spf(&tie, 0, dist, prev);
    CHECK(dist[3] == -1 && prev[3] == -1);             /* D cut off */
    CHECK_INT(graph_load("topo/india.topo", &g), 0);
    CHECK_INT(g.n, 16);
    spf(&g, id("Bengaluru"), dist, prev);
    CHECK_INT(dist[id("Chennai")], 3);
    CHECK_INT(dist[id("Mumbai")], 7);                  /* through Pune (6 + 1), not Hyderabad (4 + 4 + 1) */
    CHECK_INT(dist[id("Delhi")], 16);                  /* Hyderabad, Nagpur, Bhopal: 4 + 4 + 3 + 5 */
    CHECK_INT(dist[id("Guwahati")], 20);
    CHECK_INT(prev[id("Delhi")], id("Bhopal"));

    SECTION("11.2 first_hops");
    first_hops(&g, id("Bengaluru"), prev, hop);
    CHECK_INT(hop[id("Bengaluru")], id("Bengaluru"));
    CHECK_INT(hop[id("Chennai")], id("Chennai"));
    CHECK_INT(hop[id("Mumbai")], id("Pune"));
    CHECK_INT(hop[id("Delhi")], id("Hyderabad"));
    CHECK_INT(hop[id("Guwahati")], id("Hyderabad"));
    spf(&tie, 0, dist, prev);
    first_hops(&tie, 0, prev, hop);
    CHECK(hop[3] == -1 && hop[1] == 1);

    SECTION("11.3 dv_init and dv_round");
    CHECK_INT(graph_load("topo/square.topo", &g), 0);
    dv_init(&g, &s);
    CHECK(s.dist[id("A")][id("D")] == 5 && s.via[id("A")][id("D")] == id("D"));   /* only its own links */
    CHECK(s.dist[id("A")][id("C")] == INF && s.via[id("A")][id("C")] == -1);
    CHECK(s.dist[id("A")][id("A")] == 0);
    int r = converge(0);
    CHECK(r > 1 && r <= 4);
    int same = 1;
    for (int i = 0; i < g.n; i++) {                    /* the same distances as Dijkstra, from every router */
        spf(&g, i, dist, prev);
        for (int d = 0; d < g.n; d++)
            same = same && s.dist[i][d] == dist[d];
    }
    CHECK(same);
    CHECK_INT(s.via[id("A")][id("D")], id("B"));       /* A now reaches D by B and C, at 3 */
    CHECK_INT(graph_load("topo/chain.topo", &g), 0);
    dv_init(&g, &s);
    converge(0);
    CHECK(s.dist[id("A")][id("C")] == 2 && s.via[id("A")][id("C")] == id("B"));
    cut("B", "C");
    r = converge(0);
    CHECK(r >= 12);                                    /* A and B count to infinity, one or two a round */
    CHECK(s.dist[id("A")][id("C")] == INF && s.via[id("A")][id("C")] == -1);
    CHECK(s.dist[id("B")][id("C")] == INF);
    CHECK_INT(graph_load("topo/chain.topo", &g), 0);
    dv_init(&g, &s);
    converge(1);
    cut("B", "C");
    r = converge(1);
    CHECK(r >= 1 && r <= 3);                           /* poisoned reverse: A never offered B a way to C */
    CHECK(s.dist[id("A")][id("C")] == INF && s.dist[id("B")][id("C")] == INF);

    SECTION("11.4 lsdb_receive and lsdb_graph");
    CHECK_INT(graph_load("topo/square.topo", &g), 0);
    struct lsdb db;
    memset(&db, 0, sizeof db);
    struct lsa l1, l2;
    lsa_make(&g, id("A"), 5, &l1);
    CHECK_INT(lsdb_receive(&db, &l1), 1);              /* new */
    CHECK_INT(lsdb_receive(&db, &l1), 0);              /* a copy */
    lsa_make(&g, id("A"), 4, &l2);
    CHECK_INT(lsdb_receive(&db, &l2), 0);              /* older */
    CHECK_INT(db.lsa[id("A")].seq, 5);
    lsa_make(&g, id("A"), 6, &l2);
    CHECK_INT(lsdb_receive(&db, &l2), 1);              /* newer */
    struct graph mine;
    lsdb_graph(&db, &g, &mine);
    CHECK(mine.cost[id("A")][id("B")] == 0);           /* only A has spoken: no link passes the two-way check */
    for (int i = 0; i < g.n; i++) {
        lsa_make(&g, i, 1, &l1);
        lsdb_receive(&db, &l1);
    }
    lsdb_graph(&db, &g, &mine);
    CHECK(memcmp(mine.cost, g.cost, sizeof g.cost) == 0);
    db.lsa[id("D")].n = 1;                             /* D's LSA lists only C: the link D-A is not two-way */
    db.lsa[id("D")].nbr[0] = id("C"), db.lsa[id("D")].cost[0] = 1;
    lsdb_graph(&db, &g, &mine);
    CHECK(mine.cost[id("A")][id("D")] == 0 && mine.cost[id("D")][id("A")] == 0 && mine.cost[id("C")][id("D")] == 1);
    return report("test_route");
}
