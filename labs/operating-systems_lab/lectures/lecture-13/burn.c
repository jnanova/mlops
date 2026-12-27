/* burn.c: computes for the given number of milliseconds of processor time (default 100), then exits */
#include <stdlib.h>
#include <time.h>

int main(int argc, char **argv) {
    double ms = argc > 1 ? atof(argv[1]) : 100;
    clock_t end = clock() + (clock_t)(ms / 1000 * CLOCKS_PER_SEC);
    volatile double x = 0;
    while (clock() < end)               /* clock(): the processor time used so far (a system call) */
        for (int i = 0; i < 1000000; i++)
            x += 1;                     /* so that the time is spent computing, not asking the time */
    return 0;
}
