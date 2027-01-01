/* electricity.c: an electricity bill whose price for a unit grows with the use.
 *
 *   the first 100 units        3.50 rupees each
 *   the next 200 units         5.00 rupees each
 *   every unit above 300       7.25 rupees each
 */
#include <stdio.h>

int main(void)
{
    int units;
    double cost;

    printf("Units used: ");
    scanf("%d", &units);
    /* TODO 7.3: compute the cost, case by case */
    cost = units;
    printf("%d units cost %.2f rupees\n", units, cost);
    return 0;
}
