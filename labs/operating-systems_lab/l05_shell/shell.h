/* shell.h: msh, a small shell (Lab 5).
 *
 * A command line is words separated by blanks. The operators are words of their own, so they need blanks round
 * them:  sort < in.txt > out.txt   and   sleep 5 &   (not sort<in.txt). The shell knows
 *     < FILE   the standard input comes from FILE        > FILE    the standard output goes to FILE (emptied first)
 *     >> FILE  the standard output is added to FILE      &         at the end: run in the background, do not wait
 * and two built-in commands, cd [DIR] and exit [N].
 *
 *   tokenize(line, tok, max)     splits the line into words, in place; returns how many, or -1 if too many  (5.1)
 *   parse_cmd(tok, n, c)         fills c from the words; 0, or -1 with c->error set                         (5.2)
 *   run_builtin(c, quit)         runs cd or exit: returns its status, or -1 if c is not a built-in          (5.3)
 *   apply_redirects(c)           in the child: opens the files and puts them on descriptors 0 and 1         (5.4)
 *   run_cmd(c)                   runs an outside program: its status (128+N if killed by signal N)          (5.5)
 *   reap_background(quiet)       waits for the background jobs that have finished, without blocking         (5.6)
 */
#ifndef SHELL_H
#define SHELL_H

#define MAX_WORDS 64

struct cmd {
    char *argv[MAX_WORDS + 1];  /* the program and its arguments, ending with NULL; argv[0] is NULL for "" */
    char *in, *out;             /* the files of <, and of > or >>; NULL if none */
    int append;                 /* 1 if the output was >> */
    int background;             /* 1 if the line ended with & */
    const char *error;          /* after parse_cmd returns -1: what is wrong */
};

int tokenize(char *line, char **tok, int max);
int parse_cmd(char **tok, int n, struct cmd *c);
int run_builtin(const struct cmd *c, int *quit);
int apply_redirects(const struct cmd *c);
int run_cmd(const struct cmd *c);
int reap_background(int quiet);
#endif
