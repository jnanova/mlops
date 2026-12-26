/* prof_mst.c: a program to profile (Session 28): Kruskal's and Prim's algorithms, once each, on a road grid of
 * 300 x 300 junctions with roads of 1 to 99 metres, made as in bench_mst.c. ./prof_mst qsort runs kruskal of Session
 * 27, which sorts the roads with qsort; ./prof_mst counting runs kruskal_counting, which sorts them with the counting
 * sort of Session 18. Both then run prim of Session 27. */
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "rng.h"
#include "graph.h"
#include "mst.h"
#include "fast.h"

#define SIDE 300

/* a step not written yet stops the program: the triangle 0 - 1 - 2 with weights 1, 2, 3 */
static int probe(int counting) {
    int eu[] = {0, 1, 0}, ev[] = {1, 2, 2}, ew[] = {1, 2, 3}, tree[3], parent[3], key[3];
    long long total = 0;
    const char *step = NULL;
    Graph g;
    if (graph_build(&g, 3, 3, eu, ev, ew, 1) != 0 || g.off[3] != 6)
        step = "graph_build (step 25.1)";
    else if (!counting && (kruskal(3, 3, eu, ev, ew, 1, tree, &total) != 2 || total != 3))
        step = "kruskal (step 27.1)";
    else if (counting && (kruskal_counting(3, 3, eu, ev, ew, 3, tree, &total) != 2 || total != 3))
        step = "kruskal_counting (step 28.1)";
    else if (prim(&g, 0, parent, key, &total) != 3 || total != 3)
        step = "prim (step 27.2)";
    graph_free(&g);
    if (step != NULL)
        printf("prof_mst: %s is not written yet\n", step);
    return step == NULL;
}

int main(int argc, char **argv) {
    int counting = argc > 1 && strcmp(argv[1], "counting") == 0;
    if (!probe(counting))
        return 1;
    size_t n = (size_t)SIDE * SIDE, m = 0;
    int *eu = cmalloc(2 * n * sizeof *eu), *ev = cmalloc(2 * n * sizeof *ev), *ew = cmalloc(2 * n * sizeof *ew);
    int *tree = cmalloc(n * sizeof *tree), *parent = cmalloc(n * sizeof *parent), *key = cmalloc(n * sizeof *key);
    rng_seed(277);
    for (int y = 0; y < SIDE; y++)
        for (int x = 0; x < SIDE; x++) {
            int u = y * SIDE + x;
            if (x + 1 < SIDE) {
                eu[m] = u;
                ev[m] = u + 1;
                ew[m++] = 1 + (int)rng_below(99);
            }
            if (y + 1 < SIDE) {
                eu[m] = u;
                ev[m] = u + SIDE;
                ew[m++] = 1 + (int)rng_below(99);
            }
        }
    long long kt = 0, pt = 0;
    long kept = counting ? kruskal_counting(n, m, eu, ev, ew, 99, tree, &kt) : kruskal(n, m, eu, ev, ew, 1, tree, &kt);
    Graph g;
    graph_build(&g, n, m, eu, ev, ew, 1);
    long joined = prim(&g, 0, parent, key, &pt);
    printf("%d x %d grid, %zu roads; Kruskal (%s): %ld roads, %lld metres;\n"
           "Prim: %ld junctions, %lld metres\n", SIDE, SIDE, m, counting ? "counting sort" : "qsort", kept, kt, joined,
           pt);
    graph_free(&g);
    cfree(eu);
    cfree(ev);
    cfree(ew);
    cfree(tree);
    cfree(parent);
    cfree(key);
    return 0;
}
