/* errs.c: what failing system calls return, and what errno says */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static void try_open(const char *path, int flags) {
    int fd = open(path, flags);
    if (fd < 0) {
        int e = errno;                  /* save it at once: the next call may change it */
        printf("open(\"%s\") = %d, errno %d (%s): %s\n", path, fd, e, strerrorname_np(e), strerror(e));
        return;
    }
    printf("open(\"%s\") = %d\n", path, fd);
    close(fd);
}

int main(void) {
    try_open("../data/products.csv", O_RDONLY);
    try_open("../data/no-such-file.csv", O_RDONLY);
    try_open("../data", O_WRONLY);
    try_open("../data/products.csv/x", O_RDONLY);
    char c;
    fflush(stdout);                     /* so that the two streams come out in order (Lecture 8) */
    if (read(42, &c, 1) < 0)
        perror("read(42)");
    return 0;
}
