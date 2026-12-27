/* timewait.c: the end that closes first waits in TIME_WAIT, and its port cannot be bound again at once */
#include "netutil.h"
#include <errno.h>
#include <netinet/in.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static void try_bind(int port, int reuse) {
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof reuse);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons((uint16_t)port),
                            .sin_addr.s_addr = INADDR_ANY};
    int r = bind(fd, (struct sockaddr *)&a, sizeof a);
    printf("bind to port %d %s SO_REUSEADDR: %s\n", port, reuse ? "with   " : "without",
           r == 0 ? "done" : strerror(errno));
    close(fd);
}

int main(void) {
    int ls = net_listen(7190, 4);
    int c = net_connect("127.0.0.1", "7190");
    int s = accept(ls, NULL, NULL);
    close(ls);                                         /* no more connections */
    close(s);                                          /* the server closes first: its end goes to TIME_WAIT */
    char b[1];
    printf("the client reads %zd bytes: the end of the stream\n", read(c, b, 1));
    close(c);                                          /* the client closes second: its end goes away */
    ms_sleep(50);
    try_bind(7190, 0);
    try_bind(7190, 1);
    return 0;
}
