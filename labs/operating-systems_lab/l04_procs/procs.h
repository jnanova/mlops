/* procs.h: running programs as child processes (Lab 4).
 *
 *   run_wait(argv)                runs one program and waits for it: returns its wait status, or -1   (step 4.1)
 *   describe_status(st, b, n)     puts the wait status into words: "exited with status 0", ...        (step 4.2)
 *   reap_one(jobs, n, t0)         waits for any child, records its end and status in its job          (step 4.3)
 *   launch_all(jobs, n, k)        runs the n jobs with at most k at a time; returns how many succeeded (step 4.4)
 *   fork_flushed()                fork, after the standard output has been flushed                     (step 4.5)
 */
#ifndef PROCS_H
#define PROCS_H
#include <stddef.h>
#include <sys/types.h>

struct job {
    char *const *argv;          /* the program and its arguments, ending with NULL */
    pid_t pid;                  /* the child's process ID, once it has started */
    double start, end;          /* seconds since launch_all began: when the job started and when it ended */
    int status;                 /* the wait status, once the job has ended */
};

int run_wait(char *const argv[]);
const char *describe_status(int status, char *buf, size_t size);
int reap_one(struct job *jobs, int n, double t0);
int launch_all(struct job *jobs, int n, int k);
pid_t fork_flushed(void);
#endif
