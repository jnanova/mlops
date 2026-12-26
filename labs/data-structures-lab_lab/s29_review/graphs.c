/* graphs.c: two more graph tasks of Session 29: the critical path of a plan of tasks by Kahn's algorithm, and the
 * widest path by a version of Dijkstra's algorithm. */
#include "bench.h"
#include "graphs.h"

long long critical_path(const RGraph *g, const int *dur, long long *finish, int *prev) {
    size_t n = g->n;
    int *indeg = ccalloc(n > 0 ? n : 1, sizeof *indeg), *q = cmalloc((n > 0 ? n : 1) * sizeof *q);
    if (indeg == NULL || q == NULL) {
        cfree(indeg);
        cfree(q);
        return -2;
    }
    for (size_t p = 0; p < g->m; p++)
        indeg[g->adj[p]]++;
    size_t head = 0, tail = 0;
    for (size_t v = 0; v < n; v++) {
        finish[v] = dur[v];                     /* a task with no predecessor ends after its own time */
        prev[v] = -1;
        if (indeg[v] == 0)
            q[tail++] = (int)v;
    }
    long long end = 0;
    /* TODO 29.3: Kahn's loop: take u from the queue, keep the largest finish in end; for each edge u -> v, raise finish[v] to finish[u] + dur[v] if that is larger (prev[v] = u), lower indeg[v], and put v in the queue when it reaches 0 */
    (void)end;
    cfree(indeg);
    cfree(q);
    return head == n ? end : -1;                /* a task never taken lies on a cycle, or waits for one */
}

long widest(const RGraph *g, int s, long long *width, int *parent) {
    for (size_t v = 0; v < g->n; v++) {
        width[v] = 0;                           /* 0: not reached */
        parent[v] = -1;
    }
    width[s] = WIDE_INF;
    PQ q;
    pq_init(&q);
    int ok = pq_push(&q, -WIDE_INF, s) == 0;
    long reached = 0;
    /* TODO 29.4: Pop the widest item (-pri, u); pass it over if -pri < width[u]; else count u, and for each edge u - v of capacity c, if the smaller of width[u] and c beats width[v], set width[v] and parent[v] and push (-width[v], v) */
    (void)ok;
    pq_free(&q);
    return ok ? reached : -1;
}
