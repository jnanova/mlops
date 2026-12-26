/* tcp.c: Lab 3. Five steps: listening, connecting, messages on a stream, a server with a thread for each
 * connection, and a server with one thread and an epoll event loop. */
#include "tcp.h"
#include "labutil.h"
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netdb.h>
#include <pthread.h>
#include <stdlib.h>
#include <string.h>
#include <sys/epoll.h>
#include <sys/socket.h>
#include <unistd.h>

/* TODO 3.1: A listening socket */
int tcp_listen(const char *port, int backlog) {
    (void)port, (void)backlog;
    TODO("3.1");
}

/* TODO 3.2: Connecting */
int tcp_connect(const char *host, const char *port) {
    (void)host, (void)port;
    TODO("3.2");
}

/* TODO 3.3: Messages on a byte stream */
int msg_send(int fd, const void *buf, uint32_t n) {
    (void)fd, (void)buf, (void)n;
    TODO("3.3");
}

ssize_t msg_recv(int fd, void *buf, size_t cap) {
    (void)fd, (void)buf, (void)cap;
    TODO("3.3");
}

/* TODO 3.4: A thread for each connection */
void serve_threads(int lfd) {
    (void)lfd;
    TODO("3.4");
}

/* The state of one connection of the event loop: the bytes read and not yet used, and the bytes still to write. */
struct conn {
    int fd;
    char in[4 + MAXMSG];
    size_t in_len;
    char out[8192];
    size_t out_len, out_off;
};

/* Sends what is waiting in c->out; returns -1 if the connection failed. Gives up at EAGAIN (the socket buffer is
 * full): the event loop then waits for EPOLLOUT. */
static int flush_out(struct conn *c) {
    while (c->out_off < c->out_len) {
        ssize_t w = write(c->fd, c->out + c->out_off, c->out_len - c->out_off);
        if (w < 0)
            return (errno == EAGAIN || errno == EINTR) ? 0 : -1;
        c->out_off += (size_t)w;
    }
    c->out_len = c->out_off = 0;
    return 0;
}

static void set_nonblock_fd(int fd) { fcntl(fd, F_SETFL, fcntl(fd, F_GETFL) | O_NONBLOCK); }

/* TODO 3.5: One thread, many connections: the event loop */
void serve_epoll(int lfd) {
    (void)lfd, (void)flush_out, (void)set_nonblock_fd;
    TODO("3.5");
}
