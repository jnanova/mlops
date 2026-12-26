/* route_util.c: Lab 11, given. Reading a topology. */
#include "route.h"
#include <stdio.h>
#include <string.h>

int graph_find(const struct graph *g, const char *name) {
    for (int i = 0; i < g->n; i++)
        if (strcmp(g->name[i], name) == 0)
            return i;
    return -1;
}

static int intern(struct graph *g, const char *name) {
    int i = graph_find(g, name);
    if (i >= 0 || g->n == MAXN)
        return i;
    snprintf(g->name[g->n], NAMELEN, "%s", name);
    return g->n++;
}

int graph_load(const char *path, struct graph *g) {
    FILE *f = fopen(path, "r");
    if (!f)
        return -1;
    memset(g, 0, sizeof *g);
    char line[256], a[64], b[64];
    int c;
    while (fgets(line, sizeof line, f)) {
        if (line[0] == '#' || sscanf(line, "%63s %63s %d", a, b, &c) != 3)
            continue;
        int i = intern(g, a), j = intern(g, b);
        if (i < 0 || j < 0 || i == j || c <= 0) {
            fclose(f);
            return -1;
        }
        g->cost[i][j] = g->cost[j][i] = c;            /* links are both ways, with one cost */
    }
    fclose(f);
    return 0;
}

void lsa_make(const struct graph *g, int r, unsigned seq, struct lsa *l) {
    memset(l, 0, sizeof *l);
    l->origin = r, l->seq = seq;
    for (int j = 0; j < g->n; j++)
        if (g->cost[r][j] > 0)
            l->nbr[l->n] = j, l->cost[l->n++] = g->cost[r][j];
}
