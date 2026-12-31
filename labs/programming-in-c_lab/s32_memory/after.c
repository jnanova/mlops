/* after.c: uses a block of memory after it was given back. */
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    int *count = calloc(10, sizeof *count);     /* ten zeros */
    int digit, total = 0;

    if (count == NULL) {
        return 1;
    }
    while (scanf("%1d", &digit) == 1) {
        count[digit]++;
    }
    /* TODO 32.5: read the report of -fsanitize=address, and repair the order */
    for (int i = 0; i < 10; i++) {
        total += count[i];
    }
    free(count);
    printf("%d digits, %d of them zeros\n", total, count[0]);
    return 0;
}
