/* msh.c: the shell's loop: read a line, parse it, run it (given; it calls the steps in shell.c).
 *     ./msh            reads commands from the keyboard, with the prompt "msh> "
 *     ./msh < script   reads them from a file, without a prompt
 * At the end of the input, msh exits with the status of the last command. */
#include "shell.h"
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    char *line = NULL, *tok[MAX_WORDS + 1];
    size_t cap = 0;
    int status = 0, quit = 0, prompt = isatty(STDIN_FILENO);
    while (!quit) {
        reap_background(0);             /* report the background jobs that have finished */
        if (prompt) {
            printf("msh> ");
            fflush(stdout);
        }
        if (getline(&line, &cap, stdin) < 0)
            break;
        int n = tokenize(line, tok, MAX_WORDS);
        struct cmd c;
        if (n < 0) {
            fprintf(stderr, "msh: too many words\n");
            status = 2;
            continue;
        }
        if (parse_cmd(tok, n, &c) < 0) {
            fprintf(stderr, "msh: %s\n", c.error);
            status = 2;
            continue;
        }
        if (c.argv[0] == NULL)          /* an empty line */
            continue;
        int b = run_builtin(&c, &quit);
        status = b >= 0 ? b : run_cmd(&c);
    }
    free(line);
    while (wait(NULL) > 0)              /* msh waits for the background jobs still running (bash does not) */
        ;
    return status;
}
