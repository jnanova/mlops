/* calls.c: Lab 6. Five steps: a connection made within a time, a call finished by a deadline, the back-off between
 * attempts, the call tried again, and a hedged call to two servers. */
#include "calls.h"
#include "labutil.h"
#include "netutil.h"
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <netdb.h>
#include <poll.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

/* TODO 6.1: A connection made within a time */
int connect_timeout(const char *host, const char *port, int ms) {
    (void)host, (void)port, (void)ms;
    TODO("6.1");
}

/* TODO 6.2: A call finished by a deadline */
ssize_t read_by(int fd, void *buf, size_t n, double deadline) {
    (void)fd, (void)buf, (void)n, (void)deadline;
    TODO("6.2");
}

ssize_t recv_frame_by(int fd, char *buf, size_t cap, double deadline) {
    (void)fd, (void)buf, (void)cap, (void)deadline;
    TODO("6.2");
}

ssize_t call_deadline(struct target *t, const char *req, char *resp, size_t cap, double deadline) {
    (void)t, (void)req, (void)resp, (void)cap, (void)deadline;
    TODO("6.2");
}

/* TODO 6.3: Back-off with jitter */
double backoff_ms(int attempt, double base_ms, double cap_ms, unsigned *seed) {
    (void)attempt, (void)base_ms, (void)cap_ms, (void)seed;
    TODO("6.3");
}

/* TODO 6.4: Trying again */
ssize_t call_retry(struct target *t, const char *req, char *resp, size_t cap, struct policy *p, int *attempts) {
    (void)t, (void)req, (void)resp, (void)cap, (void)p, (void)attempts;
    TODO("6.4");
}

/* TODO 6.5: A hedged call */
ssize_t call_hedged(struct target *a, struct target *b, const char *req, char *resp, size_t cap, double hedge_ms,
                    double deadline_ms, int *which, int *sent) {
    (void)a, (void)b, (void)req, (void)resp, (void)cap, (void)hedge_ms, (void)deadline_ms, (void)which, (void)sent;
    TODO("6.5");
}
