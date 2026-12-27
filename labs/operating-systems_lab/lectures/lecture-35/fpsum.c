/* fpsum.c: ten million numbers added in single precision in three orders, as one thread and as four would */
#include <stdio.h>

#define N 10000000

int main(void) {
    static float x[N];
    for (int i = 0; i < N; i++)
        x[i] = 1.0f / (1 + i % 1000);   /* values from 1 down to 0.001, repeating */
    float up = 0, down = 0, part[4] = {0};
    for (int i = 0; i < N; i++)
        up += x[i];                     /* one thread, first to last */
    for (int i = N - 1; i >= 0; i--)
        down += x[i];                   /* one thread, last to first */
    for (int t = 0; t < 4; t++)         /* four threads' partial sums, then their total */
        for (int i = t * (N / 4); i < (t + 1) * (N / 4); i++)
            part[t] += x[i];
    float four = (part[0] + part[1]) + (part[2] + part[3]);
    double exact = 0;
    for (int i = 0; i < N; i++)
        exact += x[i];
    printf("first to last   %.1f\nlast to first   %.1f\nfour parts      %.1f\nin double       %.1f\n", up, down,
           four, exact);
    return 0;
}
