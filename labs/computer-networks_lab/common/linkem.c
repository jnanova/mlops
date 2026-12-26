/* linkem.c: a link emulator in user space (given program of the lab; students read it, they do not write it).
 *
 * linkem joins two network interfaces, A and B, like a wire between two hosts, and gives the wire the properties
 * of a real link: a rate (bits a second), a one-way propagation delay, a queue in front of the link of a limited
 * size, random loss, and, if asked, the CoDel queue manager. Every frame that arrives on A leaves on B, and the
 * other way round, after it has waited in the queue, been sent at the rate and travelled for the delay.
 *
 *     linkem [options] IF_A IF_B
 *       --rate R      the rate of the link in Mbit/s (default 10)
 *       --delay D     the one-way propagation delay in ms (default 10)
 *       --queue Q     the queue holds at most Q frames in each direction; more are dropped at the tail (default 100)
 *       --loss P      each frame is lost with probability P percent (default 0), drawn from a seeded generator
 *       --codel       drop at the head with CoDel (RFC 8289: target 5 ms, interval 100 ms) instead of only at the tail
 *       --seed S      the seed of the loss generator (default 503)
 *       --log FILE    every 10 ms, one line: time (s), frames and bytes queued A->B and B->A, frames dropped so far
 *       --quiet       no summary at the end
 *
 * It runs until SIGINT or SIGTERM, then prints a summary of what it forwarded and dropped. It must run as root (it
 * opens packet sockets); lab/common/net2.sh starts it in the namespace "wire" between the hosts h1 and h2.
 *
 * The kernel has the same functions in its traffic control (tc qdisc netem and tbf, fq_codel); this program does
 * the job in about 400 lines that can be read, and it prints its queue, which the kernel does not.
 */
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <arpa/inet.h>
#include <errno.h>
#include <getopt.h>
#include <linux/if_packet.h>
#include <math.h>
#include <net/ethernet.h>
#include <net/if.h>
#include <poll.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

#define MAXFRAME 9216                  /* the largest frame accepted (jumbo frames included) */
#define NS 1000000000LL

typedef long long nsec;               /* a time in nanoseconds of CLOCK_MONOTONIC */

struct frame {
    nsec t_enq;                        /* when it joined the queue */
    nsec t_out;                        /* when it leaves the far end (after sending and the delay) */
    int len;
    unsigned char data[MAXFRAME];
};

struct fifo {                          /* a ring of frames */
    struct frame *f;
    int cap, head, n;
    long bytes;
};

struct dir {                           /* one direction of the link */
    const char *name;
    int in, out;                       /* the sockets: frames arrive on in, leave on out */
    struct fifo queue;                 /* waiting for the link */
    struct fifo wire;                  /* sent, travelling for the delay */
    nsec busy_until;                   /* the link is sending until then */
    long fwd, fwd_bytes, drop_tail, drop_loss, drop_codel, maxq;
    /* the state of CoDel (RFC 8289, section 5) */
    nsec first_above, drop_next;
    int dropping;
    unsigned count, lastcount;
};

static double rate_bps = 10e6;
static nsec delay_ns = 10 * 1000000LL;
static int qlimit = 100;
static double loss = 0.0;
static int use_codel = 0;
static unsigned long long rng = 503;
static volatile sig_atomic_t stop = 0;
static const nsec TARGET = 5 * 1000000LL, INTERVAL = 100 * 1000000LL;

static nsec now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (nsec)t.tv_sec * NS + t.tv_nsec;
}

static double uniform(void) {          /* xorshift64*: the same losses for the same seed */
    rng ^= rng >> 12, rng ^= rng << 25, rng ^= rng >> 27;
    return (double)((rng * 2685821657736338717ULL) >> 11) / 9007199254740992.0;
}

static void on_signal(int sig) {
    (void)sig;
    stop = 1;
}

static void fifo_init(struct fifo *q, int cap) {
    q->f = calloc((size_t)cap, sizeof *q->f);
    if (!q->f) {
        perror("calloc");
        exit(1);
    }
    q->cap = cap, q->head = 0, q->n = 0, q->bytes = 0;
}

