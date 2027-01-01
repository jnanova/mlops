/* triples.c: right-angled triangles whose sides are whole numbers. */
#include <stdio.h>

int main(void)
{
    int n;

    printf("Longest side up to: ");
    scanf("%d", &n);
    int count = 0;
    /* TODO 10.6: try all a < b < c <= n; stop looking for c as soon as it is too long */
    printf("Triangles: %d\n", count);
    return 0;
}
