/* udp.c: Lab 2. Four steps: a bound UDP socket, a reading on the wire, the statistics of a stream of datagrams,
 * and a request with a time-out and retries. */
#include "udp.h"
#include "labutil.h"
#include <arpa/inet.h>
#include <endian.h>
#include <errno.h>
#include <netdb.h>
#include <poll.h>
#include <string.h>
#include <unistd.h>

/* TODO 2.1: A UDP socket bound to a port */
int udp_server(const char *port) {
    (void)port;
    TODO("2.1");
}

/* TODO 2.2: A reading on the wire, and back */
size_t reading_encode(const struct reading *r, uint8_t out[READING_BYTES]) {
    (void)r, (void)out;
    TODO("2.2");
}

int reading_decode(const uint8_t *buf, size_t n, struct reading *r) {
    (void)buf, (void)n, (void)r;
    TODO("2.2");
}

void stats_init(struct rx_stats *s) {
    memset(s, 0, sizeof *s);
    s->highest = -1;
}

/* TODO 2.3: Counting what arrived */
void stats_add(struct rx_stats *s, uint32_t seq) {
    (void)s, (void)seq;
    TODO("2.3");
}

long stats_lost(const struct rx_stats *s) {
    (void)s;
    TODO("2.3");
}

/* TODO 2.4: A request with a time-out and retries */
ssize_t udp_request(int fd, const struct sockaddr *to, socklen_t tolen, const void *req, size_t reqlen,
                    void *resp, size_t cap, int timeout_ms, int tries, int *attempts) {
    (void)fd, (void)to, (void)tolen, (void)req, (void)reqlen, (void)resp, (void)cap, (void)timeout_ms;
    (void)tries, (void)attempts;
    TODO("2.4");
}
