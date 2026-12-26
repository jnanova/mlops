/* sig.c: signals (see sig.h). */
#include "sig.h"
#include "labutil.h"
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

volatile sig_atomic_t stop_requested = 0;
volatile sig_atomic_t children_reaped = 0;

static void on_stop(int sig) {
    stop_requested = sig;               /* only this: a handler does as little as it can */
}

int install_stop_handlers(void) {
    /* TODO 6.1: With sigaction, make on_stop the handler of SIGINT and of SIGTERM (an empty mask, no flags) */
    (void)on_stop;
    TODO("6.1");
}

int load_checkpoint(const char *path, struct state *s) {
    /* TODO 6.2: Open the file (none: 0); read exactly one struct state (anything else: -1, a broken file); 1 */
    (void)path; (void)s;
    TODO("6.2");
}

/* One epoch of "training": 20 ms of work, then a step of the weight towards 3. */
static void one_epoch(struct state *s) {
    const struct timespec t = {0, 20 * 1000 * 1000};
    nanosleep(&t, NULL);
    s->w += 0.1 * (3.0 - s->w);
    s->loss = (3.0 - s->w) * (3.0 - s->w);
    s->epoch++;
}

int train_loop(const char *path, int epochs, struct state *s) {
    int r = load_checkpoint(path, s);
    if (r < 0)
        return -1;
    if (r == 0)
        *s = (struct state){.epoch = 0, .w = 0.0, .loss = 9.0};
    /* TODO 6.3: Until s->epoch reaches epochs: one_epoch, save s with io_save_atomic; if a stop was asked, return 1 */
    (void)one_epoch; (void)epochs;
    TODO("6.3");
    return 0;
}

static void on_sigchld(int sig) {
    (void)sig;
    /* TODO 6.4: Reap in a loop with WNOHANG (one SIGCHLD may stand for many children); keep errno as it was */
    TODO("6.4");
}

int install_reaper(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_sigchld;
    sigemptyset(&sa.sa_mask);
    sa.sa_flags = SA_RESTART | SA_NOCLDSTOP;    /* restart slow calls; no signal when a child is only stopped */
    return sigaction(SIGCHLD, &sa, NULL);
}

/* Waits up to secs for the child to end, polling every 5 ms; 1 if it ended (status filled in), 0 if not. */
static int wait_for(pid_t pid, double secs, int *status) {
    double end = now_sec() + secs;
    const struct timespec tick = {0, 5 * 1000 * 1000};
    do {
        pid_t r = waitpid(pid, status, WNOHANG);
        if (r == pid)
            return 1;
        nanosleep(&tick, NULL);
    } while (now_sec() < end);
    return 0;
}

int run_with_timeout(char *const argv[], double limit, double grace, int *status) {
    pid_t pid = fork();
    if (pid < 0)
        return -1;
    if (pid == 0) {
        execvp(argv[0], argv);
        _exit(127);
    }
    /* TODO 6.5: wait_for limit; if not ended, SIGTERM and wait_for grace; if still not, SIGKILL and wait */
    (void)wait_for; (void)limit; (void)grace; (void)status;
    TODO("6.5");
}

static volatile sig_atomic_t counted = 0;

static void on_count(int sig) {
    (void)sig;
    counted++;
}

long count_signals(int sig, int n) {
    struct sigaction sa, old;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_count;
    sigemptyset(&sa.sa_mask);
    sigaction(sig, &sa, &old);
    counted = 0;
    /* TODO 6.6: Block sig with sigprocmask; send it to yourself n times with kill; unblock it (they arrive now) */
    (void)n;
    TODO("6.6");
    sigaction(sig, &old, NULL);
    return counted;
}
