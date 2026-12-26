/* nagle.c: requests written in two pieces (given), built on step 8.4.
 *     ./nagle server PORT                    answers each request (64 bytes) with a reply of 64 bytes, in one write
 *     ./nagle client HOST PORT N             N calls with Nagle's algorithm on, then N with it off (TCP_NODELAY)
 */
#include "tcpstat.h"
#include "labutil.h"
#include "netutil.h"
#include <pthread.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void *serve(void *arg) {
    int fd = (int)(intptr_t)arg;
    char req[REQ_HEAD + REQ_BODY], rep[REPLY];
    memset(rep, 'r', sizeof rep);
    while (io_read_full(fd, req, sizeof req) == (ssize_t)sizeof req && io_write_all(fd, rep, sizeof rep) == REPLY)
        ;
    close(fd);
    return NULL;
}

int main(int argc, char **argv) {
    signal(SIGPIPE, SIG_IGN);
    if (argc == 3 && strcmp(argv[1], "server") == 0) {
        int lfd = net_listen(atoi(argv[2]), 16);
        if (lfd < 0)
            die("nagle server: port %s", argv[2]);
        for (;;) {
            int fd = accept(lfd, NULL, NULL);
            pthread_t t;
            if (fd >= 0 && pthread_create(&t, NULL, serve, (void *)(intptr_t)fd) == 0)
                pthread_detach(t);
        }
    }
    if (argc != 5 || strcmp(argv[1], "client") != 0) {
        fprintf(stderr, "usage: %s server PORT | client HOST PORT N\n", argv[0]);
        return 2;
    }
    int n = atoi(argv[4]);
    double *lat = malloc((size_t)n * sizeof *lat);
    for (int nodelay = 0; nodelay <= 1; nodelay++) {
        int fd = net_connect(argv[2], argv[3]);
        if (fd < 0)
            die("nagle client: cannot connect");
        rpc_two_writes(fd, 1, 20, lat);                /* warm up: past the kernel's quick-ACK start */
        double med = rpc_two_writes(fd, nodelay, n, lat);
        qsort(lat, (size_t)n, sizeof *lat, cmp_double);
        printf("Nagle %-3s (TCP_NODELAY %d): median %.1f ms, p90 %.1f ms, max %.1f ms over %d calls\n",
               nodelay ? "off" : "on", nodelay, med, percentile(lat, (size_t)n, 90), lat[n - 1], n);
        close(fd);
    }
    free(lat);
    return 0;
}
