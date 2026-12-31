/* shop.h: the variable and the function that shop.c and sell.c share. */
#ifndef SHOP_H
#define SHOP_H

/* TODO 39.5: (first part) a header may only say that the variable exists */
int items_sold = 0;

/* Sells n items: adds them to items_sold and returns the price in rupees. */
int sell(int n);

#endif
