/* loan.c: the monthly instalment of a loan. */
#include <math.h>
#include <stdio.h>

int main(void)
{
    double loan, percent;
    int months;

    printf("Loan, interest in per cent a year, months: ");
    scanf("%lf %lf %d", &loan, &percent, &months);
    /* TODO 5.6: compute the instalment and the interest paid in all */
    double instalment = 0, interest = 0;
    printf("Instalment: %.2f a month\n", instalment);
    printf("Interest paid in all: %.2f\n", interest);
    return 0;
}
