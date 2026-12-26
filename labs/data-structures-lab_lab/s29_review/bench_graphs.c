/* bench_graphs.c: the two graph tasks of Session 29 used and measured: the critical path of the training pipeline
 * of data/pipeline.txt, which says how long the whole pipeline takes with as many machines as needed; and the
 * widest path from a depot on road grids whose roads carry loads of 5 to 40 tonnes, which says the heaviest lorry
 * that can reach each junction. */
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "rng.h"
#include "graphs.h"

/* ---- the critical path ---- */
#define TMAX 64
static char NAME[TMAX][24];
static int NT;

static int task_id(const char *s) {        /* the number of a task's name, added if new; -1 if too many */
    for (int i = 0; i < NT; i++)
        if (strcmp(NAME[i], s) == 0)
            return i;
    if (NT == TMAX)
        return -1;
    snprintf(NAME[NT], sizeof NAME[NT], "%s", s);
    return NT++;
}

static void bench_plan(void) {
    int pu[] = {0}, pv[] = {1}, pd[] = {2, 3}, pp[2];
    long long pf[2];
    RGraph g;
    rg_build(&g, 2, 1, pu, pv, NULL, 0);
    long long r = critical_path(&g, pd, pf, pp);
    rg_free(&g);
    if (r != 5 || pp[1] != 0) {
        printf("critical_path (step 29.3) is not written yet\n");
        return;
    }
    FILE *f = fopen("../data/pipeline.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/pipeline.txt\n");
        return;
    }
    static int eu[4 * TMAX], ev[4 * TMAX], dur[TMAX], prev[TMAX], chain[TMAX];
    static long long finish[TMAX];
    char line[512];
    int m = 0;
    long long work = 0;
    while (fgets(line, sizeof line, f) != NULL) {   /* task minutes dependency ... */
        char *tok = strtok(line, " \n");
        if (tok == NULL)
            continue;
        int t = task_id(tok);
        tok = strtok(NULL, " \n");
        if (t < 0 || tok == NULL)
            break;
        dur[t] = 0;
        sscanf(tok, "%d", &dur[t]);
        work += dur[t];
        while ((tok = strtok(NULL, " \n")) != NULL && m < 4 * TMAX) {
            eu[m] = task_id(tok);                   /* the dependency must end first */
            ev[m++] = t;
        }
    }
    fclose(f);
    rg_build(&g, (size_t)NT, (size_t)m, eu, ev, NULL, 0);
    long long end = critical_path(&g, dur, finish, prev);
    rg_free(&g);
    printf("../data/pipeline.txt: %d tasks, %d dependencies, %lld minutes of work in all\n", NT, m, work);
    if (end < 0) {
        printf("the plan has a cycle: it can never finish\n");
        return;
    }
    int last = 0, k = 0;
    for (int t = 0; t < NT; t++)
        if (finish[t] > finish[last])
            last = t;
    for (int t = last; t >= 0; t = prev[t])
        chain[k++] = t;
    printf("with as many machines as needed it ends after %lld minutes (%.1f hours), %.1f times\n"
           "faster than one machine; the critical path, %d tasks (ending at minute):\n", end, end / 60.0,
           (double)work / (double)end, k);
    for (int i = k - 1, col = 0; i >= 0; i--) {
        char item[48];
        int len = snprintf(item, sizeof item, "%s (%lld)%s", NAME[chain[i]], finish[chain[i]], i ? " ->" : "");
        if (col + len + 1 > 82) {
            printf("\n");
            col = 0;
        }
        printf("%s%s", col ? " " : "  ", item);
        col += len + (col ? 1 : 2);
    }
    printf("\n");
}

/* ---- the widest path ---- */
static RGraph G;
static long long *WIDTH;
static int *PARENT;

static int S;

static void run_widest(void *a) {
    (void)a;
    widest(&G, S, WIDTH, PARENT);
}

/* a side x side grid of junctions, each road carrying 5 to 40 tonnes: the same random numbers, in the same order, as
 * road_grid in bench_graphs.py */
static void road_grid(int sd) {
    size_t n = (size_t)sd * (size_t)sd, m = 0;
    int *eu = cmalloc(2 * n * sizeof *eu), *ev = cmalloc(2 * n * sizeof *ev), *ew = cmalloc(2 * n * sizeof *ew);
    rng_seed(296);
    for (int y = 0; y < sd; y++)
        for (int x = 0; x < sd; x++) {
            int u = y * sd + x;
            if (x + 1 < sd) {
                eu[m] = u;
                ev[m] = u + 1;
                ew[m++] = 5 + (int)rng_below(36);
            }
            if (y + 1 < sd) {
                eu[m] = u;
                ev[m] = u + sd;
                ew[m++] = 5 + (int)rng_below(36);
            }
        }
    rg_build(&G, n, m, eu, ev, ew, 1);
    cfree(eu);
    cfree(ev);
    cfree(ew);
}

static void bench_widest(void) {
    int pu[] = {0, 1, 0}, pv[] = {1, 2, 2}, pw[] = {5, 7, 3}, pp[3];
    long long pwid[3];
    RGraph g;
    rg_build(&g, 3, 3, pu, pv, pw, 1);
    long r = widest(&g, 0, pwid, pp);
    rg_free(&g);
    if (r != 3 || pwid[2] != 5 || pp[2] != 1) {
        printf("widest (step 29.4) is not written yet\n");
        return;
    }
    printf("\nwidest from a depot at the centre of side x side road grids of 5 to 40 tonnes a road;\n"
           "times: median of 3 runs; the share of the junctions that a lorry of each load can reach\n");
    printf("%5s %9s %9s %9s %9s %9s\n", "side", "junctions", "ms", ">= 15 t", ">= 20 t", ">= 26 t");
    for (int sd = 100; sd <= 800; sd *= 2) {
        road_grid(sd);
        size_t n = G.n;
        S = sd / 2 * sd + sd / 2;
        WIDTH = cmalloc(n * sizeof *WIDTH);
        PARENT = cmalloc(n * sizeof *PARENT);
        double t = best_of(3, run_widest, NULL);
        run_widest(NULL);
        static const int load[] = {15, 20, 26};
        size_t reach[3] = {0, 0, 0};
        for (size_t v = 0; v < n; v++)
            for (int j = 0; j < 3; j++)
                reach[j] += WIDTH[v] >= load[j];
        printf("%5d %9zu %9.1f %8.1f%% %8.1f%% %8.1f%%\n", sd, n, 1e3 * t, 100.0 * reach[0] / n,
               100.0 * reach[1] / n, 100.0 * reach[2] / n);
        cfree(WIDTH);
        cfree(PARENT);
        rg_free(&G);
    }
}

int main(void) {
    bench_plan();
    bench_widest();
    return 0;
}
