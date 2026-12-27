/* pipe1.c: a parent sends lines to its child through a pipe; the child reads until the end of the input */
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static void reader(int fd) {            /* reads until read returns 0: the end of the input */
    char buf[64];
    ssize_t n;
    long total = 0;
    int reads = 0;
    while ((n = read(fd, buf, sizeof buf)) > 0) {
        total += n;
        reads++;
    }
    printf("child: %ld bytes in %d call(s) of read; then read returned %zd: the end of the input\n", total, reads, n);
}

int main(void) {
    int p[2];
    if (pipe(p) < 0) {                  /* p[0] is the read end, p[1] the write end */
        perror("pipe");
        return 1;
    }
    printf("pipe: read end is descriptor %d, write end %d\n", p[0], p[1]);
    fflush(stdout);                     /* else the child would inherit, and print again, what is still buffered */
    pid_t pid = fork();
    if (pid == 0) {
        close(p[1]);                    /* the child only reads: it closes its copy of the write end */
        reader(p[0]);
        fflush(stdout);
        _exit(0);
    }
    close(p[0]);                        /* the parent only writes */
    for (int i = 1; i <= 3; i++) {
        char line[32];
        int len = snprintf(line, sizeof line, "batch %d is ready\n", i);
        if (write(p[1], line, (size_t)len) != len)
            perror("write");
    }
    close(p[1]);                        /* the last write end closes: the child's read returns 0 */
    waitpid(pid, NULL, 0);
    return 0;
}
