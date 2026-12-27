/* checksum.c: the Internet checksum (RFC 1071) of three words, and of three damaged copies */
#include <stdint.h>
#include <stdio.h>

static uint16_t checksum16(const uint8_t *b, size_t n) {
    uint32_t sum = 0;
    for (size_t i = 0; i + 1 < n; i += 2)
        sum += (uint32_t)(b[i] << 8 | b[i + 1]);       /* 16-bit words, in network byte order */
    if (n & 1)
        sum += (uint32_t)(b[n - 1] << 8);              /* an odd last byte is padded with a zero */
    while (sum >> 16)
        sum = (sum & 0xffff) + (sum >> 16);            /* the carries are added back in */
    return (uint16_t)~sum;
}

int main(void) {
    uint8_t copies[4][6] = {{0x12, 0x34, 0x56, 0x78, 0x9a, 0xbc},     /* sent */
                            {0x12, 0x35, 0x56, 0x77, 0x9a, 0xbc},     /* +1 and -1 */
                            {0x56, 0x78, 0x12, 0x34, 0x9a, 0xbc},     /* two words swapped */
                            {0x12, 0x34, 0x56, 0x78, 0x9a, 0xbd}};    /* one bit flipped */
    const char *what[4] = {"sent", "+1 and -1", "words swapped", "one bit flipped"};
    for (int i = 0; i < 4; i++)
        printf("%-16s checksum 0x%04x\n", what[i], checksum16(copies[i], 6));
    return 0;
}
