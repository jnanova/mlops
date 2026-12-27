/* runwc.c: run "wc -l" on the products table in a child, and wait for its status */
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static void run(char *const argv[]) {
    fflush(stdout);
    pid_t pid = fork();
    if (pid < 0) {
        perror("fork");
        return;
    }
    if (pid == 0) {                     /* the child becomes the program */
        execvp(argv[0], argv);
        fprintf(stderr, "%s: %s\n", argv[0], strerror(errno));      /* only if exec failed */
        _exit(127);
    }
    int status;
    if (waitpid(pid, &status, 0) < 0) {
        perror("waitpid");
        return;
    }
    if (WIFEXITED(status))
        printf("[%s exited with status %d]\n", argv[0], WEXITSTATUS(status));
    else if (WIFSIGNALED(status))
        printf("[%s was killed by signal %d]\n", argv[0], WTERMSIG(status));
}

int main(void) {
    run((char *[]){"wc", "-l", "../data/products.csv", NULL});
    run((char *[]){"grep", "-c", "Parle-G", "../data/products.csv", NULL});
    run((char *[]){"grep", "-c", "no such food", "../data/products.csv", NULL});
    run((char *[]){"no-such-program", NULL});
    return 0;
}
