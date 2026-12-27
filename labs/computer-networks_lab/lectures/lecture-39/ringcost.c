/* ringcost.c: the time of one all-reduce of S bytes on N GPUs, by the alpha-beta model of Lecture 39 */
#include <math.h>
#include <stdio.h>

int main(void) {
    const double alpha = 5e-6, B = 50e9;               /* 5 us a step; 400 Gbit/s = 50 GB/s a link */
    const double sizes[2] = {1e9, 1e6};
    const int gpus[4] = {8, 64, 512, 4096};
    printf("%10s %6s %12s %12s %14s\n", "S", "N", "ring (ms)", "tree (ms)", "one GPU (ms)");
    for (int i = 0; i < 2; i++)
        for (int j = 0; j < 4; j++) {
            double S = sizes[i], N = gpus[j];
            double ring = 2 * (N - 1) * (alpha + S / (N * B));
            double tree = 2 * log2(N) * alpha + 2 * S / B;
            double one = 2 * (N - 1) * S / B + 2 * alpha;
            printf("%10.0e %6.0f %12.3f %12.3f %14.1f\n", S, N, ring * 1e3, tree * 1e3, one * 1e3);
        }
    return 0;
}
