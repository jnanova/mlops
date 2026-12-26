/* sensor.c: sends N readings of a made-up temperature sensor, one every 1/RATE seconds, as datagrams (given).
 *     ./sensor HOST PORT N RATE
 */
#include "labutil.h"
#include "netutil.h"
#include "udp.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc != 5) {
        fprintf(stderr, "usage: %s HOST PORT N RATE\n", argv[0]);
        return 2;
    }
    struct sockaddr_storage to;
    socklen_t tolen;
    int fd = net_udp(argv[1], argv[2], &to, &tolen);
    if (fd < 0)
        die("sensor: %s port %s", argv[1], argv[2]);
    long n = atol(argv[3]);
    double gap = 1.0 / atof(argv[4]), t0 = now_sec();
    for (long i = 0; i < n; i++) {
        struct reading r = {.seq = (uint32_t)i, .sensor = 7, .kind = 1,
                            .t_us = (uint64_t)((now_sec() - t0) * 1e6),
                            .value = 27.0f + 3.0f * (float)sin(i / 50.0)};
        uint8_t b[READING_BYTES];
        reading_encode(&r, b);
        if (sendto(fd, b, sizeof b, 0, (struct sockaddr *)&to, tolen) < 0)
            die("sensor: sendto");
        double next = t0 + (i + 1) * gap;
        if (next > now_sec())
            ms_sleep((next - now_sec()) * 1000);
    }
    printf("sensor: %ld readings sent\n", n);
    return 0;
}
