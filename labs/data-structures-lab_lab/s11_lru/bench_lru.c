/* bench_lru.c: the hit rate of an LRU cache against its capacity, for the 50000 requests of data/requests.txt
 * (5000 keys, a few of them very popular), and the time per request (Session 11). */
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "lru.h"

#define N 50000
static char req[N][LRU_KEY];

typedef struct { size_t cap; Lru c; } Job;

static void run(void *arg) {
    Job *j = arg;
    lru_free(&j->c);
    lru_init(&j->c, j->cap);
    for (int i = 0; i < N; i++)
        lru_access(&j->c, req[i]);
}

int main(void) {
    FILE *f = fopen("../data/requests.txt", "r");
    int n = 0;
    while (f && n < N && fscanf(f, "%15s", req[n]) == 1)
        n++;
    if (f) fclose(f);
    printf("%d requests\n%9s %10s %12s\n", n, "capacity", "hit rate", "ns/request");
    size_t caps[] = {10, 50, 100, 500, 1000, 2000, 5000};
    for (int k = 0; k < 7; k++) {
        Job j = {caps[k], {0}};
        lru_init(&j.c, j.cap);
        double t = best_of(5, run, &j);
        printf("%9zu %9.1f%% %12.1f\n", j.cap, 100.0 * (double)j.c.hits / n, 1e9 * t / n);
        lru_free(&j.c);
    }
    return 0;
}
