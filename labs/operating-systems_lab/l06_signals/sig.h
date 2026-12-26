/* sig.h: signals (Lab 6).
 *
 *   install_stop_handlers()         SIGINT and SIGTERM set stop_requested instead of killing   (step 6.1)
 *   load_checkpoint(path, s)        reads the saved state: 1 if read, 0 if there is none, -1 if broken (step 6.2)
 *   train_loop(path, epochs, s)     trains, saving a checkpoint each epoch; stops cleanly when asked   (step 6.3)
 *   install_reaper()                a SIGCHLD handler that reaps every child that has ended            (step 6.4)
 *   run_with_timeout(argv, limit, grace, &status)   runs a program; after limit seconds SIGTERM, after
 *                                   grace more seconds SIGKILL: 0 ended by itself, 1 by SIGTERM, 2 by SIGKILL (6.5)
 *   count_signals(sig, n)           sends sig to itself n times while it is blocked; how many arrive  (step 6.6)
 */
#ifndef SIG_H
#define SIG_H
#include <signal.h>

struct state {
    int epoch;                  /* the last epoch finished */
    double w;                   /* the model: one weight, which training moves towards 3 */
    double loss;                /* (3 - w) squared */
};

extern volatile sig_atomic_t stop_requested;    /* 0, or the number of the signal that asked to stop */
extern volatile sig_atomic_t children_reaped;   /* counted by the SIGCHLD handler of install_reaper */

int install_stop_handlers(void);
int load_checkpoint(const char *path, struct state *s);
int train_loop(const char *path, int epochs, struct state *s);
int install_reaper(void);
int run_with_timeout(char *const argv[], double limit, double grace, int *status);
long count_signals(int sig, int n);
#endif
