/* bench_sched.c: interval scheduling measured (Session 21): the meetings of data/meetings.txt scheduled by earliest
 * finish and by three other greedy rules; how often each rule falls short on small random sets of requests; and the
 * time of schedule on n random requests. */
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "rng.h"
#include "sched.h"

enum { EARLIEST_START, SHORTEST, FEWEST_CONFLICTS, RULES };
static const char *rule_name[RULES] = {"earliest start", "shortest", "fewest conflicts"};

static int overlaps(Request a, Request b) {
    return a.start < b.end && b.start < a.end;
}

/* Another greedy rule: take the request left with the smallest key (ties: the smaller id), drop it and every
 * request that overlaps it, and repeat. Returns how many requests it takes; n <= 64. */
static size_t by_rule(const Request *r, size_t n, int rule) {
    char left[64];
    size_t taken = 0, nleft = n;
    for (size_t i = 0; i < n; i++)
        left[i] = 1;
    while (nleft > 0) {
        long best = 0;
        size_t g = n;
        for (size_t i = 0; i < n; i++) {
            if (!left[i])
                continue;
            long key = rule == EARLIEST_START ? r[i].start : rule == SHORTEST ? r[i].end - r[i].start : 0;
            if (rule == FEWEST_CONFLICTS)
                for (size_t j = 0; j < n; j++)
                    key += left[j] && j != i && overlaps(r[i], r[j]);
            if (g == n || key < best || (key == best && r[i].id < r[g].id)) {
                best = key;
                g = i;
            }
        }
        taken++;
        for (size_t i = 0; i < n; i++)
            if (left[i] && overlaps(r[i], r[g])) {     /* r[g] overlaps itself */
                left[i] = 0;
                nleft--;
            }
    }
    return taken;
}

static void clock_time(int minutes, char *s) {   /* minutes from 8:00 as a time of day */
    sprintf(s, "%2d:%02d", 8 + minutes / 60, minutes % 60);
}

typedef struct {
    Request *r, *c;
    size_t n;
    int *out;
    size_t k;
} Job;

static void run_schedule(void *p) {
    Job *j = p;
    memcpy(j->c, j->r, j->n * sizeof *j->c);
    j->k = schedule(j->c, j->n, j->out);
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    Request probe[3] = {{0, 10, 0}, {2, 4, 1}, {5, 7, 2}};
    int pout[3];
    if (schedule(probe, 3, pout) != 2) {
        printf("schedule does not take the two short requests inside a long one: write step 21.1 first\n");
        return 1;
    }

    Request m[64], c[64];
    int out[64];
    size_t n = 0;
    FILE *f = fopen("../data/meetings.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/meetings.txt\n");
        return 1;
    }
    while (n < 64 && fscanf(f, " m%d %d %d", &m[n].id, &m[n].start, &m[n].end) == 3)
        n++;
    fclose(f);
    memcpy(c, m, n * sizeof *c);
    size_t k = schedule(c, n, out);
    printf("../data/meetings.txt: %zu requests for one room; earliest finish takes %zu:\n", n, k);
    for (size_t i = 0; i < k; i++) {
        char s[16], e[16];
        Request q = m[out[i]];                          /* the ids are 0 .. n-1, so m[id] is the request */
        clock_time(q.start, s);
        clock_time(q.end, e);
        printf("  m%02d %s-%s%s", q.id, s, e, i % 4 == 3 || i == k - 1 ? "\n" : "");
    }
    printf("the other rules take:");
    for (int rule = 0; rule < RULES; rule++)
        printf(" %s %zu%s", rule_name[rule], by_rule(m, n, rule), rule < RULES - 1 ? "," : "\n");

    printf("\n1000 random sets of 1 to 12 requests (seed 83): how often each rule takes fewer than\n"
           "the search of every subset, and by how many at most\n");
    rng_seed(83);
    int short_by[RULES] = {0}, worst[RULES] = {0}, ef_short = 0;
    for (int t = 0; t < 1000; t++) {
        n = 1 + rng_below(12);
        for (size_t i = 0; i < n; i++) {
            int st = (int)rng_below(30);
            m[i] = (Request){st, st + 1 + (int)rng_below(10), (int)i};
        }
        size_t best = schedule_brute(m, n);
        memcpy(c, m, n * sizeof *c);
        ef_short += schedule(c, n, out) != best;
        for (int rule = 0; rule < RULES; rule++) {
            int d = (int)(best - by_rule(m, n, rule));
            short_by[rule] += d > 0;
            worst[rule] = d > worst[rule] ? d : worst[rule];
        }
    }
    printf("  %-17s %4d times\n", "earliest finish", ef_short);
    for (int rule = 0; rule < RULES; rule++)
        printf("  %-17s %4d times, by at most %d\n", rule_name[rule], short_by[rule], worst[rule]);
    Request fig[11] = {{0, 2, 0}, {3, 5, 1}, {6, 8, 2}, {9, 11, 3}, {4, 7, 4}, {1, 4, 5}, {1, 4, 6}, {1, 4, 7},
                       {7, 10, 8}, {7, 10, 9}, {7, 10, 10}};
    memcpy(c, fig, sizeof fig);
    printf("the instance of figure (c) of Lecture 31: fewest conflicts takes %zu, earliest finish %zu\n",
           by_rule(fig, 11, FEWEST_CONFLICTS), schedule(c, 11, out));

    printf("\nschedule on n random requests (seed 84): start below 10n, length 1 to 100;\n"
           "median of 5 runs, with the copy of the input\n");
    printf("%9s %9s %10s %11s\n", "n", "taken", "ms", "ns/request");
    size_t N = 1000000;
    Job j = {cmalloc(N * sizeof(Request)), cmalloc(N * sizeof(Request)), 0, cmalloc(N * sizeof(int)), 0};
    if (j.r == NULL || j.c == NULL || j.out == NULL) {
        printf("out of memory\n");
        return 1;
    }
    rng_seed(84);
    for (n = 1000; n <= N; n *= 10) {
        for (size_t i = 0; i < n; i++) {
            int st = (int)rng_below(10 * n);
            j.r[i] = (Request){st, st + 1 + (int)rng_below(100), (int)i};
        }
        j.n = n;
        double t = best_of(5, run_schedule, &j);
        printf("%9zu %9zu %10.3f %11.1f\n", n, j.k, 1e3 * t, 1e9 * t / (double)n);
    }
    cfree(j.out);
    cfree(j.c);
    cfree(j.r);
    printf("\n");
    return 0;
}
