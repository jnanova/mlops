/* knap.h: the 0/1 knapsack (Session 22). There are n items, 0..n-1; item i has the
 * weight wt[i] >= 1 and the value v[i] >= 0, and is taken whole or not at all. The
 * knapsack holds a total weight of at most W. */
#ifndef KNAP_H
#define KNAP_H

/* The table of Lecture 35, with (n + 1) rows of W + 1 entries: K[i * (W + 1) + w] is the
 * largest value of a set of the first i items (items 0..i-1) of weight at most w. */
void knap_table(const int *wt, const int *v, int n, int W, long long *K);

/* The items of a best set, read back from the table: writes them into out in
 * decreasing order of index and returns how many. */
int knap_items(const long long *K, const int *wt, int n, int W, int *out);

/* The best value alone, in one row of W + 1 entries; -1 if memory runs out. */
long long knap_value(const int *wt, const int *v, int n, int W);

/* The best value by trying all 2^n sets of items (n <= 30), as a check. */
long long knap_brute(const int *wt, const int *v, int n, int W);
#endif
