#include <stdio.h>

int main(void)
{
    const int n = 10000000;
    float x = 0.1f;                    /* stored as 0.100000001490116... */
    float s = 0.0f;                    /* the plain running sum */
    double d = 0.0;                    /* the same sum in double precision */
    float k = 0.0f, c = 0.0f;          /* Kahan's compensated sum and its correction */
    for (int i = 0; i < n; i++) {
        s += x;
        d += x;
        float y = x - c;
        float t = k + y;
        c = (t - k) - y;               /* what was lost when y was added to k */
        k = t;
    }
    printf("float running sum: %.6f\n", s);
    printf("double sum:        %.6f\n", d);
    printf("Kahan sum (float): %.6f\n", k);
    printf("exact value:       %.6f\n", n * (double)x);
    float big = 1e8f;
    printf("(1e8 + 1) - 1e8 = %.1f   (1e8 - 1e8) + 1 = %.1f\n", (big + 1.0f) - big,
           (big - big) + 1.0f);
    return 0;
}
