/* shared.c: two descriptors from dup share one offset; two opens of one file do not */
#include <fcntl.h>
#include <stdio.h>
#include <unistd.h>

static void show(const char *path) {
    char buf[32] = {0};
    int fd = open(path, O_RDONLY);
    if (fd < 0 || read(fd, buf, sizeof buf - 1) < 0)
        perror(path);
    printf("%-8s holds \"%s\"\n", path, buf);
    close(fd);
}

int main(void) {
    int a = open("dup.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int b = dup(a);                     /* a second descriptor for the same open file */
    if (write(a, "AAAA", 4) != 4 || write(b, "BB", 2) != 2)
        return 1;
    close(a);
    close(b);
    int c = open("two.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int d = open("two.txt", O_WRONLY);  /* a second open: an open file of its own, with its own offset */
    if (write(c, "AAAA", 4) != 4 || write(d, "BB", 2) != 2)
        return 1;
    close(c);
    close(d);
    printf("descriptors: a=%d b=%d c=%d d=%d\n", a, b, c, d);
    show("dup.txt");
    show("two.txt");
    return 0;
}
