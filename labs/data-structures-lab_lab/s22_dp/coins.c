/* coins.c: making change with the fewest coins, three ways (Session 22). */
#include "coins.h"

int coins_naive(const int *d, int k, int a, long long *calls) {
    (*calls)++;
    if (a == 0)
        return 0;
    int best = COIN_INF;
    /* TODO 22.1: For each coin d[j] <= a: solve a - d[j] by a recursive call; if it can be paid, one more coin may beat best */
    (void)d; (void)k;
    return best;
}

int coins_memo(const int *d, int k, int a, int *memo, long long *calls) {
    (*calls)++;
    /* TODO 22.2: If memo[a] is known, return it; else solve a as coins_naive does, with memoised calls, and store the answer in memo[a] */
    (void)d; (void)k; (void)a; (void)memo;
    return COIN_INF;
}

void coins_table(const int *d, int k, int A, int *C, int *last) {
    C[0] = 0;
    last[0] = 0;
    /* TODO 22.3: For x = 1..A in increasing order: C[x] = 1 + the least C[x - d[j]] over the coins that fit and can be paid; last[x] = that coin */
    (void)d; (void)k; (void)A;
}

int coins_trace(const int *last, int a, int *out) {
    int n = 0;
    while (a > 0) {                     /* the last coin, then a best payment of the rest */
        if (last[a] < 1 || last[a] > a)
            return -1;                  /* a cannot be paid */
        out[n++] = last[a];
        a -= last[a];
    }
    return n;
}

int coins_greedy(const int *d, int k, int a) {
    int n = 0;
    for (int j = k - 1; j >= 0; j--)
        while (d[j] <= a) {
            a -= d[j];
            n++;
        }
    return a == 0 ? n : COIN_INF;
}
