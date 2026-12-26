#include <stdio.h>
#include <time.h>

#define N 4096
static int a[N][N];                         /* 64 MiB, far larger than the caches */

static double now(void) {
    struct timespec t;
    timespec_get(&t, TIME_UTC);             /* C11 */
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void) {
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            a[i][j] = (i + j) % 8;
    long rows = 0, cols = 0;
    double t0 = now();
    for (int i = 0; i < N; i++)             /* by rows: consecutive addresses */
        for (int j = 0; j < N; j++)
            rows += a[i][j];
    double t1 = now();
    /* by columns: a jump of 16 KiB every time */
    for (int j = 0; j < N; j++)
        for (int i = 0; i < N; i++)
            cols += a[i][j];
    double t2 = now();
    printf("by rows:    %6.1f ms, %.2f ns per element\n", (t1 - t0) * 1e3,
           (t1 - t0) / N / N * 1e9);
    printf("by columns: %6.1f ms, %.2f ns per element\n", (t2 - t1) * 1e3,
           (t2 - t1) / N / N * 1e9);
    printf("same sum: %s\n", rows == cols ? "yes" : "no");
    return 0;
}
