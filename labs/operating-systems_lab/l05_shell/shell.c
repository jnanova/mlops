/* shell.c: the parts of msh (see shell.h). */
#include "shell.h"
#include "labutil.h"
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int tokenize(char *line, char **tok, int max) {
    /* TODO 5.1: Split the line on blanks (spaces, tabs, the newline) with strtok_r; at most max words */
    (void)line; (void)tok; (void)max;
    TODO("5.1");
}

int parse_cmd(char **tok, int n, struct cmd *c) {
    memset(c, 0, sizeof *c);
    int argc = 0;
    /* TODO 5.2: Words go to argv; <, > and >> take the next word as the file; & is allowed only as the last word */
    (void)tok; (void)n;
    TODO("5.2");
    if (argc == 0 && (c->in || c->out || c->background)) {
        c->error = "no command";        /* only redirections, or only & */
        return -1;
    }
    c->argv[argc] = NULL;
    return 0;
}

int run_builtin(const struct cmd *c, int *quit) {
    /* TODO 5.3: cd changes the shell's own directory (to $HOME with no argument); exit sets *quit; else -1 */
    (void)c; (void)quit;
    TODO("5.3");
}

/* Opens path with the flags and moves the descriptor to target (0 or 1). */
static int redirect(const char *path, int flags, int target) {
    int fd = open(path, flags, 0644);
    if (fd < 0) {
        fprintf(stderr, "msh: %s: %s\n", path, strerror(errno));
        return -1;
    }
    if (fd != target) {
        if (dup2(fd, target) < 0)
            return -1;
        close(fd);                      /* the copy on target stays open; the original is not needed */
    }
    return 0;
}

int apply_redirects(const struct cmd *c) {
    /* TODO 5.4: With the helper redirect: < opens read-only onto 0; > truncates, >> appends, onto 1 */
    (void)c; (void)redirect;
    TODO("5.4");
}

int run_cmd(const struct cmd *c) {
    fflush(stdout);
    /* TODO 5.5: Fork; the child redirects and execs (127: command not found); the parent waits, unless & */
    (void)c;
    TODO("5.5");
}

int reap_background(int quiet) {
    int n = 0, st;
    pid_t pid;
    /* TODO 5.6: Loop on waitpid(-1, ..., WNOHANG) while it returns a child; report each one unless quiet */
    (void)quiet; (void)st; (void)pid;
    TODO("5.6");
    return n;
}
