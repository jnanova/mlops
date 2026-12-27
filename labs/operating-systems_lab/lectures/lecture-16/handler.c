/* handler.c: a training loop that stops cleanly at the end of an epoch when SIGINT arrives */
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static volatile sig_atomic_t stop = 0;
static void on_stop(int sig) { stop = sig; }

int main(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_stop;
    sigemptyset(&sa.sa_mask);
    sigaction(SIGINT, &sa, NULL);
    sigaction(SIGTERM, &sa, NULL);
    if (fork() == 0) {                  /* a child plays the user: Ctrl-C after 0.25 s */
        nanosleep(&(struct timespec){0, 250000000}, NULL);
        kill(getppid(), SIGINT);
        _exit(0);
    }
    for (int epoch = 1; epoch <= 10; epoch++) {
        nanosleep(&(struct timespec){0, 100000000}, NULL);   /* an epoch of 0.1 s */
        printf("epoch %d done\n", epoch);
        if (stop) {
            printf("signal %d (%s) received: stopping after epoch %d\n", (int)stop, strsignal(stop), epoch);
            return 0;
        }
    }
    printf("all epochs done\n");
    return 0;
}
