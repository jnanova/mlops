/* tcp.h: Lab 3, a product-lookup server over TCP. */
#ifndef TCP_H
#define TCP_H
#include <stddef.h>
#include <stdint.h>
#include <sys/types.h>

int tcp_listen(const char *port, int backlog);                     /* 3.1: -1 on error */
int tcp_connect(const char *host, const char *port);               /* 3.2: -1 on error */
int msg_send(int fd, const void *buf, uint32_t n);                 /* 3.3: 0, or -1 */
ssize_t msg_recv(int fd, void *buf, size_t cap);                   /* 3.3: length, 0 at the end, -1 on error */
void serve_threads(int lfd);                                       /* 3.4: never returns */
void serve_epoll(int lfd);                                         /* 3.5: never returns */

/* given (answer.c): the answer to a request, which is a barcode; answer_init loads the products of DATA_DIR */
enum { MAXMSG = 512 };
int answer_init(const char *data_dir);
size_t answer(const char *req, size_t n, char *out, size_t cap);
#endif
