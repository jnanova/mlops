/* paths.c: the forwarding table of one router, by Dijkstra's algorithm (given), built on steps 11.1 and 11.2.
 *     ./paths TOPO ROUTER
 */
#include "route.h"
#include "labutil.h"
#include <stdio.h>

int main(int argc, char **argv) {
    static struct graph g;
    if (argc != 3 || graph_load(argv[1], &g) < 0)
        die("usage: paths TOPO ROUTER (and TOPO must be a topology)");
    int src = graph_find(&g, argv[2]);
    if (src < 0)
        die("paths: no router %s in %s", argv[2], argv[1]);
    int dist[MAXN], prev[MAXN], hop[MAXN];
    spf(&g, src, dist, prev);
    first_hops(&g, src, prev, hop);
    printf("the forwarding table of %s (%d routers)\n%-12s %4s  %-12s %s\n", g.name[src], g.n, "destination",
           "cost", "first hop", "the whole path");
    for (int d = 0; d < g.n; d++) {
        if (d == src)
            continue;
        if (dist[d] < 0) {
            printf("%-12s %4s  %-12s\n", g.name[d], "-", "unreachable");
            continue;
        }
        int path[MAXN], k = 0;
        for (int v = d; v >= 0; v = prev[v])
            path[k++] = v;
        printf("%-12s %4d  %-12s ", g.name[d], dist[d], g.name[hop[d]]);
        for (int i = k - 1; i >= 0; i--)
            printf("%s%s", g.name[path[i]], i ? " > " : "\n");
    }
    return 0;
}
