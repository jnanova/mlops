/* test_coins.c: tests of coins.c (Session 22). The random tests use the same seeds as test_coins.py and must find
 * the same totals. */
#include <stdio.h>
#include <stdlib.h>
#include "coins.h"
#include "labtest.h"
#include "rng.h"

static int cmp_int(const void *x, const void *y) {
    return (*(const int *)x > *(const int *)y) - (*(const int *)x < *(const int *)y);
}

int main(void) {
    int C[1001], last[1001], memo[1001], out[1001];
    long long calls;

    /* the coins 1, 3, 4 of Lecture 35: the fewest coins for 0..12, and 6 = 3 + 3, where greedy pays 4 + 1 + 1 */
    int d[] = {1, 3, 4}, want[] = {0, 1, 2, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3};
    coins_table(d, 3, 12, C, last);
    int bad = 0;
    for (int x = 0; x <= 12; x++)
        bad += C[x] != want[x];
    CHECK_INT(bad, 0);
    CHECK_INT(coins_trace(last, 6, out), 2);
    CHECK(out[0] == 3 && out[1] == 3);
    CHECK_INT(coins_greedy(d, 3, 6), 3);
    calls = 0;
    CHECK_INT(coins_naive(d, 3, 6, &calls), 2);
    CHECK_INT(calls, 24);
    calls = 0;
    for (int x = 0; x <= 12; x++)
        memo[x] = -1;
    CHECK_INT(coins_memo(d, 3, 12, memo, &calls), 3);
    CHECK_INT(calls, 32);

    /* the coins and notes of India: 289 takes seven pieces, 200 + 50 + 20 + 10 + 5 + 2 + 2 */
    int in[] = {1, 2, 5, 10, 20, 50, 100, 200, 500};
    coins_table(in, 9, 1000, C, last);
    int n = coins_trace(last, 289, out);
    if (n > 0)
        qsort(out, (size_t)n, sizeof out[0], cmp_int);
    CHECK_INT(n, 7);
    CHECK(out[0] == 2 && out[1] == 2 && out[2] == 5 && out[3] == 10 && out[4] == 20 && out[5] == 50 &&
          out[6] == 200);
    CHECK_INT(C[1000], 2);

    /* amounts that cannot be paid with 5 and 10; the amount 0 */
    int f[] = {5, 10};
    coins_table(f, 2, 23, C, last);
    CHECK_INT(C[3], COIN_INF);
    CHECK_INT(coins_trace(last, 23, out), -1);
    CHECK_INT(C[20], 2);
    calls = 0;
    CHECK_INT(coins_naive(f, 2, 7, &calls), COIN_INF);
    CHECK_INT(coins_trace(last, 0, out), 0);

    /* 100 random coin systems (seed 85) of 1 to 5 coins up to 30: for every amount up to 25 the three methods agree,
       and every payment traced back pays the amount with that many coins */
    rng_seed(85);
    long long total = 0, tcalls = 0;
    bad = 0;
    for (int t = 0; t < 100; t++) {
        int k = 1 + (int)rng_below(5), c[5];
        for (int j = 0; j < k; j++) {
            int x, dup;
            do {                                /* distinct values */
                x = 1 + (int)rng_below(30);
                dup = 0;
                for (int i = 0; i < j; i++)
                    dup |= c[i] == x;
            } while (dup);
            c[j] = x;
        }
        qsort(c, (size_t)k, sizeof c[0], cmp_int);
        coins_table(c, k, 25, C, last);
        for (int x = 0; x <= 25; x++)
            memo[x] = -1;
        for (int x = 0; x <= 25; x++) {
            long long cn = 0;
            int a = coins_naive(c, k, x, &cn), b = coins_memo(c, k, x, memo, &tcalls);
            tcalls += cn;
            if (a != C[x] || b != C[x])
                bad++;
            int m = coins_trace(last, x, out), sum = 0;
            for (int i = 0; i < m; i++)
                sum += out[i];
            if (C[x] == COIN_INF ? m != -1 : (m != C[x] || sum != x))
                bad++;
            total += C[x] == COIN_INF ? 100 : C[x];
        }
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 159152);
    CHECK_INT(tcalls, 102831);
    return report("test_coins");
}
