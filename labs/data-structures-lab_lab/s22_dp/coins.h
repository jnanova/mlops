/* coins.h: making change with the fewest coins (Session 22). The coins d[0..k-1] are
 * distinct values of at least 1, in increasing order, and each may be used any number of
 * times. A coin system such as 1, 3, 4 need not contain every amount: with 5 and 10
 * alone, 3 cannot be paid. */
#ifndef COINS_H
#define COINS_H
#include <limits.h>

#define COIN_INF INT_MAX        /* "cannot be paid" */

/* The fewest coins that pay a, by the recursion of Lecture 35 run as it stands: try
 * each coin as the last one paid. Adds 1 to *calls for every call. Exponential time. */
int coins_naive(const int *d, int k, int a, long long *calls);

/* The same with a memo: memo[0..a] must hold -1 ("not solved yet") at the first call;
 * each amount is then solved once. Adds 1 to *calls for every call. */
int coins_memo(const int *d, int k, int a, int *memo, long long *calls);

/* Bottom up: C[x] = the fewest coins for each amount x = 0..A (COIN_INF if none), and
 * last[x] = the last coin of a best payment of x (0 for x = 0 or if x cannot be paid). */
void coins_table(const int *d, int k, int A, int *C, int *last);

/* The coins of a best payment of a, read back from last into out; returns how many,
 * or -1 if a cannot be paid. */
int coins_trace(const int *last, int a, int *out);

/* The greedy rule: the largest coin that fits, again and again. Returns the number of
 * coins, or COIN_INF if it gets stuck. */
int coins_greedy(const int *d, int k, int a);
#endif
