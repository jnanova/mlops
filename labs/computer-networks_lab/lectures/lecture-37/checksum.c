/* checksum.c: the Internet checksum and the CRC-32 of a message, and of three damaged copies of it */
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static uint16_t inet_sum(const uint8_t *b, size_t n) {   /* ones' complement sum of 16-bit words (RFC 1071) */
    uint32_t s = 0;
    for (size_t i = 0; i + 1 < n; i += 2)
        s += (uint32_t)(b[i] << 8 | b[i + 1]);
    while (s >> 16)
        s = (s & 0xffff) + (s >> 16);                    /* the carries go round */
    return (uint16_t)~s;
}

static uint32_t crc32(const uint8_t *b, size_t n) {    /* bit by bit, as Lab 13 starts */
    uint32_t c = 0xFFFFFFFFu;
    for (size_t i = 0; i < n; i++) {
        c ^= b[i];
        for (int k = 0; k < 8; k++)
            c = (c & 1) ? (c >> 1) ^ 0xEDB88320u : c >> 1;
    }
    return ~c;
}

static void show(const char *what, const uint8_t *m) {
    printf("%-34s checksum %04x   CRC-32 %08x\n", what, inet_sum(m, 16), crc32(m, 16));
}

int main(void) {
    uint8_t m[16], d[16];
    memcpy(m, "maggi 384 kcal e", 16);
    show("the message", m);
    memcpy(d, m, 16), d[0] = m[2], d[1] = m[3], d[2] = m[0], d[3] = m[1];
    show("words 0 and 1 swapped", d);
    memcpy(d, m, 16), d[1] ^= 0x01, d[3] ^= 0x01;        /* 'a' 0x61 -> 0x60, 'g' 0x67 -> 0x66 */
    show("bit 0 flipped in two words", d);
    memcpy(d, m, 16), d[1] ^= 0x01, d[5] ^= 0x01;        /* 'a' -> '`'; ' ' 0x20 -> '!' 0x21 */
    show("bit 0 down in one, up in another", d);
    return 0;
}
