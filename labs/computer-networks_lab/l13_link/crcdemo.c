/* crcdemo.c: how fast the two CRCs of step 13.1 are, and which errors the FCS of Ethernet catches (given).
 *
 *     ./crcdemo [MB]
 *
 * Part 1 times crc32_bitwise and crc32_fast on MB megabytes (default 64; the bitwise one on an eighth of that).
 * Part 2 damages a frame of 1518 bytes in five ways, many times each, and counts the damaged frames that the FCS
 * misses (eth_fcs_ok says 1); for comparison it counts those that the Internet checksum of IP, TCP and UDP (a sum
 * of 16-bit words) would miss too. */
#include "link.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint8_t frame[1518], bad[1518];

/* the Internet checksum's sum of the frame (FCS left out): the same sum means the checksum misses the damage */
static uint16_t inet_sum(const uint8_t *b, size_t n) {
    uint32_t s = 0;
    for (size_t i = 0; i + 1 < n; i += 2)
        s += (uint32_t)(b[i] << 8 | b[i + 1]);
    while (s >> 16)
        s = (s & 0xffff) + (s >> 16);
    return (uint16_t)(s == 0xffff ? 0 : s);            /* in ones' complement, 0xffff and 0 are the same number */
}

static void flip(uint8_t *b, long bit) { b[bit / 8] ^= (uint8_t)(1 << bit % 8); }

static long rnd(long n) { return (long)(((unsigned long)rand() << 16 ^ (unsigned long)rand()) % (unsigned long)n); }

static void row(const char *what, long tries, long fcs_miss, long sum_miss) {
    printf("  %-38s %8ld %11ld %11ld\n", what, tries, fcs_miss, sum_miss);
}

int main(int argc, char **argv) {
    long mb = argc > 1 ? atol(argv[1]) : 64;
    size_t big = (size_t)mb << 20;
    uint8_t *buf = malloc(big);
    if (!buf)
        return 1;
    srand(13);
    for (size_t i = 0; i < big; i++)
        buf[i] = (uint8_t)rand();
    printf("== 1. speed\n");
    double t = now_sec();
    uint32_t c1 = crc32_bitwise(buf, big / 8);
    double bw = (double)(big / 8) / (now_sec() - t) / 1e6;
    t = now_sec();
    uint32_t c2 = crc32_fast(buf, big / 8);
    crc32_fast(buf, big);
    double fw = (double)(big / 8 + big) / (now_sec() - t) / 1e6;
    printf("  crc32_bitwise %6.0f MB/s, crc32_fast %6.0f MB/s (the same CRC: %s)\n", bw, fw, c1 == c2 ? "yes" : "NO");
    printf("  a link of 100 Gbit/s brings 12,500 MB/s: the NIC computes the FCS in hardware\n");
    free(buf);

    printf("== 2. damaged frames of 1518 bytes that are not caught\n");
    printf("  %-38s %8s %11s %11s\n", "damage", "frames", "FCS misses", "sum misses");
    uint8_t data[1500];
    for (int i = 0; i < 1500; i++)
        data[i] = (uint8_t)rand();
    static const uint8_t to[6] = {2, 0, 0, 0, 1, 2}, from[6] = {2, 0, 0, 0, 1, 1};
    eth_build(frame, to, from, 0x0800, data, 1500);
    uint16_t sum0 = inet_sum(frame, 1514);
    long bits = 1518 * 8, fm = 0, sm = 0, n = 0;
    for (long b = 0; b < bits; b++) {                  /* a: every single bit */
        memcpy(bad, frame, sizeof bad);
        flip(bad, b);
        fm += eth_fcs_ok(bad, 1518), sm += b < 1514 * 8 && inet_sum(bad, 1514) == sum0, n++;
    }
    row("a. every one-bit error", n, fm, sm);
    fm = sm = n = 0;
    for (int k = 0; k < 200000; k++, n++) {            /* b: two bits anywhere */
        memcpy(bad, frame, sizeof bad);
        long x = rnd(1514 * 8), y;
        do
            y = rnd(1514 * 8);
        while (y == x);
        flip(bad, x), flip(bad, y);
        fm += eth_fcs_ok(bad, 1518), sm += inet_sum(bad, 1514) == sum0;
    }
    row("b. two bits, anywhere", n, fm, sm);
    fm = sm = n = 0;
    for (int k = 0; k < 200000; k++, n++) {            /* c: a burst of up to 32 bits */
        memcpy(bad, frame, sizeof bad);
        long len = 2 + rnd(31), at = rnd(1514 * 8 - len);
        for (long i = 0; i < len; i++)
            if (i == 0 || i == len - 1 || rand() % 2)
                flip(bad, at + i);
        fm += eth_fcs_ok(bad, 1518), sm += inet_sum(bad, 1514) == sum0;
    }
    row("c. a burst of 2 to 32 bits", n, fm, sm);
    fm = sm = n = 0;
    for (int k = 0; k < 200000; k++) {                 /* d: two 16-bit words change places */
        memcpy(bad, frame, sizeof bad);
        long x = 2 * rnd(757), y = 2 * rnd(757);
        if (bad[x] == bad[y] && bad[x + 1] == bad[y + 1])
            continue;                                  /* the same words: no damage at all */
        uint8_t t0 = bad[x], t1 = bad[x + 1];
        bad[x] = bad[y], bad[x + 1] = bad[y + 1], bad[y] = t0, bad[y + 1] = t1;
        fm += eth_fcs_ok(bad, 1518), sm += inet_sum(bad, 1514) == sum0, n++;
    }
    row("d. two 16-bit words change places", n, fm, sm);
    fm = sm = n = 0;
    for (int k = 0; k < 200000; k++, n++) {            /* e: a run of bytes replaced by noise */
        memcpy(bad, frame, sizeof bad);
        long len = 5 + rnd(60), at = rnd(1514 - len);
        for (long i = 0; i < len; i++)
            bad[at + i] = (uint8_t)rand();
        fm += eth_fcs_ok(bad, 1518), sm += inet_sum(bad, 1514) == sum0;
    }
    row("e. 5 to 64 bytes replaced by noise", n, fm, sm);
    printf("  (the CRC-32 is certain to catch a to c; of random damage such as e it misses about 1 in 2^32)\n");
    return 0;
}
