/* dupbuf.c: why a program must flush before fork.
 *     ./dupbuf --plain > out.txt     prints "loading the table" twice into out.txt (plain fork)
 *     ./dupbuf > out.txt             prints it once (fork_flushed, step 4.5)
 * To a terminal both print it once: there the standard output is line buffered, and the newline has flushed it. */
#include "procs.h"
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int plain = argc > 1 && strcmp(argv[1], "--plain") == 0;
    printf("loading the table\n");      /* to a file or a pipe this waits in the stdio buffer */
    pid_t pid = plain ? fork() : fork_flushed();
    if (pid < 0) {
        perror("fork");
        return 1;
    }
    if (pid == 0) {
        printf("child: working\n");
        return 0;                       /* return from main calls exit, which flushes the child's buffer */
    }
    waitpid(pid, NULL, 0);
    printf("parent: the child has finished\n");
    return 0;
}
