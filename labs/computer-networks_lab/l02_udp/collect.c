/* collect.c: receives readings on PORT until none has come for one second, then prints what arrived (given).
 *     ./collect PORT
 */
#include "labutil.h"
#include "udp.h"
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: %s PORT\n", argv[0]);
        return 2;
    }
    int fd = udp_server(argv[1]);
    if (fd < 0)
        die("collect: port %s", argv[1]);
    static struct rx_stats s;
    stats_init(&s);
    double sum = 0;
    long bad = 0;
    for (;;) {
        struct pollfd p = {.fd = fd, .events = POLLIN};
        if (poll(&p, 1, s.received ? 1000 : 10000) <= 0)
            break;
        uint8_t b[64];
        ssize_t r = recv(fd, b, sizeof b, 0);
        struct reading rd;
        if (r < 0 || reading_decode(b, (size_t)r, &rd) < 0) {
            bad++;
            continue;
        }
        stats_add(&s, rd.seq);
        sum += rd.value;
    }
    printf("collect: %ld datagrams: %ld distinct, %ld duplicates, %ld reordered, %ld lost (%.1f%%), %ld malformed\n",
           s.received, s.distinct, s.duplicates, s.reordered, stats_lost(&s),
           s.highest >= 0 ? 100.0 * stats_lost(&s) / (s.highest + 1) : 0.0, bad);
    if (s.received)
        printf("collect: mean of the values received %.2f\n", sum / s.received);
    return 0;
}
