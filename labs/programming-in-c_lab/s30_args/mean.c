/* mean.c: the mean of the numbers on the command line.    ./mean 3 4.5 6 */
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char *argv[])
{
    double sum = 0;

    /* TODO 30.3: without numbers, print how the program is used to stderr and return 1 */
    /* TODO 30.4: turn every word into a number with strtod; report a word that is no number, and return 1 */
    (void)argv; (void)strtod;
    printf("%g\n", sum / (argc - 1));
    return 0;
}
