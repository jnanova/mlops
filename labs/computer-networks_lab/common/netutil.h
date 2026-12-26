/* netutil.h: the network helpers of the lab, given to every lab from Lab 4 on (Labs 2 and 3 write their own).
 *
 *   net_listen(port, backlog)      a TCP socket listening on every address of the host, IPv6 and IPv4 together where
 *                                  the kernel has IPv6 (else IPv4 only), with SO_REUSEADDR; -1 on error
 *   net_connect(host, port)        a TCP connection to host (a name or an address, IPv4 or IPv6) at port, trying each
 *                                  address of getaddrinfo in turn; -1 on error
 *   net_udp(host, port, &addr, &len)  a UDP socket; with host == NULL it is bound to port on every address (a
 *                                  server); else addr is filled with the address of host:port (a client)
 *   net_addr_str(sa, buf, size)    "10.0.0.2:8080" or "[fd00::2]:8080"
 *   frame_send(fd, buf, n)         one message on a stream: a 4-byte length in network byte order, then n bytes
 *   frame_recv(fd, buf, cap)       the next message into buf (at most cap bytes): its length; 0 at the end of the
 *                                  stream; -1 on an error, or when the message is longer than cap (errno EMSGSIZE)
 *   set_nonblock(fd)               O_NONBLOCK on
 *   ms_sleep(ms)                   sleeps for ms milliseconds
 *   cmp_double(a, b)               for qsort of doubles
 *   percentile(sorted, n, p)       the p-th percentile (0 to 100) of n sorted values, by the nearest-rank method
 */
#ifndef NETUTIL_H
#define NETUTIL_H
#include <stddef.h>
#include <stdint.h>
#include <sys/socket.h>
#include <sys/types.h>

int net_listen(int port, int backlog);
int net_connect(const char *host, const char *port);
int net_udp(const char *host, const char *port, struct sockaddr_storage *addr, socklen_t *len);
const char *net_addr_str(const struct sockaddr *sa, char *buf, size_t size);
int frame_send(int fd, const void *buf, uint32_t n);
ssize_t frame_recv(int fd, void *buf, size_t cap);
int set_nonblock(int fd);
void ms_sleep(double ms);
int cmp_double(const void *a, const void *b);
double percentile(const double *sorted, size_t n, double p);
#endif
