/* redir.c: runs  sort -t, -k1,1 -u < (the barcodes)  > sorted.txt  2> err.txt  by hand */
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

static void redirect(const char *path, int flags, int target) {
    int fd = open(path, flags, 0644);
    if (fd < 0) {
        perror(path);
        _exit(1);
    }
    if (dup2(fd, target) < 0) {
        perror("dup2");
        _exit(1);
    }
    close(fd);
}

int main(void) {
    pid_t pid = fork();
    if (pid == 0) {
        redirect("../data/products.csv", O_RDONLY, 0);
        redirect("codes.txt", O_WRONLY | O_CREAT | O_TRUNC, 1);
        redirect("err.txt", O_WRONLY | O_CREAT | O_TRUNC, 2);
        execlp("cut", "cut", "-d,", "-f1", NULL);   /* the first column: the barcode */
        perror("cut");
        _exit(127);
    }
    int st;
    waitpid(pid, &st, 0);
    printf("cut exited with %d; its output went to codes.txt\n", WEXITSTATUS(st));
    return 0;
}
