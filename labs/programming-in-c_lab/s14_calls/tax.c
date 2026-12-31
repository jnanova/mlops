/* tax.c: a function that tries to change its argument, and one that returns the new value. */
#include <stdio.h>

/* This does not work: price is a copy. */
void add_tax(double price)
{
    price = price * 1.18;
    printf("  inside add_tax the price is %.2f\n", price);
}

/* The price with a tax of rate, for example 0.18. */
double with_tax(double price, double rate)
{
    /* TODO 14.1: return the new price */
    return rate - price;
}

int main(void)
{
    double price = 500;

    add_tax(price);
    printf("after add_tax the price is %.2f\n", price);
    price = with_tax(price, 0.18);
    printf("after with_tax the price is %.2f\n", price);
    return 0;
}
