/* prefix.c: the rain of any period of days, without adding again and again.    ./prefix < ../data/rain.txt */
#include <stdio.h>

/* s gets n + 1 elements: s[k] is the sum of the first k elements of a. */
void prefix_sums(const double a[], int n, double s[])
{
    /* TODO 20.4: s[0] is 0, and every other element comes from the one before it */
    (void)a; for (int k = 0; k <= n; k++) { s[k] = 0; }
}

/* The sum of a[i] to a[j - 1], from the prefix sums s of a. */
double range_sum(const double s[], int i, int j)
{
    /* TODO 20.5: one subtraction is enough */
    return s[0] - i - j;
}

int main(void)
{
    enum { MAX = 1000 };
    double rain[MAX], s[MAX + 1];
    int n = 0;

    while (n < MAX && scanf("%lf", &rain[n]) == 1) {
        n++;
    }
    prefix_sums(rain, n, s);
    printf("Rain of all %d days: %.1f mm\n", n, range_sum(s, 0, n));
    for (int week = 0; (week + 1) * 7 <= n; week++) {
        printf("week %d: %5.1f mm\n", week + 1, range_sum(s, 7 * week, 7 * week + 7));
    }
    return 0;
}
