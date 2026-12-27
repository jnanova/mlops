/* pipeline.c: ls /usr/bin | wc -l, built by hand with pipe, fork, dup2 and exec; then the same with popen */
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    int p[2];
    if (pipe(p) < 0) {
        perror("pipe");
        return 1;
    }
    fflush(stdout);
    pid_t a = fork();
    if (a == 0) {                       /* ls: its standard output becomes the write end */
        dup2(p[1], STDOUT_FILENO);
        close(p[0]);
        close(p[1]);
        execlp("ls", "ls", "/usr/bin", (char *)NULL);
        _exit(127);
    }
    pid_t b = fork();
    if (b == 0) {                       /* wc: its standard input becomes the read end */
        dup2(p[0], STDIN_FILENO);
        close(p[0]);
        close(p[1]);
        execlp("wc", "wc", "-l", (char *)NULL);
        _exit(127);
    }
    close(p[0]);                        /* the parent closes both ends, or wc never sees the end */
    close(p[1]);
    int st;
    waitpid(a, NULL, 0);
    waitpid(b, &st, 0);
    printf("by hand: wc exited with status %d\n", WEXITSTATUS(st));

    FILE *f = popen("ls /usr/bin | wc -l", "r");    /* the shell builds the same pipeline */
    long count;
    if (fscanf(f, "%ld", &count) == 1)
        printf("with popen: %ld programs\n", count);
    printf("popen's shell exited with status %d\n", WEXITSTATUS(pclose(f)));
    return 0;
}
