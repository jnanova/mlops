/* lookup.c: looks barcodes up with udp_request (2.4): a time-out of 100 ms, doubled on each of at most 5 tries.
 *     ./lookup HOST PORT CODE...
 * For each code: the tries, the time and the answer.
 */
#include "labutil.h"
#include "netutil.h"
#include "udp.h"
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: %s HOST PORT CODE...\n", argv[0]);
        return 2;
    }
    struct sockaddr_storage to;
    socklen_t tolen;
    int fd = net_udp(argv[1], argv[2], &to, &tolen);
    if (fd < 0)
        die("lookup: %s port %s", argv[1], argv[2]);
    int failed = 0;
    for (int i = 3; i < argc; i++) {
        char req[64], rep[512];
        uint32_t id = (uint32_t)i * 1000003u;
        memcpy(req, &id, 4);
        size_t len = strlen(argv[i]);
        if (len > sizeof req - 4)
            len = sizeof req - 4;
        memcpy(req + 4, argv[i], len);
        int attempts;
        double t0 = now_sec();
        ssize_t r = udp_request(fd, (struct sockaddr *)&to, tolen, req, 4 + len, rep, sizeof rep - 1, 100, 5,
                                &attempts);
        double ms = (now_sec() - t0) * 1000;
        if (r < 0) {
            printf("%-14s  no answer after %d tries (%.0f ms)\n", argv[i], attempts, ms);
            failed++;
            continue;
        }
        rep[r] = '\0';
        printf("%-14s  %d %-5s %6.1f ms  %s\n", argv[i], attempts, attempts == 1 ? "try" : "tries", ms, rep + 4);
    }
    printf("lookup: %d of %d without an answer\n", failed, argc - 3);
    return 0;
}
