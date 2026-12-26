/* stubborn.c: a program that ignores SIGTERM (given), to show why SIGKILL exists.
 *     ./stubborn [--polite]     with --polite it obeys SIGTERM, after "saving its work" */
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static volatile sig_atomic_t asked = 0;
static void on_term(int sig) { (void)sig; asked = 1; }

int main(int argc, char **argv) {
    int polite = argc > 1 && strcmp(argv[1], "--polite") == 0;
    signal(SIGTERM, polite ? on_term : SIG_IGN);
    for (int i = 0; i < 1000 && !asked; i++)
        usleep(10000);
    if (asked) {
        printf("stubborn --polite: SIGTERM received; saving my work and stopping\n");
        return 0;
    }
    return 0;
}
