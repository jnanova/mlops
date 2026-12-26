/* netutil.c: the helpers of netutil.h. */
#include "netutil.h"
#include "labutil.h"
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <netdb.h>
#include <netinet/in.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <sys/uio.h>
#include <time.h>
#include <unistd.h>

int net_listen(int port, int backlog) {
    int one = 1, zero = 0;
    int fd = socket(AF_INET6, SOCK_STREAM, 0);          /* one socket for IPv6 and IPv4 where IPv6 exists */
    if (fd >= 0) {
        struct sockaddr_in6 a = {.sin6_family = AF_INET6, .sin6_port = htons((uint16_t)port),
                                 .sin6_addr = IN6ADDR_ANY_INIT};
        setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
        setsockopt(fd, IPPROTO_IPV6, IPV6_V6ONLY, &zero, sizeof zero);
        if (bind(fd, (struct sockaddr *)&a, sizeof a) == 0 && listen(fd, backlog) == 0)
            return fd;
        close(fd);
        return -1;
    }
    if (errno != EAFNOSUPPORT)
        return -1;
    fd = socket(AF_INET, SOCK_STREAM, 0);               /* a kernel without IPv6 */
    if (fd < 0)
        return -1;
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons((uint16_t)port),
                            .sin_addr.s_addr = htonl(INADDR_ANY)};
    setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    if (bind(fd, (struct sockaddr *)&a, sizeof a) == 0 && listen(fd, backlog) == 0)
        return fd;
    close(fd);
    return -1;
}

int net_connect(const char *host, const char *port) {
    struct addrinfo hints = {.ai_family = AF_UNSPEC, .ai_socktype = SOCK_STREAM}, *res, *ai;
    int rc = getaddrinfo(host, port, &hints, &res);
    if (rc != 0) {
        errno = EHOSTUNREACH;
        return -1;
    }
    int fd = -1;
    for (ai = res; ai != NULL; ai = ai->ai_next) {
        fd = socket(ai->ai_family, ai->ai_socktype, ai->ai_protocol);
        if (fd < 0)
            continue;
        if (connect(fd, ai->ai_addr, ai->ai_addrlen) == 0)
            break;
        int e = errno;
        close(fd);
        fd = -1;
        errno = e;
    }
    freeaddrinfo(res);
    return fd;
}

int net_udp(const char *host, const char *port, struct sockaddr_storage *addr, socklen_t *len) {
    struct addrinfo hints = {.ai_family = AF_UNSPEC, .ai_socktype = SOCK_DGRAM}, *res;
    if (host == NULL) {                                 /* a server: bound to port on every address */
        int one = 1, zero = 0, fd = socket(AF_INET6, SOCK_DGRAM, 0);
        if (fd >= 0) {
            struct sockaddr_in6 a = {.sin6_family = AF_INET6, .sin6_port = htons((uint16_t)atoi(port)),
                                     .sin6_addr = IN6ADDR_ANY_INIT};
            setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
            setsockopt(fd, IPPROTO_IPV6, IPV6_V6ONLY, &zero, sizeof zero);
            if (bind(fd, (struct sockaddr *)&a, sizeof a) == 0)
                return fd;
            close(fd);
            return -1;
        }
        fd = socket(AF_INET, SOCK_DGRAM, 0);
        if (fd < 0)
            return -1;
        struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons((uint16_t)atoi(port)),
                                .sin_addr.s_addr = htonl(INADDR_ANY)};
        setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
        if (bind(fd, (struct sockaddr *)&a, sizeof a) == 0)
            return fd;
        close(fd);
        return -1;
    }
    if (getaddrinfo(host, port, &hints, &res) != 0) {
        errno = EHOSTUNREACH;
        return -1;
    }
    int fd = socket(res->ai_family, SOCK_DGRAM, 0);
    if (fd >= 0 && addr != NULL) {
        memcpy(addr, res->ai_addr, res->ai_addrlen);
        *len = res->ai_addrlen;
    }
    freeaddrinfo(res);
    return fd;
}