static struct frame *fifo_tail(struct fifo *q) { return &q->f[(q->head + q->n) % q->cap]; }
static struct frame *fifo_head(struct fifo *q) { return q->n ? &q->f[q->head] : NULL; }

static void fifo_push(struct fifo *q) {
    q->bytes += fifo_tail(q)->len;
    q->n++;
}

static void fifo_pop(struct fifo *q) {
    q->bytes -= q->f[q->head].len;
    q->head = (q->head + 1) % q->cap;
    q->n--;
}

static int open_if(const char *name) {
    int ifindex = (int)if_nametoindex(name);
    if (ifindex == 0) {
        fprintf(stderr, "linkem: no interface %s\n", name);
        exit(1);
    }
    int fd = socket(AF_PACKET, SOCK_RAW, htons(ETH_P_ALL));
    if (fd < 0) {
        perror("linkem: socket(AF_PACKET) (run as root)");
        exit(1);
    }
    struct sockaddr_ll a = {.sll_family = AF_PACKET, .sll_protocol = htons(ETH_P_ALL), .sll_ifindex = ifindex};
    if (bind(fd, (struct sockaddr *)&a, sizeof a) < 0) {
        perror("linkem: bind");
        exit(1);
    }
    int one = 1;                       /* do not read back the frames that this program sends */
    if (setsockopt(fd, SOL_PACKET, PACKET_IGNORE_OUTGOING, &one, sizeof one) < 0) {
        perror("linkem: PACKET_IGNORE_OUTGOING");
        exit(1);
    }
    struct packet_mreq m = {.mr_ifindex = ifindex, .mr_type = PACKET_MR_PROMISC};
    setsockopt(fd, SOL_PACKET, PACKET_ADD_MEMBERSHIP, &m, sizeof m);
    int big = 4 << 20;
    setsockopt(fd, SOL_SOCKET, SO_RCVBUF, &big, sizeof big);
    setsockopt(fd, SOL_SOCKET, SO_SNDBUF, &big, sizeof big);
    return fd;
}

/* A frame has arrived on d->in: it is lost, or dropped at the tail of a full queue, or queued. */
static void arrive(struct dir *d, nsec t) {
    if (d->queue.n == d->queue.cap) {  /* cannot happen: the ring is larger than the limit */
        char junk[MAXFRAME];
        if (recv(d->in, junk, sizeof junk, MSG_DONTWAIT) > 0)
            d->drop_tail++;
        return;
    }
    struct frame *f = fifo_tail(&d->queue);
    ssize_t r = recv(d->in, f->data, MAXFRAME, MSG_DONTWAIT);
    if (r <= 0)
        return;
    if (loss > 0 && uniform() * 100.0 < loss) {
        d->drop_loss++;
        return;
    }
    if (d->queue.n >= qlimit) {
        d->drop_tail++;
        return;
    }
    f->len = (int)r;
    f->t_enq = t;
    fifo_push(&d->queue);
    if (d->queue.n > d->maxq)
        d->maxq = d->queue.n;
}

/* CoDel, RFC 8289 section 5.6: may the head frame be dropped? */
static int codel_ok_to_drop(struct dir *d, struct frame *f, nsec t) {
    nsec sojourn = t - f->t_enq;
    if (sojourn < TARGET || d->queue.bytes <= 1514) {
        d->first_above = 0;
        return 0;
    }
    if (d->first_above == 0) {
        d->first_above = t + INTERVAL;
        return 0;
    }
    return t >= d->first_above;
}

static nsec control_law(nsec t, unsigned count) { return t + (nsec)(INTERVAL / sqrt((double)count)); }

static void drop_head(struct dir *d) {
    fifo_pop(&d->queue);
    d->drop_codel++;
}

