/* super.c: a supervisor of worker processes (see super.h). */
#include "super.h"
#include "labutil.h"
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

struct event events[100000];
int nevents;
double t_zero;
static struct child *all;               /* the table, for child_index */

void set_children(struct child *c) {
    all = c;
    t_zero = now_sec();
    nevents = 0;
}

int child_index(const struct child *c) {
    return all ? (int)(c - all) : 0;
}

void log_event(int child, const char *what) {
    if (nevents < (int)(sizeof events / sizeof events[0])) {
        events[nevents].t = now_sec() - t_zero;
        events[nevents].child = child;
        snprintf(events[nevents].what, sizeof events[nevents].what, "%s", what);
        nevents++;
    }
}

void apply_limits(const struct child *c) {
    /* TODO 15.2: setrlimit RLIMIT_AS to mem_limit_mb MiB and RLIMIT_CPU to cpu_limit_s seconds (each if not 0) */
    (void)c;
}

int start_child(struct child *c) {
    int p[2];
    if (pipe(p) < 0)
        return -1;
    char restarts[16];
    snprintf(restarts, sizeof restarts, "%d", c->restarts);
    fflush(stdout);
    /* TODO 15.1: Fork; the child: dies with us (prctl), RESTARTS in its environment, limits, stdout onto p[1], exec */
    (void)restarts;
    TODO("15.1");
    log_event(child_index(c), "start");
    return 0;
}

int read_beats(struct child *c) {
    int n = 0;
    char buf[512];
    /* TODO 15.3: Read until EAGAIN (nothing more now) or 0 (the end: close fd, set -1); each newline is a beat */
    (void)c; (void)buf;
    TODO("15.3");
    if (n > 0) {
        c->beats += n;
        c->last_beat = now_sec();
        log_event(child_index(c), "beat");
    }
    return n;
}

int poll_children(struct child *c, int n, int ms) {
    struct pollfd pfd[64];
    int who[64], m = 0;
    /* TODO 15.4: A pollfd (POLLIN) for each open fd; poll for ms; read_beats from each with revents; the number ready */
    (void)c; (void)n; (void)ms; (void)pfd; (void)who; (void)m;
    TODO("15.4");
}

int check_silence(struct child *c, int n, double limit) {
    int killed = 0;
    double now = now_sec();
    /* TODO 15.5: For each RUNNING child silent for more than limit seconds: SIGKILL it, log "silent", count it */
    (void)c; (void)n; (void)limit; (void)now;
    TODO("15.5");
    return killed;
}

int reap_and_restart(struct child *c, int n, int max_restarts) {
    int reaped = 0, st;
    pid_t pid;
    /* TODO 15.6: waitpid(-1, WNOHANG) in a loop; find the child; exit 0: DONE; else restart if it may, or FAILED */
    (void)c; (void)n; (void)max_restarts; (void)st; (void)pid;
    TODO("15.6");
    return reaped;
}

void shutdown_all(struct child *c, int n, double grace) {
    /* TODO 15.7: SIGTERM each running child; reap (WNOHANG) until all end or grace passes; SIGKILL the rest; reap */
    (void)c; (void)n; (void)grace;
    TODO("15.7");
}
