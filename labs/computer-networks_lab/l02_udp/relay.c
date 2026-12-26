/* relay.c: a lossy UDP relay (given; Lab 7 has a fuller one, chan, which also delays and limits the rate). It
 * listens on a port of 127.0.0.1, sends every datagram on to DEST, and sends the replies back to whoever sent
 * last; on the way, in both directions, a datagram may be lost, duplicated or held back and sent after the next
 * one (reordered), each with its own probability, drawn from a seeded generator, so that a run can be repeated
 * exactly.
 *     ./relay LISTEN_PORT DEST_HOST DEST_PORT [--loss P] [--dup P] [--reorder P] [--seed S]   (P in percent)
 * On SIGINT or SIGTERM it prints what it did and stops.
 */
#include "labutil.h"
#include "netutil.h"
#include <getopt.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static volatile sig_atomic_t stop;
static unsigned long long rng = 7;
static double p_loss, p_dup, p_reorder;

static void on_signal(int s) { (void)s; stop = 1; }

static double uniform(void) {
    rng ^= rng >> 12, rng ^= rng << 25, rng ^= rng >> 27;
    return (double)((rng * 2685821657736338717ULL) >> 11) / 9007199254740992.0;
}

struct way {                            /* one direction */
    const char *name;
    long in, out, lost, dup, reordered;
    char held[65536];
    ssize_t held_len;                   /* 0: nothing held */
    double held_at;
};

static void emit(int fd, const struct sockaddr *to, socklen_t tolen, const char *b, size_t n) {
    if (to)
        sendto(fd, b, n, 0, to, tolen);
    else
        send(fd, b, n, 0);
}

static void pass(struct way *w, int fd, const struct sockaddr *to, socklen_t tolen, const char *b, ssize_t n) {
    w->in++;
    if (uniform() * 100 < p_loss) {
        w->lost++;
        return;
    }
    if (w->held_len == 0 && uniform() * 100 < p_reorder) {     /* hold it: it will follow the next one */
        memcpy(w->held, b, (size_t)n);
        w->held_len = n;
        w->held_at = now_sec();
        w->reordered++;
        return;
    }
    emit(fd, to, tolen, b, (size_t)n), w->out++;
    if (uniform() * 100 < p_dup)
        emit(fd, to, tolen, b, (size_t)n), w->out++, w->dup++;
    if (w->held_len) {
        emit(fd, to, tolen, w->held, (size_t)w->held_len), w->out++;
        w->held_len = 0;
    }
}

int main(int argc, char **argv) {
    static struct option opts[] = {{"loss", 1, 0, 'l'}, {"dup", 1, 0, 'd'}, {"reorder", 1, 0, 'r'},
                                   {"seed", 1, 0, 's'}, {0, 0, 0, 0}};
    int c;
    while ((c = getopt_long(argc, argv, "", opts, NULL)) != -1) {
        if (c == 'l') p_loss = atof(optarg);
        else if (c == 'd') p_dup = atof(optarg);
        else if (c == 'r') p_reorder = atof(optarg);
        else if (c == 's') rng = strtoull(optarg, NULL, 10) * 2 + 1;
        else return 2;
    }
    if (argc - optind != 3) {
        fprintf(stderr, "usage: relay LISTEN_PORT DEST_HOST DEST_PORT [--loss P] [--dup P] [--reorder P] [--seed S]\n");
        return 2;
    }
    struct sockaddr_storage dest;
    socklen_t destlen;
    int up = net_udp(argv[optind + 1], argv[optind + 2], &dest, &destlen);
    int down = net_udp(NULL, argv[optind], NULL, NULL);
    if (up < 0 || down < 0 || connect(up, (struct sockaddr *)&dest, destlen) < 0)
        die("relay: sockets");
    struct sigaction sa = {.sa_handler = on_signal};
    sigaction(SIGINT, &sa, NULL);
    sigaction(SIGTERM, &sa, NULL);
    struct way fwd = {.name = "to server"}, back = {.name = "to client"};
    struct sockaddr_storage client;
    socklen_t clen = 0;
    char buf[65536];
    struct pollfd p[2] = {{.fd = down, .events = POLLIN}, {.fd = up, .events = POLLIN}};
    while (!stop) {
        int n = poll(p, 2, 20);
        double t = now_sec();
        if (fwd.held_len && t - fwd.held_at > 0.05)            /* nothing followed: send the held one now */
            send(up, fwd.held, (size_t)fwd.held_len, 0), fwd.out++, fwd.held_len = 0;
        if (back.held_len && clen && t - back.held_at > 0.05)
            sendto(down, back.held, (size_t)back.held_len, 0, (struct sockaddr *)&client, clen), back.out++,
                back.held_len = 0;
        if (n <= 0)
            continue;
        if (p[0].revents & POLLIN) {
            socklen_t l = sizeof client;
            ssize_t r = recvfrom(down, buf, sizeof buf, 0, (struct sockaddr *)&client, &l);
            if (r >= 0) {
                clen = l;
                pass(&fwd, up, NULL, 0, buf, r);
            }
        }
        if (p[1].revents & POLLIN) {
            ssize_t r = recv(up, buf, sizeof buf, 0);
            if (r >= 0 && clen)
                pass(&back, down, (struct sockaddr *)&client, clen, buf, r);
        }
    }
    struct way *w[2] = {&fwd, &back};
    for (int i = 0; i < 2; i++)
        fprintf(stderr, "relay %-9s: %ld in, %ld out (%ld lost, %ld duplicated, %ld reordered)\n", w[i]->name,
                w[i]->in, w[i]->out, w[i]->lost, w[i]->dup, w[i]->reordered);
    return 0;
}
