/* calls.h: Lab 6, calls that fail: time-outs, retries with back-off, and hedged requests. */
#ifndef CALLS_H
#define CALLS_H
#include <stddef.h>
#include <sys/types.h>

struct target {                         /* a server, and the connection to it kept open between calls */
    const char *host, *port;
    int fd;                             /* -1 when there is none: the next call connects */
};

struct policy {                         /* how hard call_retry tries */
    int tries;                          /* attempts at most, the first included */
    double attempt_ms;                  /* the time-out of one attempt */
    double deadline_ms;                 /* all the attempts and the waits between them end by then */
    double base_ms, cap_ms;             /* the back-off: up to base_ms * 2^attempt, never more than cap_ms */
    unsigned seed;                      /* for the jitter of the back-off */
};

/* 6.1 A TCP connection to host:port made within ms milliseconds: a blocking socket, or -1 (errno ETIMEDOUT, or
 * the error of the connection, such as ECONNREFUSED) */
int connect_timeout(const char *host, const char *port, int ms);
/* 6.2 Reads exactly n bytes before the time deadline (seconds, as now_sec gives): n, 0 if the peer closed first,
 * -1 on an error or at the deadline (errno ETIMEDOUT) */
ssize_t read_by(int fd, void *buf, size_t n, double deadline);
/* 6.2 One frame (netutil's framing: a 4-byte length, then the bytes) read before the deadline, as a string: its
 * length, or -1 (errno ETIMEDOUT, EMSGSIZE if it does not fit in cap with a NUL, ECONNRESET if the peer closed) */
ssize_t recv_frame_by(int fd, char *buf, size_t cap, double deadline);
/* 6.2 One call, finished by deadline: the request as one frame, the reply as one frame (netutil's framing). It
 * uses t->fd, or connects first. The length of the reply in resp, or -1; on any failure t->fd is closed (a late
 * reply must not be read as the reply to the next call) and set to -1. */
ssize_t call_deadline(struct target *t, const char *req, char *resp, size_t cap, double deadline);
/* 6.3 The wait before attempt+1, with full jitter: a random time in [0, min(cap_ms, base_ms * 2^attempt)) */
double backoff_ms(int attempt, double base_ms, double cap_ms, unsigned *seed);
/* 6.4 The call, tried again after a failure as p says. The reply's length or -1; *attempts is how many were made */
ssize_t call_retry(struct target *t, const char *req, char *resp, size_t cap, struct policy *p, int *attempts);
/* 6.5 The call to a; if no reply came within hedge_ms, the same call to b as well; the first reply wins and the
 * other connection is closed. The reply's length or -1 (at deadline_ms); *which is 0 (a) or 1 (b), *sent 1 or 2 */
ssize_t call_hedged(struct target *a, struct target *b, const char *req, char *resp, size_t cap, double hedge_ms,
                    double deadline_ms, int *which, int *sent);

/* given (tail.c): the server of the lab, whose replies are mostly fast and sometimes very slow */
struct tail_cfg {
    double slow_pct, stall_pct, drop_pct;     /* the share of requests that are slow, stall, or lose the connection */
    double slow_ms, stall_ms;                 /* how long a slow and a stalled request take (about) */
    unsigned seed;
};
void tail_serve(int lfd, const struct tail_cfg *c);   /* serves for ever, a thread for each connection */
#endif
