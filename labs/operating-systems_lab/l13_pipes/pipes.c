/* pipes.c: pipes (see pipes.h). */
#include "pipes.h"
#include "labutil.h"
#include "csv.h"
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

/* In a child: makes fd the descriptor target (0 or 1), then runs the program. Never returns. */
static void run_with(int fd, int target, char *const argv[]) {
    if (fd != target) {
        dup2(fd, target);
        close(fd);
    }
    execvp(argv[0], argv);
    fprintf(stderr, "%s: cannot run it: %s\n", argv[0], strerror(errno));
    _exit(127);
}

int pipeline2(char *const a[], char *const b[], int *status) {
    int p[2];
    if (pipe(p) < 0)
        return -1;
    fflush(stdout);
    /* TODO 13.1: Fork a (stdout onto p[1]) and b (stdin from p[0]), each closing the other end; close both; wait */
    (void)a; (void)b; (void)status; (void)run_with;
    TODO("13.1");
}

/* In the child of a stage: input from in, output to out; p0 (the next stage's end, or -1) is closed. */
static void child_stage(int in, int p0, int out, char *const argv[]) {
    if (p0 >= 0)
        close(p0);
    if (in != STDIN_FILENO) {
        dup2(in, STDIN_FILENO);
        close(in);
    }
    run_with(out, STDOUT_FILENO, argv);
}

int pipeline_n(char *const *const cmds[], int n) {
    pid_t pid[16];
    int in = STDIN_FILENO, status = 0;
    fflush(stdout);
    /* TODO 13.2: For each stage: a pipe (not for the last); fork a child_stage; close the parent's copies; in = p[0] */
    (void)cmds; (void)n; (void)pid; (void)in; (void)child_stage;
    TODO("13.2");
    return status;
}

/* The counts of the grades a to e, and of none, for the lines that start in [from, to) of the file. */
static void count_range(FILE *f, long from, long to, long counts[6]) {
    char *line = NULL, *fl[NCOLS + 1];
    size_t cap = 0;
    ssize_t len;
    long at = from;
    fseek(f, from, SEEK_SET);
    if (from > 0) {                     /* we may be in the middle of a line: it belongs to the part before */
        fseek(f, from - 1, SEEK_SET);
        at = from - 1 + getline(&line, &cap, f);
    }
    while (at < to && (len = getline(&line, &cap, f)) > 0) {
        at += len;
        if (csv_split(line, fl, NCOLS + 1) != NCOLS || strcmp(fl[COL_CODE], "code") == 0)
            continue;                   /* a bad line, or the header */
        const char *g = fl[COL_GRADE];
        counts[g[0] >= 'a' && g[0] <= 'e' && g[1] == '\0' ? g[0] - 'a' : 5]++;
    }
    free(line);
}

int count_by_grade_serial(const char *csv, long counts[6]) {
    FILE *f = fopen(csv, "r");
    if (f == NULL)
        return -1;
    memset(counts, 0, 6 * sizeof counts[0]);
    count_range(f, 0, LONG_MAX, counts);
    fclose(f);
    return 0;
}

int count_by_grade_parallel(const char *csv, int k, long counts[6]) {
    struct stat st;
    if (stat(csv, &st) < 0)
        return -1;
    int fd[64];
    pid_t pid[64];
    memset(counts, 0, 6 * sizeof counts[0]);
    fflush(stdout);
    /* TODO 13.3: For each i: a pipe; child i counts bytes i*size/k to (i+1)*size/k and writes its counts; keep p[0] */
    (void)st;
    TODO("13.3");
    for (int i = 0; i < k; i++) {       /* then collect: read each child's counts, add them, wait for it */
        long theirs[6];
        if (io_read_full(fd[i], theirs, sizeof theirs) != sizeof theirs)
            return -1;
        for (int g = 0; g < 6; g++)
            counts[g] += theirs[g];
        close(fd[i]);
        waitpid(pid[i], NULL, 0);
    }
    return 0;
}

int send_msg(int fd, const void *buf, size_t len) {
    /* TODO 13.4: The length as 4 bytes in network order (htonl), then the bytes: two io_write_all calls */
    (void)fd; (void)buf; (void)len;
    TODO("13.4");
}

ssize_t recv_msg(int fd, void *buf, size_t cap) {
    /* TODO 13.5: Read the 4-byte length (0 bytes: the end, return 0); too long for cap: EMSGSIZE; read the bytes */
    (void)fd; (void)buf; (void)cap;
    TODO("13.5");
}

long stream_until_closed(int fd, long n) {
    /* TODO 13.6: Ignore SIGPIPE; send "message i" for i = 0 to n-1; stop at the first failed send; the count sent */
    (void)fd; (void)n;
    TODO("13.6");
}
