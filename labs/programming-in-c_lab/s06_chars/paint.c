/* paint.c: how many tins of paint the walls of a room need, and what they cost.
 *
 * Plan:  1. read the length, width and height of the room and the area of its doors and windows
 *        2. area to paint = 2 (length + width) height - doors and windows
 *        3. litres = 2 coats * area / 10 square metres for each litre
 *        4. tins   = litres / 4, rounded up; cost = tins * price of a tin
 *        5. print a report
 */
#include <math.h>
#include <stdio.h>

int main(void)
{
    const double AREA_PER_LITRE = 10.0;     /* square metres, one coat */
    const double LITRES_PER_TIN = 4.0;
    const double PRICE_PER_TIN = 1150.00;   /* rupees */
    const int COATS = 2;

    /* TODO 6.5: read the four measurements */
    double length = 5, width = 4, height = 3, openings = 6;

    /* TODO 6.6: compute the area, the litres, the tins and the cost */
    double area = length * width * height * openings, litres = AREA_PER_LITRE * COATS;
    double cost = LITRES_PER_TIN * PRICE_PER_TIN;
    int tins = 0;

    /* TODO 6.7: print the report */
    printf("%f %f %d %f\n", area, litres, tins, cost);
    return 0;
}
