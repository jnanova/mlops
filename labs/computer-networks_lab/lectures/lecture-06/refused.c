/* refused.c: connecting where nothing listens, and writing to a closed connection */
#include "netutil.h"
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

int main(void) {
    int fd = net_connect("127.0.0.1", "9");               /* port 9: nothing listens there */
    printf("connect to port 9: %s\n", fd < 0 ? strerror(errno) : "connected");
    signal(SIGPIPE, SIG_IGN);                             /* else the second write would kill us */
    int lfd = net_listen(5555, 1), c = net_connect("127.0.0.1", "5555"), s = accept(lfd, NULL, NULL);
    close(s);                                             /* the server closes its end at once */
    usleep(100000);
    ssize_t r1 = write(c, "hello", 5);                    /* accepted by our kernel; theirs answers RST */
    usleep(100000);
    ssize_t r2 = write(c, "again", 5);
    printf("first write: %zd; second write: %zd (%s)\n", r1, r2, strerror(errno));
    return 0;
}
