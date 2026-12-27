/* framing.c: three messages on one TCP connection arrive as one run of bytes, until each is framed */
#include "labutil.h"
#include "netutil.h"
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

int main(void) {
    int lfd = net_listen(7099, 4);
    int c = net_connect("127.0.0.1", "7099");
    int s = accept(lfd, NULL, NULL);
    const char *msgs[] = {"8901058000290", "8904004400762", "0000000000000"};
    for (int i = 0; i < 3; i++)                        /* three writes, nothing between them */
        if (io_write_all(c, msgs[i], strlen(msgs[i])) < 0)
            return 1;
    ms_sleep(50);
    char buf[256];
    ssize_t n = read(s, buf, sizeof buf);
    printf("3 writes of 13 bytes; one read returned %zd bytes: %.*s\n", n, (int)n, buf);
    for (int i = 0; i < 3; i++)                        /* now a 4-byte length before each message */
        frame_send(c, msgs[i], (uint32_t)strlen(msgs[i]));
    ms_sleep(50);
    for (int i = 0; i < 3; i++) {
        n = frame_recv(s, buf, sizeof buf);
        printf("message %d: %zd bytes: %.*s\n", i + 1, n, (int)n, buf);
    }
    return 0;
}
