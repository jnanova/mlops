/* udp.h: Lab 2, datagrams. */
#ifndef UDP_H
#define UDP_H
#include <stddef.h>
#include <stdint.h>
#include <sys/socket.h>
#include <sys/types.h>

/* 2.1 a UDP socket bound to port on every address of the host; -1 on error */
int udp_server(const char *port);

/* 2.2 one reading of a sensor, and its form on the wire: 20 bytes, every field in network byte order
 *     0: seq (4)  4: sensor (2)  6: kind (2)  8: time in microseconds (8)  16: value, the bits of a float (4) */
struct reading {
    uint32_t seq;
    uint16_t sensor, kind;
    uint64_t t_us;
    float value;
};
enum { READING_BYTES = 20 };
size_t reading_encode(const struct reading *r, uint8_t out[READING_BYTES]);
int reading_decode(const uint8_t *buf, size_t n, struct reading *r);   /* 0, or -1 if n is not 20 */

/* 2.3 what a receiver saw of a stream of sequence numbers 0, 1, 2, ... */
enum { MAXSEQ = 1 << 20 };
struct rx_stats {
    long received;            /* datagrams, duplicates included */
    long distinct;            /* different sequence numbers */
    long duplicates;          /* a sequence number seen before */
    long reordered;           /* arrived after a higher sequence number */
    long highest;             /* the highest sequence number seen; -1 before the first */
    uint8_t seen[MAXSEQ / 8]; /* one bit for each sequence number */
};
void stats_init(struct rx_stats *s);
void stats_add(struct rx_stats *s, uint32_t seq);
long stats_lost(const struct rx_stats *s);    /* missing below the highest: highest + 1 - distinct */

/* 2.4 one request and its reply, with a time-out and retries: the first 4 bytes of req and of the reply are the
 * request id; a reply with another id is a late reply to an earlier request, and is skipped. The time-out doubles
 * after each try. Returns the length of the reply, or -1 (errno ETIMEDOUT) after tries tries; *attempts is set to
 * the number of datagrams sent. */
ssize_t udp_request(int fd, const struct sockaddr *to, socklen_t tolen, const void *req, size_t reqlen,
                    void *resp, size_t cap, int timeout_ms, int tries, int *attempts);
#endif
