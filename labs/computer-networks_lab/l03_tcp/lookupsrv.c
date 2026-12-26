/* lookupsrv.c: the product-lookup server of Lab 3 (given), in one of three designs.
 *     ./lookupsrv PORT iterative|threads|epoll [DATA_DIR]
 * iterative serves one connection at a time, to its end; threads starts a thread for each connection (3.4); epoll
 * serves every connection from one thread with an event loop (3.5).
 */
#include "labutil.h"
#include "tcp.h"
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static void serve_iterative(int lfd) {
    char req[MAXMSG], rep[MAXMSG];
    for (;;) {
        int c = accept(lfd, NULL, NULL);
        if (c < 0)
            continue;
        ssize_t n;
        while ((n = msg_recv(c, req, sizeof req)) > 0) {
            size_t k = answer(req, (size_t)n, rep, sizeof rep);
            if (msg_send(c, rep, (uint32_t)k) < 0)
                break;
        }
        close(c);
    }
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s PORT iterative|threads|epoll [DATA_DIR]\n", argv[0]);
        return 2;
    }
    signal(SIGPIPE, SIG_IGN);                  /* a client that vanishes gives EPIPE, not the death of the server */
    if (answer_init(argc > 3 ? argv[3] : "../data") < 0)
        die("lookupsrv: cannot read the products");
    int lfd = tcp_listen(argv[1], 128);
    if (lfd < 0)
        die("lookupsrv: listen on port %s", argv[1]);
    if (strcmp(argv[2], "iterative") == 0)
        serve_iterative(lfd);
    else if (strcmp(argv[2], "threads") == 0)
        serve_threads(lfd);
    else if (strcmp(argv[2], "epoll") == 0)
        serve_epoll(lfd);
    die("lookupsrv: unknown design %s", argv[2]);
}