const char *net_addr_str(const struct sockaddr *sa, char *buf, size_t size) {
    char ip[INET6_ADDRSTRLEN];
    if (sa->sa_family == AF_INET6) {
        const struct sockaddr_in6 *a = (const void *)sa;
        if (IN6_IS_ADDR_V4MAPPED(&a->sin6_addr))          /* an IPv4 client of a dual-stack socket */
            inet_ntop(AF_INET, &a->sin6_addr.s6_addr[12], ip, sizeof ip), snprintf(buf, size, "%s:%u", ip, ntohs(a->sin6_port));
        else
            inet_ntop(AF_INET6, &a->sin6_addr, ip, sizeof ip), snprintf(buf, size, "[%s]:%u", ip, ntohs(a->sin6_port));
    } else {
        const struct sockaddr_in *a = (const void *)sa;
        inet_ntop(AF_INET, &a->sin_addr, ip, sizeof ip);
        snprintf(buf, size, "%s:%u", ip, ntohs(a->sin_port));
    }
    return buf;
}

int frame_send(int fd, const void *buf, uint32_t n) {
    uint32_t len = htonl(n);
    /* the length and the data in one system call, so in one segment when they fit: written apart, the second small
     * write would wait for the ACK of the first (Nagle's algorithm), which the peer delays (Lab 8) */
    struct iovec v[2] = {{.iov_base = &len, .iov_len = 4}, {.iov_base = (void *)buf, .iov_len = n}};
    ssize_t w;
    do
        w = writev(fd, v, 2);
    while (w < 0 && errno == EINTR);
    if (w < 0)
        return -1;
    if ((size_t)w < 4) {                                /* a short write: the rest the slow way */
        if (io_write_all(fd, (char *)&len + w, 4 - (size_t)w) != 4 - w || io_write_all(fd, buf, n) != (ssize_t)n)
            return -1;
    } else if ((size_t)w < 4 + (size_t)n) {
        size_t done = (size_t)w - 4;
        if (io_write_all(fd, (const char *)buf + done, n - done) != (ssize_t)(n - done))
            return -1;
    }
    return 0;
}

ssize_t frame_recv(int fd, void *buf, size_t cap) {
    uint32_t len;
    ssize_t r = io_read_full(fd, &len, 4);
    if (r == 0)
        return 0;                                       /* the stream has ended between messages */
    if (r != 4) {
        if (r >= 0)
            errno = EPROTO;                             /* ended in the middle of a length */
        return -1;
    }
    len = ntohl(len);
    if (len > cap) {
        errno = EMSGSIZE;
        return -1;
    }
    r = io_read_full(fd, buf, len);
    if (r != (ssize_t)len) {
        if (r >= 0)
            errno = EPROTO;
        return -1;
    }
    return (ssize_t)len;
}

int set_nonblock(int fd) {
    int fl = fcntl(fd, F_GETFL);
    return fl < 0 ? -1 : fcntl(fd, F_SETFL, fl | O_NONBLOCK);
}

void ms_sleep(double ms) {
    struct timespec t = {.tv_sec = (time_t)(ms / 1000), .tv_nsec = (long)(fmod(ms, 1000.0) * 1e6)};
    while (nanosleep(&t, &t) != 0 && errno == EINTR)
        ;
}

int cmp_double(const void *a, const void *b) {
    double x = *(const double *)a, y = *(const double *)b;
    return (x > y) - (x < y);
}

double percentile(const double *sorted, size_t n, double p) {
    if (n == 0)
        return NAN;
    size_t k = (size_t)ceil(p / 100.0 * (double)n);    /* nearest rank: the k-th smallest, k from 1 */
    if (k < 1)
        k = 1;
    if (k > n)
        k = n;
    return sorted[k - 1];
}
