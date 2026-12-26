/* test_udp.c: the tests of Lab 2 (make test), on the loopback interface. */
#include "labtest.h"
#include "labutil.h"
#include "netutil.h"
#include "udp.h"
#include <arpa/inet.h>
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <unistd.h>

static struct rx_stats S;

/* a server for 2.4: drops the first request it gets, answers the second with a reply to an old id first, then with
 * the right one; then answers every request at once */
static void flaky_server(int fd) {
    char b[256];
    struct sockaddr_storage from;
    socklen_t fl = sizeof from;
    recvfrom(fd, b, sizeof b, 0, (struct sockaddr *)&from, &fl);                  /* dropped */
    for (;;) {
        fl = sizeof from;
        ssize_t r = recvfrom(fd, b, sizeof b, 0, (struct sockaddr *)&from, &fl);
        if (r < 4)
            continue;
        char old[8] = "OLD!late";
        sendto(fd, old, sizeof old, 0, (struct sockaddr *)&from, fl);             /* a late reply, wrong id */
        b[r] = '!';
        sendto(fd, b, (size_t)r + 1, 0, (struct sockaddr *)&from, fl);
    }
}

int main(void) {
    SECTION("2.1 udp_server");
    int fd = udp_server("0");                          /* port 0: the kernel picks a free port */
    CHECK(fd >= 0);
    struct sockaddr_storage me;
    socklen_t ml = sizeof me;
    CHECK(getsockname(fd, (struct sockaddr *)&me, &ml) == 0);
    int type = 0;
    socklen_t tl = sizeof type;
    CHECK(getsockopt(fd, SOL_SOCKET, SO_TYPE, &type, &tl) == 0 && type == SOCK_DGRAM);
    int port = ntohs(me.ss_family == AF_INET6 ? ((struct sockaddr_in6 *)&me)->sin6_port
                                               : ((struct sockaddr_in *)&me)->sin_port);
    CHECK(port > 0);
    char ps[16];
    snprintf(ps, sizeof ps, "%d", port);
    CHECK(udp_server(ps) < 0);                         /* the port is taken now */

    SECTION("2.2 reading_encode and reading_decode");
    struct reading r = {.seq = 0x01020304, .sensor = 7, .kind = 2, .t_us = 0x0102030405060708ULL, .value = 1.5f};
    uint8_t b[READING_BYTES];
    CHECK_INT(reading_encode(&r, b), 20);
    const uint8_t want[20] = {1, 2, 3, 4, 0, 7, 0, 2, 1, 2, 3, 4, 5, 6, 7, 8, 0x3f, 0xc0, 0, 0};
    CHECK(memcmp(b, want, 20) == 0);                   /* big-endian on the wire, on any machine */
    struct reading back;
    CHECK_INT(reading_decode(b, 20, &back), 0);
    CHECK_INT(back.seq, 0x01020304);
    CHECK_INT(back.sensor, 7);
    CHECK_INT(back.kind, 2);
    CHECK(back.t_us == 0x0102030405060708ULL);
    CHECK_NEAR(back.value, 1.5, 0);
    CHECK_INT(reading_decode(b, 19, &back), -1);
    CHECK_INT(reading_decode(b, 21, &back), -1);
    r.value = -27.25f;
    reading_encode(&r, b);
    reading_decode(b, 20, &back);
    CHECK_NEAR(back.value, -27.25, 0);

    SECTION("2.3 stats_add and stats_lost");
    stats_init(&S);
    uint32_t seqs[] = {0, 1, 2, 4, 3, 3, 7, 5, 9};     /* 6 and 8 never come; 3 twice; 3 and 5 late */
    for (size_t i = 0; i < sizeof seqs / sizeof seqs[0]; i++)
        stats_add(&S, seqs[i]);
    CHECK_INT(S.received, 9);
    CHECK_INT(S.distinct, 8);
    CHECK_INT(S.duplicates, 1);
    CHECK_INT(S.reordered, 2);
    CHECK_INT(S.highest, 9);
    CHECK_INT(stats_lost(&S), 2);
    stats_init(&S);
    CHECK_INT(stats_lost(&S), 0);
    stats_add(&S, 5);
    CHECK_INT(stats_lost(&S), 5);                      /* 0 to 4 are missing so far */

    SECTION("2.4 udp_request");
    pid_t pid = fork();
    if (pid == 0) {
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        flaky_server(fd);
        _exit(0);
    }
    struct sockaddr_in to = {.sin_family = AF_INET, .sin_port = htons((uint16_t)port)};
    inet_pton(AF_INET, "127.0.0.1", &to.sin_addr);
    int c = socket(AF_INET, SOCK_DGRAM, 0);
    char req[8] = "ID01ping", rep[64];
    int attempts = 0;
    double t0 = now_sec();
    ssize_t n = udp_request(c, (struct sockaddr *)&to, sizeof to, req, 8, rep, sizeof rep, 50, 4, &attempts);
    double t = now_sec() - t0;
    CHECK_INT(n, 9);                                   /* "ID01ping!": the late "OLD!" reply was skipped */
    CHECK(n == 9 && memcmp(rep, "ID01ping!", 9) == 0);
    CHECK_INT(attempts, 2);
    CHECK(t >= 0.045 && t < 0.5);                      /* one time-out of 50 ms, then the answer */
    memcpy(req, "ID02", 4);
    n = udp_request(c, (struct sockaddr *)&to, sizeof to, req, 8, rep, sizeof rep, 50, 4, &attempts);
    CHECK_INT(attempts, 1);
    kill(pid, SIGKILL);
    waitpid(pid, NULL, 0);
    memcpy(req, "ID03", 4);                            /* no server now: 4 tries, 10 + 20 + 40 + 80 ms */
    t0 = now_sec();
    n = udp_request(c, (struct sockaddr *)&to, sizeof to, req, 8, rep, sizeof rep, 10, 4, &attempts);
    t = now_sec() - t0;
    CHECK_INT(n, -1);
    CHECK_INT(errno, ETIMEDOUT);
    CHECK_INT(attempts, 4);
    CHECK(t >= 0.14 && t < 0.6);
    close(c);
    close(fd);
    return report("test_udp");
}
