/* sell.c: the work of the shop. */
#include "shop.h"

/* TODO 39.5: (second part) one .c file defines the variable */

int sell(int n)
{
    items_sold += n;
    return 25 * n;
}
