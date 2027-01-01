/* stock.c: which goods must be ordered?    ./stock goods.csv 10    Each line of the table: name,number,price */
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    char name[30];
    int number;
    double price;
} Item;

/* Reads the table into a, at most max items, and returns their number. A line that has not the right form is left out. */
int read_items(FILE *f, Item a[], int max)
{
    /* TODO 44.3: in sscanf, %29[^,] reads up to 29 characters that are not a comma */
    (void)f; (void)a; (void)max; return 0;
}

/* Prints all items of which there are fewer than least, with the price of the missing ones; returns the total price. */
double print_order(const Item a[], int n, int least)
{
    /* TODO 44.4: print the name with %-12s, the missing number with %4d and the price with %9.2f */
    (void)a; (void)n; (void)least; return 0;
}

int main(int argc, char *argv[])
{
    enum { MAX = 500 };
    static Item a[MAX];
    FILE *f = argc == 3 ? fopen(argv[1], "r") : NULL;

    if (f == NULL) {
        fprintf(stderr, "usage: stock TABLE LEAST    (the table must exist)\n");
        return 1;
    }
    int n = read_items(f, a, MAX);
    fclose(f);
    printf("total: %.2f\n", print_order(a, n, atoi(argv[2])));
    return 0;
}
