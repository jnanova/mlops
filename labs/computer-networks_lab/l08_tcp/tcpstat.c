/* tcpstat.c: Lab 8. Five steps: a sample of TCP_INFO, the congestion control and the buffers of a socket, sending
 * while sampling, two small writes and a read (Nagle's algorithm), and a summary of the samples. */
#include "tcpstat.h"
#include "labutil.h"
#include "netutil.h"
#include <errno.h>
#include <fcntl.h>
#include <linux/tcp.h>                  /* struct tcp_info as the kernel has it now (glibc's copy is older) */
#include <math.h>
#include <netinet/in.h>
#include <poll.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

/* TODO 8.1: A sample of TCP_INFO */
int tcp_sample(int fd, double t0, struct sample *s) {
    (void)fd, (void)t0, (void)s;
    TODO("8.1");
}

/* TODO 8.2: Congestion control and buffers */
int tcp_tune(int fd, const char *cc, int sndbuf, int rcvbuf) {
    (void)fd, (void)cc, (void)sndbuf, (void)rcvbuf;
    TODO("8.2");
}

/* TODO 8.3: Sending, and sampling as it goes */
long send_logged(int fd, size_t bytes, FILE *log, int period_ms) {
    (void)fd, (void)bytes, (void)log, (void)period_ms;
    TODO("8.3");
}

/* TODO 8.4: Two small writes, then a read */
double rpc_two_writes(int fd, int nodelay, int n, double *lat) {
    (void)fd, (void)nodelay, (void)n, (void)lat;
    TODO("8.4");
}

/* TODO 8.5: What the samples say */
void summarise(const struct sample *s, int n, struct summary *m) {
    (void)s, (void)n, (void)m;
    TODO("8.5");
}
