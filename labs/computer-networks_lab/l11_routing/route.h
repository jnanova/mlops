/* route.h: Lab 11, routing algorithms: shortest paths by Dijkstra's algorithm (link state, as OSPF), and distance
 * vectors by rounds of Bellman-Ford (as RIP), with a link that fails, counting to infinity, and poisoned reverse. */
#ifndef ROUTE_H
#define ROUTE_H

enum { MAXN = 64, NAMELEN = 16, INF = 16 };    /* INF: RIP's infinity, 16 hops; here also for costs */

struct graph {
    int n;
    char name[MAXN][NAMELEN];
    int cost[MAXN][MAXN];               /* the cost of the link from i to j; 0 if there is none (and i == j) */
};

struct dv {                             /* the state of every router in a distance-vector protocol */
    int dist[MAXN][MAXN];               /* dist[i][d]: router i's distance to d (INF: unreachable) */
    int via[MAXN][MAXN];                /* via[i][d]: the neighbour i sends to for d (-1: none) */
};

/* 11.1 Dijkstra's algorithm from src: dist[v], the cost of the shortest path (-1 if v cannot be reached), and
 * prev[v], the router before v on that path (-1 for src and the unreachable). Routers are settled in order of
 * distance, the lower number first on a tie; of two equal paths, the one found first is kept. */
void spf(const struct graph *g, int src, int *dist, int *prev);
/* 11.2 The first hop from src to each destination, from prev: hop[d] (src itself for d == src; -1 if none) */
void first_hops(const struct graph *g, int src, const int *prev, int *hop);
/* 11.3 Every router starts knowing only itself (distance 0) and its links */
void dv_init(const struct graph *g, struct dv *s);
/* 11.3 One round: every router hears the vectors its neighbours had at the start of the round, and takes for each
 * destination the best neighbour (cost of the link + that neighbour's distance, at most INF), keeping its current
 * neighbour on a tie. With poison, a router tells a neighbour INF for every destination it reaches through that
 * neighbour (poisoned reverse). Returns how many entries changed. */
int dv_round(const struct graph *g, struct dv *s, int poison);

struct lsa {                            /* a link-state advertisement: a router's own links, as OSPF floods them */
    int origin;                         /* the router that made it */
    unsigned seq;                       /* larger is newer */
    int n, nbr[MAXN], cost[MAXN];       /* its n links: to nbr[k], at cost[k] */
};
struct lsdb {                           /* a router's link-state database: the newest LSA of every router */
    int have[MAXN];
    struct lsa lsa[MAXN];
};

/* 11.4 A router receives l: if the database has nothing from l's origin, or something older, it keeps l and
 * returns 1 (l is to be sent on to every other neighbour); if it is a copy or older, it returns 0 */
int lsdb_receive(struct lsdb *db, const struct lsa *l);
/* 11.4 The graph the database describes (with the names of names): a link counts only if the LSAs of both of its
 * ends report it (the two-way check), with the cost its first end gives */
void lsdb_graph(const struct lsdb *db, const struct graph *names, struct graph *out);

/* given (route_util.c) */
void lsa_make(const struct graph *g, int r, unsigned seq, struct lsa *l);  /* router r's LSA, from the graph */
int graph_load(const char *path, struct graph *g);    /* 0, or -1 */
int graph_find(const struct graph *g, const char *name);
#endif
