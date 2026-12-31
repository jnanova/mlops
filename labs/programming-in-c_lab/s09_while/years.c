/* years.c: how many years until savings have doubled. */
#include <stdio.h>

int main(void)
{
    double percent;

    printf("Interest in per cent a year: ");
    scanf("%lf", &percent);
    /* TODO 9.6: let 1 rupee grow until it has become 2; refuse a rate that is not positive */
    int years = 0;
    printf("Years until doubled: %d\n", years);
    return 0;
}
