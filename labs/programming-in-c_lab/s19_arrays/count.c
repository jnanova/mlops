/* count.c: how often each number of a die was rolled. */
#include <stdint.h>
#include <stdio.h>

uint32_t state = 2027;

int roll(void)
{
    state = state * 1664525u + 1013904223u;
    return (state >> 16) % 6 + 1;
}

int main(void)
{
    const int N = 6000;
    /* TODO 19.4: an array count with the elements count[1] to count[6], all 0; then N rolls */
    int count[7] = {0};
    (void)N; (void)roll;
    for (int k = 1; k <= 6; k++) {
        printf("%d: %5d  ", k, count[k]);
        for (int i = 0; i < count[k] / 50; i++) {
            putchar('#');
        }
        putchar('\n');
    }
    return 0;
}
