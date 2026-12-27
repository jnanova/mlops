/* dgram.c: two datagrams sent, two received, each whole; one too big for the buffer */
#include <arpa/inet.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

int main(void) {
    int rx = socket(AF_INET, SOCK_DGRAM, 0), tx = socket(AF_INET, SOCK_DGRAM, 0);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    socklen_t al = sizeof a;
    bind(rx, (struct sockaddr *)&a, sizeof a);                 /* port 0: the kernel chooses one */
    getsockname(rx, (struct sockaddr *)&a, &al);
    const char *m[] = {"hello", "products", "a datagram of 29 bytes in all"};
    for (int i = 0; i < 3; i++)
        sendto(tx, m[i], strlen(m[i]), 0, (struct sockaddr *)&a, sizeof a);
    char buf[16];
    for (int i = 0; i < 3; i++) {
        struct sockaddr_in from;
        socklen_t fl = sizeof from;
        ssize_t n = recvfrom(rx, buf, sizeof buf, MSG_TRUNC, (struct sockaddr *)&from, &fl);
        printf("datagram %d: %zd bytes from 127.0.0.1, port %s; kept: \"%.*s\"\n", i + 1, n,
               ntohs(from.sin_port) > 1023 ? "ephemeral" : "low", (int)(n < 16 ? n : 16), buf);
    }
    close(rx), close(tx);
    return 0;
}
