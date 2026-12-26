/* bench_coins.c: making change measured (Session 22): the calls of the plain recursion against the memo and the
 * table; greedy against the table for five coin systems; and the table of the coins of India for large amounts. */
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "coins.h"

typedef struct {
    const int *d;
    int k, A, *C, *last;
} Job;

static void run_table(void *p) {
    Job *j = p;
    coins_table(j->d, j->k, j->A, j->C, j->last);
}

static void print_coins(const int *c, int m) {
    for (int i = 0; i < m; i++)
        printf("%s%d", i ? " + " : "", c[i]);
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    int d[] = {1, 3, 4}, memo[64], C0[64], L0[64];
    long long calls = 0;
    if (coins_naive(d, 3, 6, &calls) != 2) {
        printf("coins_naive does not pay 6 with two coins of 3: write step 22.1 first\n");
        return 1;
    }
    for (int x = 0; x <= 6; x++)
        memo[x] = -1;
    coins_table(d, 3, 6, C0, L0);
    if (coins_memo(d, 3, 6, memo, &calls) != 2 || C0[6] != 2 || L0[6] != 3) {
        printf("coins_memo or coins_table does not pay 6 with 3 + 3: write steps 22.2 and 22.3 first\n");
        return 1;
    }

    printf("the fewest coins of 1, 3 and 4 for the amount a: the calls of the plain recursion\n"
           "(ratio: to the row before), of the memoised one, and the coins tried by the table\n");
    printf("%4s %7s %13s %7s %10s %11s %12s\n", "a", "fewest", "naive calls", "ratio", "naive ms", "memo calls",
           "table tries");
    long long prev = 0;
    for (int a = 10; a <= 40; a += 5) {
        calls = 0;
        double t0 = now();
        int best = coins_naive(d, 3, a, &calls);
        double tn = now() - t0;
        long long mc = 0;
        for (int x = 0; x <= a; x++)
            memo[x] = -1;
        coins_memo(d, 3, a, memo, &mc);
        long long tries = 0;                    /* the coins that fit each amount 1..a */
        for (int x = 1; x <= a; x++)
            for (int j = 0; j < 3 && d[j] <= x; j++)
                tries++;
        char ratio[16] = "-";
        if (prev)
            sprintf(ratio, "%.2f", (double)calls / (double)prev);
        printf("%4d %7d %13lld %7s %10.2f %11lld %12lld\n", a, best, calls, ratio, 1e3 * tn, mc, tries);
        prev = calls;
    }

    printf("\ngreedy (the largest coin that fits) against the table, for every amount below the\n"
           "sum of the two largest coins, which is enough to know (Kozen and Zaks, Lecture 31)\n");
    static const int sys[5][9] = {{1, 2, 5, 10, 20, 50, 100, 200, 500}, {1, 5, 10, 25}, {1, 3, 4},
                                  {1, 3, 6, 12, 24, 30}, {1, 7, 10}};
    static const int ks[5] = {9, 4, 3, 6, 3};
    static const char *names[5] = {"India", "USA", "1 3 4", "Britain to 1971", "1 7 10"};
    int C[1001], last[1001], out[64];
    for (int s = 0; s < 5; s++) {
        int k = ks[s], bound = sys[s][k - 1] + sys[s][k - 2], worse = 0, first = 0;
        coins_table(sys[s], k, bound, C, last);
        for (int a = 1; a < bound; a++)
            if (coins_greedy(sys[s], k, a) > C[a]) {
                worse++;
                if (!first)
                    first = a;
            }
        printf("%-15s below %3d: greedy worse for %3d", names[s], bound, worse);
        if (first) {
            int m = coins_trace(last, first, out);
            printf(", first %d = ", first);
            print_coins(out, m);
            printf(" (greedy %d coins)", coins_greedy(sys[s], k, first));
        }
        printf("\n");
    }
    coins_table(sys[0], 9, 1000, C, last);
    int m = coins_trace(last, 289, out);
    printf("India, 289 = ");
    print_coins(out, m);
    printf(" (%d coins, read back from last)\n", m);

    printf("\nthe table of the coins of India for all amounts up to A; median of 5 runs\n");
    printf("%9s %10s %12s %10s\n", "A", "C[A]", "ms", "ns/amount");
    int N = 1000000;
    Job j = {sys[0], 9, 0, cmalloc(((size_t)N + 1) * sizeof(int)), cmalloc(((size_t)N + 1) * sizeof(int))};
    if (j.C == NULL || j.last == NULL) {
        printf("out of memory\n");
        return 1;
    }
    for (int A = 1000; A <= N; A *= 10) {
        j.A = A;
        double t = best_of(5, run_table, &j);
        printf("%9d %10d %12.3f %10.2f\n", A, j.C[A], 1e3 * t, 1e9 * t / A);
    }
    cfree(j.last);
    cfree(j.C);
    printf("\n");
    return 0;
}