/* The head frame of the queue as CoDel would hand it to the link, or NULL (the queue is empty, or CoDel dropped). */
static struct frame *codel_dequeue(struct dir *d, nsec t) {
    struct frame *f = fifo_head(&d->queue);
    if (f == NULL) {
        d->first_above = 0;
        d->dropping = 0;
        return NULL;
    }
    int ok = codel_ok_to_drop(d, f, t);
    if (d->dropping) {
        if (!ok)
            d->dropping = 0;
        while (d->dropping && t >= d->drop_next) {
            drop_head(d);
            d->count++;
            f = fifo_head(&d->queue);
            if (f == NULL || !codel_ok_to_drop(d, f, t))
                d->dropping = 0;
            else
                d->drop_next = control_law(d->drop_next, d->count);
        }
    } else if (ok) {
        drop_head(d);
        f = fifo_head(&d->queue);
        ok = f ? codel_ok_to_drop(d, f, t) : 0;
        d->dropping = 1;
        unsigned delta = d->count - d->lastcount;
        d->count = (delta > 1 && t - d->drop_next < 16 * INTERVAL) ? delta : 1;
        d->drop_next = control_law(t, d->count);
        d->lastcount = d->count;
    }
    return fifo_head(&d->queue);
}

/* Moves frames from the queue onto the link while the link is free, and sends those whose delay is over. */
static void service(struct dir *d, nsec t) {
    while (d->busy_until <= t) {
        struct frame *f = use_codel ? codel_dequeue(d, t) : fifo_head(&d->queue);
        if (f == NULL)
            break;
        nsec start = d->busy_until > f->t_enq ? d->busy_until : f->t_enq;
        nsec tx = (nsec)(f->len * 8.0 / rate_bps * 1e9);
        d->busy_until = start + tx;
        struct frame *w = fifo_tail(&d->wire);
        if (d->wire.n == d->wire.cap) {          /* the wire is full: more than its capacity in flight */
            fifo_pop(&d->queue);
            d->drop_tail++;
            continue;
        }
        memcpy(w->data, f->data, (size_t)f->len);
        w->len = f->len;
        w->t_enq = f->t_enq;
        w->t_out = d->busy_until + delay_ns;
        fifo_push(&d->wire);
        fifo_pop(&d->queue);
    }
    struct frame *w;
    while ((w = fifo_head(&d->wire)) != NULL && w->t_out <= t) {
        if (send(d->out, w->data, (size_t)w->len, 0) == w->len) {
            d->fwd++;
            d->fwd_bytes += w->len;
        }
        fifo_pop(&d->wire);
    }
}

static nsec next_event(struct dir *d, nsec t) {
    nsec e = t + 50 * 1000000LL;       /* wake at least every 50 ms */
    if (d->queue.n > 0 && d->busy_until < e)
        e = d->busy_until;
    struct frame *w = fifo_head(&d->wire);
    if (w && w->t_out < e)
        e = w->t_out;
    return e;
}

static void usage(void) {
    fprintf(stderr, "usage: linkem [--rate MBIT] [--delay MS] [--queue FRAMES] [--loss PCT] [--codel] [--seed S] "
                    "[--log FILE] [--quiet] IF_A IF_B\n");
    exit(2);
}

