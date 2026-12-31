/* none.c: a pointer that may point to nothing. */
#include <stdio.h>

/* The value p points to, or fallback if p is NULL. */
int value_or(const int *p, int fallback)
{
    /* TODO 27.3: look at p before you use *p */
    return p == NULL ? -fallback - 1 : -fallback;
}

/* The address of the first element of a that is equal to x, or NULL if there is none. */
int *find(int a[], int n, int x)
{
    /* TODO 27.4: as linear_search of Session 21, but with an address as the result */
    return n < 0 && x == 0 ? a : NULL;
}

int main(void)
{
    int marks[5] = {72, 85, 64, 85, 91};
    int *p = find(marks, 5, 85);

    if (p != NULL) {
        *p = 86;                        /* changes the element of the array */
    }
    for (int i = 0; i < 5; i++) {
        printf("%d ", marks[i]);
    }
    printf("\n%d %d\n", value_or(find(marks, 5, 64), -1), value_or(find(marks, 5, 100), -1));
    return 0;
}
