/* httpd.c: the HTTP/1.1 server of Lab 4 (given): a thread for each connection, each running handle_conn (4.4).
 *     ./httpd PORT [ROOT]          (ROOT, the folder of the files, defaults to www)
 * GET /api/product/CODE gives a product as JSON; GET /api/stream streams tokens; any other GET a file of ROOT.
 */
#include "http.h"
#include "labutil.h"
#include "netutil.h"
#include <pthread.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/socket.h>

static const char *ROOT = "www";

static void *conn(void *arg) {
    handle_conn((int)(intptr_t)arg, ROOT);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: %s PORT [ROOT]\n", argv[0]);
        return 2;
    }
    if (argc > 2)
        ROOT = argv[2];
    signal(SIGPIPE, SIG_IGN);
    int lfd = net_listen(atoi(argv[1]), 128);
    if (lfd < 0)
        die("httpd: port %s", argv[1]);
    for (;;) {
        int c = accept(lfd, NULL, NULL);
        pthread_t t;
        if (c >= 0 && pthread_create(&t, NULL, conn, (void *)(intptr_t)c) == 0)
            pthread_detach(t);
    }
}
