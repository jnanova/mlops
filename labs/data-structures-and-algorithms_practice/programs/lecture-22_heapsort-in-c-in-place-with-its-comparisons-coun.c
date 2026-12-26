#include <stdio.h>
#include <stdlib.h>

static long long comparisons = 0;

static int greater(int a, int b) { comparisons++; return a > b; }

static void sift_down(int *A, size_t i, size_t n) {
    for (;;) {
        size_t l = 2 * i + 1, r = l + 1, largest = i;
        if (l < n && greater(A[l], A[largest])) largest = l;
        if (r < n && greater(A[r], A[largest])) largest = r;
        if (largest == i) return;
        int t = A[i]; A[i] = A[largest]; A[largest] = t;
        i = largest;
    }
}

static void heapsort(int *A, size_t n) {
    for (size_t i = n / 2; i-- > 0;) sift_down(A, i, n);     /* build the heap */
    for (size_t end = n - 1; end > 0; end--) {
        int t = A[0]; A[0] = A[end]; A[end] = t;
        sift_down(A, 0, end);
    }
}

static unsigned long long state = 2463534242ULL;
static unsigned long long rnd(void) {
    state ^= state << 13; state ^= state >> 7; state ^= state << 17;
    return state;
}

int main(void) {
    const size_t n = 1000000;
    int *A = malloc(n * sizeof *A);                          /* the only memory used */
    if (A == NULL) return 1;
    for (size_t i = 0; i < n; i++) A[i] = (int)(rnd() % 1000000000ULL);
    heapsort(A, n);
    for (size_t i = 1; i < n; i++)
        if (A[i - 1] > A[i]) { printf("not sorted\n"); return 1; }
    printf("sorted %zu keys in place; %lld comparisons = %.2f n lg n (lg n = 19.93)\n",
           n, comparisons, comparisons / (n * 19.93));
    free(A);
    return 0;
}
