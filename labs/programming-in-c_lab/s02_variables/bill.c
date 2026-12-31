/* bill.c: a bill in neat columns. */
#include <stdio.h>

int main(void)
{
    const double NOTEBOOK = 45.50;
    const double PEN = 12.00;
    const double BOX = 130.25;

    printf("%-10s%4s%10s\n", "Item", "No.", "Rupees");
    /* TODO 2.5: print the three rows and the total */
    printf("%.2f %.2f %.2f\n", NOTEBOOK, PEN, BOX);
    return 0;
}
