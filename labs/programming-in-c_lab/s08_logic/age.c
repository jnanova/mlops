/* age.c: reads an age and accepts only a sensible one. */
#include <stdio.h>

int main(void)
{
    int age;

    printf("Your age in years: ");
    /* TODO 8.6: stop with a message if there is no number or if it is not from 1 to 120 */
    scanf("%d", &age);
    printf("In ten years you will be %d.\n", age + 10);
    return 0;
}
