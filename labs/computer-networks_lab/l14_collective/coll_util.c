/* coll_util.c: the given parts of Lab 14: the connections between the ranks, running ranks as processes on one
 * machine, and the samples. */
#include "coll.h"
#include "labutil.h"
#include "netutil.h"
#include "product.h"
#include <arpa/inet.h>
#include <math.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>

int comm_listen(const char *host, int port) {
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons((uint16_t)port)};
    int fd = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    if (fd < 0 || inet_pton(AF_INET, host, &a.sin_addr) != 1)
        return -1;
    setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    if (bind(fd, (struct sockaddr *)&a, sizeof a) < 0 || listen(fd, COMM_MAX) < 0) {
        close(fd);
        return -1;
    }
    return fd;
}

int listen_port(int lfd) {
    struct sockaddr_in a;
    socklen_t al = sizeof a;
    getsockname(lfd, (struct sockaddr *)&a, &al);
    return ntohs(a.sin_port);
}

static void nodelay(int fd) {
    int one = 1;
    setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);   /* small messages go at once (see Lab 8) */
}

/* a connection to host:port, which says who we are: our rank and its kind (0 ring, 1 star) */
static int dial(const char *host, int port, int rank, int kind) {
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons((uint16_t)port)};
    if (inet_pton(AF_INET, host, &a.sin_addr) != 1)
        return -1;
    double end = now_sec() + 20;
    for (;;) {
        int fd = socket(AF_INET, SOCK_STREAM, 0);
        if (fd >= 0 && connect(fd, (struct sockaddr *)&a, sizeof a) == 0) {
            int32_t h[2] = {rank, kind};
            nodelay(fd);
            if (io_write_all(fd, h, sizeof h) == sizeof h)
                return fd;
        }
        if (fd >= 0)
            close(fd);
        if (now_sec() > end)
            return -1;
        ms_sleep(50);                                  /* not listening yet: it is still starting */
    }
}

int comm_init(struct comm *c, int rank, int size, int lfd, const char *const *hosts, const int *ports) {
    memset(c, 0, sizeof *c);
    c->rank = rank, c->size = size, c->left = c->right = -1;
    for (int r = 0; r < COMM_MAX; r++)
        c->star[r] = -1;
    if (size < 1 || size > COMM_MAX || rank < 0 || rank >= size)
        return -1;
    if (size == 1)
        return 0;
    int nx = (rank + 1) % size;
    if ((c->right = dial(hosts[nx], ports[nx], rank, 0)) < 0)
        return -1;
    if (rank != 0 && (c->star[0] = dial(hosts[0], ports[0], rank, 1)) < 0)
        return -1;
    int want = rank == 0 ? size : 1;                   /* the ring from the left; rank 0: and the star of every other */
    for (int k = 0; k < want; k++) {
        struct pollfd p = {.fd = lfd, .events = POLLIN};
        if (poll(&p, 1, 20000) <= 0)
            return -1;
        int fd = accept(lfd, NULL, NULL);
        int32_t h[2];
        if (fd < 0 || io_read_full(fd, h, sizeof h) != sizeof h)
            return -1;
        nodelay(fd);
        if (h[1] == 0 && c->left < 0)
            c->left = fd;
        else if (h[1] == 1 && rank == 0 && h[0] > 0 && h[0] < size && c->star[h[0]] < 0)
            c->star[h[0]] = fd;
        else
            return -1;
    }
    return 0;
}

void comm_close(struct comm *c) {
    if (c->left >= 0)
        close(c->left);
    if (c->right >= 0)
        close(c->right);
    for (int r = 0; r < COMM_MAX; r++)
        if (c->star[r] >= 0)
            close(c->star[r]);
    c->left = c->right = -1;
}

int comm_run_local(int size, int (*fn)(struct comm *, void *), void *arg) {
    int lfd[COMM_MAX], ports[COMM_MAX];
    const char *hosts[COMM_MAX];
    pid_t pid[COMM_MAX];
    if (size < 1 || size > COMM_MAX)
        return -1;
    for (int r = 0; r < size; r++) {                   /* every rank listens before any is started */
        if ((lfd[r] = comm_listen("127.0.0.1", 0)) < 0)
            return -1;
        ports[r] = listen_port(lfd[r]), hosts[r] = "127.0.0.1";
    }
    fflush(stdout), fflush(stderr);
    for (int r = 0; r < size; r++)
        if ((pid[r] = fork()) == 0) {
            for (int k = 0; k < size; k++)
                if (k != r)
                    close(lfd[k]);
            struct comm c;
            int rc = comm_init(&c, r, size, lfd[r], hosts, ports) == 0 ? fn(&c, arg) : 99;
            comm_close(&c);
            fflush(stdout);
            _exit(rc == 0 ? 0 : 1);
        }
    for (int r = 0; r < size; r++)
        close(lfd[r]);
    int bad = 0;
    for (int r = 0; r < size; r++) {
        int st;
        if (pid[r] < 0 || waitpid(pid[r], &st, 0) < 0 || !WIFEXITED(st) || WEXITSTATUS(st) != 0)
            bad++;
    }
    return bad ? -1 : 0;
}

struct sample *samples_load(const char *path, size_t *n) {
    size_t np;
    struct product *p = prod_load(path, &np);
    if (!p)
        return NULL;
    struct sample *s = malloc((np ? np : 1) * sizeof *s);
    size_t k = 0;
    for (size_t i = 0; s && i < np; i++) {
        float e = p[i].nutr[N_ENERGY], f = p[i].nutr[N_FAT], c = p[i].nutr[N_CARBS], pr = p[i].nutr[N_PROTEIN];
        if (!isfinite(e) || !isfinite(f) || !isfinite(c) || !isfinite(pr) || e <= 0 || e > 900 || f < 0 || c < 0 ||
            pr < 0 || f + c + pr > 100)
            continue;                                  /* not given, or not possible per 100 g */
        s[k++] = (struct sample){{f / 100, c / 100, pr / 100}, e / 100};
    }
    free(p);
    *n = k;
    return s;
}
