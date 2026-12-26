/* dvsim.c: a distance-vector protocol, round by round (given), built on step 11.3.
 *     ./dvsim TOPO DEST [-f A:B] [-p] [-h]
 * Runs rounds until nothing changes, showing every router's distance to DEST after each round; with -f, the link
 * A-B then fails and the rounds go on until nothing changes again (or 40 rounds); -p turns on poisoned reverse;
 * -h counts hops, as RIP does (every link costs 1), so that no path is longer than infinity, 16.
 */
#include "route.h"
#include "labutil.h"
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static struct graph g;
static struct dv s;
static int poison_on;

static void show(int round, int dest, int changes) {
    printf("%5d ", round);
    for (int i = 0; i < g.n; i++) {
        if (s.dist[i][dest] >= INF)
            printf(" %4s", "inf");
        else
            printf(" %4d", s.dist[i][dest]);
    }
    printf("   %d changed\n", changes);
}

static int converge(int dest, int start) {
    for (int r = start; r < start + 40; r++) {
        int c = dv_round(&g, &s, poison_on);
        if (g.n <= 16)
            show(r, dest, c);
        if (c == 0)
            return r;
    }
    return -1;
}

int main(int argc, char **argv) {
    char *fail = NULL;
    int opt;
    int hops = 0;
    while ((opt = getopt(argc, argv, "f:ph")) != -1) {
        if (opt == 'f')
            fail = optarg;
        else if (opt == 'p')
            poison_on = 1;
        else if (opt == 'h')
            hops = 1;
        else
            optind = argc + 1;
    }
    if (optind != argc - 2 || graph_load(argv[optind], &g) < 0)
        die("usage: dvsim TOPO DEST [-f A:B] [-p] [-h]");
    for (int i = 0; hops && i < g.n; i++)
        for (int j = 0; j < g.n; j++)
            g.cost[i][j] = g.cost[i][j] > 0;
    int dest = graph_find(&g, argv[optind + 1]);
    if (dest < 0)
        die("dvsim: no router %s", argv[optind + 1]);
    printf("the distance of every router to %s%s, round by round%s\nround", g.name[dest], hops ? " in hops" : "",
           poison_on ? ", with poisoned reverse" : "");
    for (int i = 0; i < g.n; i++)
        printf(" %4.4s", g.name[i]);
    printf("\n");
    dv_init(&g, &s);
    show(0, dest, 0);
    int r = converge(dest, 1);
    printf("no change in round %d: converged\n", r);
    if (fail) {
        char a[NAMELEN], b[NAMELEN];
        if (sscanf(fail, "%15[^:]:%15s", a, b) != 2 || graph_find(&g, a) < 0 || graph_find(&g, b) < 0)
            die("dvsim: -f wants A:B, two routers");
        int i = graph_find(&g, a), j = graph_find(&g, b);
        g.cost[i][j] = g.cost[j][i] = 0;
        for (int d = 0; d < g.n; d++) {                /* the two ends notice at once */
            if (s.via[i][d] == j)
                s.dist[i][d] = INF, s.via[i][d] = -1;
            if (s.via[j][d] == i)
                s.dist[j][d] = INF, s.via[j][d] = -1;
        }
        printf("the link %s-%s fails\n", a, b);
        r = converge(dest, r + 1);
        if (r < 0)
            printf("still changing after 40 more rounds\n");
        else
            printf("no change in round %d: converged\n", r);
    }
    return 0;
}
