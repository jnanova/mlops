#include <stdio.h>
#include <math.h>

static void show(const char *name, const float *p, int n)
{
    printf("%-22s", name);
    for (int i = 0; i < n; i++)
        printf(isnan(p[i]) ? "    NaN" : " %6.4f", p[i]);
    printf("\n");
}

int main(void)
{
    float z[3] = {1000.0f, 1001.0f, 1002.0f}, p[3], q[3];
    float sum = 0.0f, sum2 = 0.0f, m = 1002.0f;  /* m: the largest score */
    for (int i = 0; i < 3; i++) sum += expf(z[i]);
    for (int i = 0; i < 3; i++) p[i] = expf(z[i]) / sum;
    for (int i = 0; i < 3; i++) sum2 += expf(z[i] - m);
    for (int i = 0; i < 3; i++) q[i] = expf(z[i] - m) / sum2;
    printf("expf(88) = %g, expf(89) = %g\n", expf(88.0f), expf(89.0f));
    show("softmax as written:", p, 3);
    show("subtracting the max:", q, 3);
    return 0;
}
