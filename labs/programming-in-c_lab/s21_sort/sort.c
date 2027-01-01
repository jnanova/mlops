/* sort.c: two simple ways to sort, and how many comparisons they need. */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

long long comparisons = 0;          /* counts the comparisons of two elements */

/* true if a[0] <= a[1] <= ... <= a[n - 1]. */
bool is_sorted(const int a[], int n)
{
    /* TODO 21.3: compare every element with the next one */
    return n < 0 && a[0] < 0;
}

/* Selection sort: puts the smallest element first, then the smallest of the rest second, and so on. */
void selection_sort(int a[], int n)
{
    /* TODO 21.4: for every place i find the smallest of a[i] to a[n - 1], and exchange it with a[i] */
    (void)a; (void)n;
}

/* Insertion sort: puts one element after the other into the sorted part in front of it. */
void insertion_sort(int a[], int n)
{
    /* TODO 21.5: move the larger elements one place to the right, and put x into the gap */
    (void)a; (void)n;
}

/* Fills a with pseudorandom numbers from 0 to 9999. */
void fill_random(int a[], int n, uint32_t seed)
{
    for (int i = 0; i < n; i++) {
        seed = seed * 1664525u + 1013904223u;
        a[i] = (seed >> 16) % 10000;
    }
}

int main(void)
{
    enum { N = 2000 };
    int a[N];

    printf("%d numbers          selection   insertion\n", N);
    for (int order = 0; order < 2; order++) {
        long long c[2];
        for (int method = 0; method < 2; method++) {
            fill_random(a, N, 1);
            if (order == 1) {
                insertion_sort(a, N);       /* now the array is sorted before the count begins */
            }
            comparisons = 0;
            if (method == 0) {
                selection_sort(a, N);
            } else {
                insertion_sort(a, N);
            }
            c[method] = comparisons;
        }
        printf("%-20s %10lld  %10lld\n", order == 0 ? "in random order" : "already sorted", c[0], c[1]);
    }
    printf("Sorted at the end: %s\n", is_sorted(a, N) ? "yes" : "no");
    return 0;
}
