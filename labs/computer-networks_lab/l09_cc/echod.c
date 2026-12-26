/* echod.c: a UDP echo server (given): sends every datagram back to its sender.
 *     ./echod PORT [-d N]          with -d N, every N-th datagram is not echoed (a loss, for testing)
 */
#include "labutil.h"
#include "netutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int every = 0, opt;
    while ((opt = getopt(argc, argv, "d:")) != -1)
        every = opt == 'd' ? atoi(optarg) : -1;
    if (optind != argc - 1 || every < 0) {
        fprintf(stderr, "usage: %s PORT [-d N]\n", argv[0]);
        return 2;
    }
    struct sockaddr_storage a;
    socklen_t al;
    int fd = net_udp(NULL, argv[optind], &a, &al);
    if (fd < 0)
        die("echod: port %s", argv[optind]);
    char b[2048];
    for (long k = 1;; k++) {
        socklen_t fl = sizeof a;
        ssize_t n = recvfrom(fd, b, sizeof b, 0, (struct sockaddr *)&a, &fl);
        if (n >= 0 && !(every > 0 && k % every == 0))
            sendto(fd, b, (size_t)n, 0, (struct sockaddr *)&a, fl);
    }
}