int main(int argc, char **argv) {
    static struct option opts[] = {{"rate", 1, 0, 'r'},  {"delay", 1, 0, 'd'}, {"queue", 1, 0, 'q'},
                                   {"loss", 1, 0, 'l'},  {"codel", 0, 0, 'c'}, {"seed", 1, 0, 's'},
                                   {"log", 1, 0, 'L'},   {"quiet", 0, 0, 'Q'}, {0, 0, 0, 0}};
    const char *logpath = NULL;
    int quiet = 0, c;
    while ((c = getopt_long(argc, argv, "", opts, NULL)) != -1) {
        switch (c) {
        case 'r': rate_bps = atof(optarg) * 1e6; break;
        case 'd': delay_ns = (nsec)(atof(optarg) * 1e6); break;
        case 'q': qlimit = atoi(optarg); break;
        case 'l': loss = atof(optarg); break;
        case 'c': use_codel = 1; break;
        case 's': rng = strtoull(optarg, NULL, 10) | 1; break;
        case 'L': logpath = optarg; break;
        case 'Q': quiet = 1; break;
        default: usage();
        }
    }
    if (argc - optind != 2 || rate_bps <= 0 || qlimit < 1 || delay_ns < 0)
        usage();
    struct dir d[2] = {{.name = "A->B"}, {.name = "B->A"}};
    int a = open_if(argv[optind]), b = open_if(argv[optind + 1]);
    d[0].in = a, d[0].out = b, d[1].in = b, d[1].out = a;
    /* the wire holds what is in flight: rate x delay, in the smallest frames, and a margin */
    int wirecap = (int)(rate_bps * (double)delay_ns / 1e9 / (64 * 8)) + 4096;
    for (int i = 0; i < 2; i++) {
        fifo_init(&d[i].queue, qlimit + 1);
        fifo_init(&d[i].wire, wirecap);
    }
    struct sigaction sa = {.sa_handler = on_signal};
    sigaction(SIGINT, &sa, NULL);
    sigaction(SIGTERM, &sa, NULL);
    FILE *log = NULL;
    if (logpath && (log = fopen(logpath, "w")) == NULL) {
        perror(logpath);
        return 1;
    }
    if (log)
        fprintf(log, "t_s,q_ab,qbytes_ab,q_ba,qbytes_ba,drops_ab,drops_ba\n");
    fprintf(stderr, "linkem: %s <-> %s, %.3g Mbit/s, %.3g ms one way, queue %d frames%s, loss %.3g%%\n",
            argv[optind], argv[optind + 1], rate_bps / 1e6, delay_ns / 1e6, qlimit, use_codel ? " with CoDel" : "",
            loss);
    nsec t0 = now(), next_log = t0;
    struct pollfd p[2] = {{.fd = a, .events = POLLIN}, {.fd = b, .events = POLLIN}};
    while (!stop) {
        nsec t = now();
        for (int i = 0; i < 2; i++)
            service(&d[i], t);
        if (log && t >= next_log) {
            fprintf(log, "%.3f,%d,%ld,%d,%ld,%ld,%ld\n", (t - t0) / 1e9, d[0].queue.n, d[0].queue.bytes, d[1].queue.n,
                    d[1].queue.bytes, d[0].drop_tail + d[0].drop_loss + d[0].drop_codel,
                    d[1].drop_tail + d[1].drop_loss + d[1].drop_codel);
            next_log += 10 * 1000000LL;
        }
        nsec e = next_event(&d[0], t), e1 = next_event(&d[1], t);
        if (e1 < e)
            e = e1;
        if (log && next_log < e)
            e = next_log;
        nsec wait = e - now();
        if (wait < 0)
            wait = 0;
        struct timespec ts = {.tv_sec = wait / NS, .tv_nsec = wait % NS};
        int n = ppoll(p, 2, &ts, NULL);
        if (n < 0) {
            if (errno == EINTR)
                continue;
            perror("ppoll");
            break;
        }
        t = now();
        for (int i = 0; i < 2; i++)
            if (p[i].revents & POLLIN)
                for (int k = 0; k < 64; k++) {   /* read what has arrived, up to 64 frames */
                    int before = d[i].queue.n;
                    long lost = d[i].drop_loss + d[i].drop_tail;
                    arrive(&d[i], t);
                    if (d[i].queue.n == before && d[i].drop_loss + d[i].drop_tail == lost)
                        break;               /* nothing more to read */
                }
    }
    if (log)
        fclose(log);
    if (!quiet)
        for (int i = 0; i < 2; i++)
            fprintf(stderr, "linkem %s: %ld frames (%ld bytes) forwarded; dropped %ld at the tail, %ld lost, %ld by "
                            "CoDel; at most %ld queued\n",
                    d[i].name, d[i].fwd, d[i].fwd_bytes, d[i].drop_tail, d[i].drop_loss, d[i].drop_codel, d[i].maxq);
    return 0;
}
