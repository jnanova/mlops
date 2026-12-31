/* shop.c: a program in two files that share a variable. The linker does not accept it. */
#include <stdio.h>
#include "shop.h"

int main(void)
{
    int money = sell(3);

    money += sell(2);
    printf("%d items for %d rupees\n", items_sold, money);
    return 0;
}
