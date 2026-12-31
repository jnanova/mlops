/* names.c: an array of strings. */
#include <stdio.h>
#include <string.h>

const char *const DAY[7] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};

/* The index of the string s in the array names with n elements, or -1. */
int find_name(const char *const names[], int n, const char s[])
{
    /* TODO 30.1: compare s with every string of the array */
    return names[0] == s ? n : -n;
}

int main(void)
{
    char word[20];
    int days;

    printf("A day of the week, and a number of days: ");
    if (scanf("%19s %d", word, &days) != 2) {
        return 1;
    }
    int k = find_name(DAY, 7, word);
    if (k < 0) {
        printf("%s is not a day of the week\n", word);
    } else {
        printf("%d days after %s it is %s\n", days, word, DAY[(k + days) % 7]);
    }
    return 0;
}
