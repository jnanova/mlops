#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 512
/* tile size: three 32 x 32 tiles of doubles take 24 KiB */
#define T 32
static double A[N][N], B[N][N], C[N][N];

static double now(void) {
    struct timespec t;
    timespec_get(&t, TIME_UTC);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static void ijk(void) {                     /* A by rows, B by columns */
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            double sum = C[i][j];
            for (int k = 0; k < N; k++)
                sum += A[i][k] * B[k][j];
            C[i][j] = sum;
        }
}

static void jki(void) {                     /* A and C by columns */
    for (int j = 0; j < N; j++)
        for (int k = 0; k < N; k++) {
            double r = B[k][j];
            for (int i = 0; i < N; i++)
                C[i][j] += A[i][k] * r;
        }
}

static void kij(void) {                     /* B and C by rows */
    for (int k = 0; k < N; k++)
        for (int i = 0; i < N; i++) {
            double r = A[i][k];
            for (int j = 0; j < N; j++)
                C[i][j] += r * B[k][j];
        }
}

static void tiled(void) {                   /* kij inside T x T tiles */
    for (int ii = 0; ii < N; ii += T)
        for (int kk = 0; kk < N; kk += T)
            for (int jj = 0; jj < N; jj += T)
                for (int i = ii; i < ii + T; i++)
                    for (int k = kk; k < kk + T; k++) {
                        double r = A[i][k];
                        for (int j = jj; j < jj + T; j++)
                            C[i][j] += r * B[k][j];
                    }
}

int main(void) {
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            A[i][j] = (i + 2 * j) % 7;
            B[i][j] = (3 * i + j) % 5;
        }
    void (*f[])(void) = {ijk, jki, kij, tiled};
    const char *name[] = {"ijk", "jki", "kij", "tiled"};
    double check[4];
    for (int v = 0; v < 4; v++) {
        for (int i = 0; i < N; i++)
            for (int j = 0; j < N; j++)
                C[i][j] = 0;
        double t0 = now();
        f[v]();
        double t = now() - t0;
        check[v] = C[N / 3][N / 5];
        printf("%-5s %7.3f s  %5.2f ns per iteration\n", name[v], t,
               t / ((double)N * N * N) * 1e9);
    }
    printf("same results: %s\n", check[0] == check[1] && check[0] == check[2]
           && check[0] == check[3] ? "yes" : "no");
    return 0;
}
