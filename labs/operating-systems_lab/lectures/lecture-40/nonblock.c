/* nonblock.c: a read that would wait returns at once with EAGAIN when the descriptor is non-blocking */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    int p[2];
    if (pipe(p) < 0)
        return 1;
    fcntl(p[0], F_SETFL, fcntl(p[0], F_GETFL) | O_NONBLOCK);
    char buf[16];
    ssize_t n = read(p[0], buf, sizeof buf);    /* the pipe is empty: a blocking read would wait for ever */
    printf("empty pipe: read returned %zd, errno %s\n", n, errno == EAGAIN ? "EAGAIN" : strerror(errno));
    if (write(p[1], "ok", 2) != 2)
        return 1;
    n = read(p[0], buf, sizeof buf);
    printf("after a write: read returned %zd\n", n);
    close(p[1]);
    n = read(p[0], buf, sizeof buf);
    printf("after the write end closed: read returned %zd (the end)\n", n);
    return 0;
}
