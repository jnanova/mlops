/* line.c: a function without a result: it does something. */
#include <stdio.h>

/* Prints width times the character c, and ends the line. */
void print_line(int width, char c)
{
    /* TODO 13.6: a loop with putchar, and a new line at the end */
    (void)width; (void)c;
}

int main(void)
{
    print_line(30, '=');
    printf("%-12s%18s\n", "Course", "Marks");
    print_line(30, '-');
    printf("%-12s%18d\n", "Mathematics", 88);
    printf("%-12s%18d\n", "Programming", 91);
    print_line(30, '=');
    return 0;
}
