/* super.h: a supervisor of worker processes (Lab 15), the course in one program.
 *
 * The supervisor starts each worker with its standard output on a pipe. A worker prints a line, a heartbeat, as
 * it makes progress. The supervisor waits on all the pipes at once with poll; a worker that goes silent for too
 * long is killed; one that crashes is restarted, a few times at most; at the end every worker is asked to stop
 * (SIGTERM), and the ones that do not stop within a grace period are killed (SIGKILL).
 *
 *   start_child(c)            a pipe; fork; the child: limits, stdout on the pipe, exec     (step 15.1)
 *   apply_limits(c)           in the child: its memory and CPU-time limits, with setrlimit (step 15.2)
 *   read_beats(c)             reads what the child has written; counts the whole lines      (step 15.3)
 *   poll_children(c, n, ms)   waits up to ms for any pipe to have data, and reads it        (step 15.4)
 *   check_silence(c, n, s)    kills the children silent for more than s seconds             (step 15.5)
 *   reap_and_restart(c, n, m) collects the children that ended; restarts failed ones, m times at most (15.6)
 *   shutdown_all(c, n, grace) SIGTERM to all; after grace seconds SIGKILL to the rest; reaps them (15.7)
 */
#ifndef SUPER_H
#define SUPER_H
#include <sys/types.h>

enum { RUNNING, DONE, FAILED };

struct child {
    const char *name;
    char *const *argv;
    long mem_limit_mb, cpu_limit_s;     /* 0: no limit */
    pid_t pid;
    int fd;                             /* the read end of its pipe; -1 when closed */
    int state, status, restarts, beats;
    double started, last_beat;
    char part[256];                     /* a line not yet ended by its newline */
    size_t partlen;
};

/* What happened, and when: for the printed log and the timeline chart. */
struct event {
    double t;
    int child;
    char what[12];                      /* start, beat, silent, exit, crash, restart, term, kill */
};
extern struct event events[];
extern int nevents;
extern double t_zero;
void log_event(int child, const char *what);
int child_index(const struct child *c);
void set_children(struct child *c);

int start_child(struct child *c);
void apply_limits(const struct child *c);
int read_beats(struct child *c);
int poll_children(struct child *c, int n, int ms);
int check_silence(struct child *c, int n, double limit);
int reap_and_restart(struct child *c, int n, int max_restarts);
void shutdown_all(struct child *c, int n, double grace);
#endif
