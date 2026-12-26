/* mom.c: the median of medians (Session 19, an extension). */
#include "mom.h"

static void swap(int *a, size_t i, size_t j) {
    int t = a[i];
    a[i] = a[j];
    a[j] = t;
}

/* Insertion sort of a[lo..hi-1] (Session 2): at most 10 comparisons for five keys. */
static void isort(int *a, size_t lo, size_t hi, long long *compares) {
    for (size_t i = lo + 1; i < hi; i++) {
        int v = a[i];
        size_t j = i;
        while (j > lo) {
            (*compares)++;
            if (a[j - 1] <= v)
                break;
            a[j] = a[j - 1];
            j--;
        }
        a[j] = v;
    }
}

/* Three-way partition of a[lo..hi-1] around the value x, as partition3 of Session 17: a[lo..*lt-1] < x,
 * a[*lt..*gt-1] = x and a[*gt..hi-1] > x. */
static void partition3(int *a, size_t lo, size_t hi, int x, size_t *lt, size_t *gt, long long *compares) {
    size_t l = lo, i = lo, g = hi;
    while (i < g) {
        (*compares)++;
        if (a[i] < x) {
            swap(a, l++, i++);
        } else {
            (*compares)++;
            if (a[i] > x)
                swap(a, i, --g);
            else
                i++;
        }
    }
    *lt = l;
    *gt = g;
}

/* Sorts each group of five keys of a[lo..hi-1] (the last group may be shorter) and moves the median of each group
 * to the front: the medians end up in a[lo..lo+m-1]. Returns m, the number of groups. */
static size_t medians_to_front(int *a, size_t lo, size_t hi, long long *compares) {
    size_t m = 0;
    /* TODO 19.7: For each group of five keys from lo on (the last may be shorter): sort it with isort, and swap its median to a[lo + m] */
    (void)a; (void)lo; (void)hi; (void)compares; (void)isort;
    return m;
}

int mom_select(int *a, size_t lo, size_t hi, size_t k, long long *compares) {
    /* TODO 19.8: Five keys or fewer: sort them. Else: medians to the front, x = their median by recursion, partition3 around x, and go on in the part that holds k */
    (void)lo; (void)hi; (void)compares; (void)medians_to_front; (void)partition3;
    return a[k];
}
