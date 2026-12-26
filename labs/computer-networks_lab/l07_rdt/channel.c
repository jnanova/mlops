/* channel.c: Lab 7, given. The channel: a UDP relay on 127.0.0.1 that sends each datagram on to the destination
 * (and the replies back to whoever sent last), and on the way, in each direction on its own, may
 *     lose it (loss %), send it twice (dup %), hold it back so that later ones overtake it (reorder %),
 *     make it wait for a link of rate_mbit Mbit/s (one datagram at a time, in a queue of at most queue datagrams;
 *     a datagram that finds the queue full is dropped), and then delay it by delay_ms milliseconds.
 * The chances come from a seeded generator, so that a run can be repeated. It needs no root: everything happens
 * in this process, which keeps the datagrams in flight in memory until their time comes.
 */
#include "rdt.h"
#include "labutil.h"
#include <errno.h>
#include <netdb.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

enum { MAXFLIGHT = 4096, MAXDG = 2048, RING = 8192 };

static volatile sig_atomic_t stop;
static void on_signal(int s) { (void)s; stop = 1; }

static unsigned long long rng;
static double uniform(void) {                          /* xorshift64*: in [0, 1) */
    rng ^= rng >> 12, rng ^= rng << 25, rng ^= rng >> 27;
    return (double)((rng * 2685821657736338717ULL) >> 11) / 9007199254740992.0;
}

struct flight { double at; int dir; size_t n; char data[MAXDG]; };
struct way {
    const char *name;
    double busy_until;                                 /* when the link finishes what it has been given */
    double ends[RING];                                 /* when each datagram in the queue finishes, oldest first */
    int head, count;
    long in, out, lost, dup, reordered, qdrop;
};

void chan_run(const struct chan_cfg *c) {
    rng = c->seed ? c->seed : 1;
    struct sigaction sa = {.sa_handler = on_signal};   /* no SA_RESTART: ppoll returns at once */
    sigaction(SIGINT, &sa, NULL);
    sigaction(SIGTERM, &sa, NULL);
    int fd = socket(AF_INET, SOCK_DGRAM, 0);
    struct sockaddr_in me = {.sin_family = AF_INET, .sin_port = htons((uint16_t)c->port),
                             .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    if (fd < 0 || bind(fd, (struct sockaddr *)&me, sizeof me) < 0)
        die("chan: cannot listen on port %d", c->port);
    struct addrinfo hints = {.ai_family = AF_INET, .ai_socktype = SOCK_DGRAM}, *res;
    if (getaddrinfo(c->dest_host, c->dest_port, &hints, &res) != 0)
        die("chan: cannot find %s", c->dest_host);
    struct sockaddr_in dest = *(struct sockaddr_in *)res->ai_addr, client = {0};
    freeaddrinfo(res);
    struct flight *fl = malloc(MAXFLIGHT * sizeof *fl);
    int nfl = 0;
    static struct way w[2] = {{.name = "on"}, {.name = "back"}};
    if (!fl)
        die("chan: out of memory");
    while (!stop) {
        double now = now_sec(), next = now + 0.2;
        for (int i = 0; i < nfl; i++)
            if (fl[i].at < next)
                next = fl[i].at;
        double wait = next - now > 0 ? next - now : 0;
        struct timespec ts = {(time_t)wait, (long)((wait - (time_t)wait) * 1e9)};
        struct pollfd p = {.fd = fd, .events = POLLIN};
        if (ppoll(&p, 1, &ts, NULL) > 0) {
            char b[MAXDG];
            struct sockaddr_in from;
            socklen_t flen = sizeof from;
            ssize_t n = recvfrom(fd, b, sizeof b, 0, (struct sockaddr *)&from, &flen);
            int dir = from.sin_addr.s_addr == dest.sin_addr.s_addr && from.sin_port == dest.sin_port;
            if (n >= 0 && dir == 0)
                client = from;                         /* the replies go back to whoever sent last */
            struct way *d = &w[dir];
            if (n >= 0 && !(dir == 1 && client.sin_port == 0)) {
                d->in++;
                now = now_sec();
                int copies = 1;
                if (uniform() * 100 < c->loss) {
                    d->lost++, copies = 0;
                } else if (uniform() * 100 < c->dup) {
                    d->dup++, copies = 2;
                }
                for (int k = 0; k < copies; k++) {
                    double tx = c->rate_mbit > 0 ? n * 8 / (c->rate_mbit * 1e6) : 0;
                    while (d->count > 0 && d->ends[d->head] <= now)
                        d->head = (d->head + 1) % RING, d->count--;    /* sent onto the link: out of the queue */
                    if ((c->rate_mbit > 0 && d->count >= c->queue + 1) || nfl == MAXFLIGHT || d->count == RING) {
                        d->qdrop++;                    /* the queue is full (one is on the link, queue wait) */
                        continue;
                    }
                    double start = d->busy_until > now ? d->busy_until : now;
                    d->busy_until = start + tx;
                    d->ends[(d->head + d->count++) % RING] = d->busy_until;
                    double at = d->busy_until + c->delay_ms / 1000;
                    if (uniform() * 100 < c->reorder) {
                        at += 0.002 + 3 * tx;          /* held back: the next ones overtake it */
                        d->reordered++;
                    }
                    fl[nfl].at = at, fl[nfl].dir = dir, fl[nfl].n = (size_t)n;
                    memcpy(fl[nfl++].data, b, (size_t)n);
                }
            }
        }
        now = now_sec();
        for (int i = 0; i < nfl;) {                    /* deliver what is due, in the order it is due */
            int first = -1;
            for (int j = 0; j < nfl; j++)
                if (fl[j].at <= now && (first < 0 || fl[j].at < fl[first].at))
                    first = j;
            if (first < 0)
                break;
            struct sockaddr_in *to = fl[first].dir == 0 ? &dest : &client;
            sendto(fd, fl[first].data, fl[first].n, 0, (struct sockaddr *)to, sizeof *to);
            w[fl[first].dir].out++;
            fl[first] = fl[--nfl];
        }
    }
    if (!c->quiet)
        for (int k = 0; k < 2; k++)
            fprintf(stderr, "chan %-4s: %ld in, %ld out; %ld lost, %ld duplicated, %ld reordered, %ld dropped at a "
                    "full queue\n", w[k].name, w[k].in, w[k].out, w[k].lost, w[k].dup, w[k].reordered, w[k].qdrop);
    free(fl);
    close(fd);
}
