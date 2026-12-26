/* nqueue.c: do signals queue? (given; it calls count_signals, step 6.6)
 *     ./nqueue [N]    sends N (default 1000) of SIGUSR1 and of SIGRTMIN while each is blocked; counts the arrivals */
#include "sig.h"
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 1000;
    printf("sent %d of each while blocked\n", n);
    printf("  SIGUSR1  (a standard signal):  %ld arrived\n", count_signals(SIGUSR1, n));
    printf("  SIGRTMIN (a real-time signal): %ld arrived\n", count_signals(SIGRTMIN, n));
    return 0;
}
