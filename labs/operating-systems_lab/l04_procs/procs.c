/* procs.c: running programs as child processes (see procs.h). */
#include "procs.h"
#include "labutil.h"
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

/* In the child, after fork: becomes the program, or tells why it could not and ends with status 127. */
static void exec_or_die(char *const argv[]) {
    execvp(argv[0], argv);              /* returns only if it failed */
    fprintf(stderr, "%s: cannot run it: %s\n", argv[0], strerror(errno));
    _exit(127);                         /* _exit, not exit: the parent's stdio buffers must not be written twice */
}

int run_wait(char *const argv[]) {
    /* TODO 4.1: Fork; the child runs the program with execvp (status 127 if it cannot); the parent waits for it */
    (void)argv; (void)exec_or_die;
    TODO("4.1");
}

const char *describe_status(int status, char *buf, size_t size) {
    /* TODO 4.2: Decode the status with WIFEXITED, WIFSIGNALED, WIFSTOPPED and their companions; name the signal */
    (void)status; (void)buf; (void)size;
    TODO("4.2");
}

int reap_one(struct job *jobs, int n, double t0) {
    /* TODO 4.3: Wait for any child (again on EINTR); find its job by the PID; record the end time and the status */
    (void)jobs; (void)n; (void)t0;
    TODO("4.3");
}

int launch_all(struct job *jobs, int n, int k) {
    double t0 = now_sec();
    int next = 0, running = 0, ok = 0;
    /* TODO 4.4: While jobs are left or running: start the next one if fewer than k run, else reap one */
    (void)jobs; (void)n; (void)k; (void)t0; (void)next; (void)running;
    TODO("4.4");
    return ok;
}

pid_t fork_flushed(void) {
    /* TODO 4.5: Flush every output stream, so that the child does not inherit a copy of unwritten output; fork */
    TODO("4.5");
}
