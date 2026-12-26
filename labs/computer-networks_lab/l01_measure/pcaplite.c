/* pcaplite.c: see pcaplite.h. The file starts with a header of 24 bytes; each frame has a header of 16 bytes
 * (seconds, microseconds or nanoseconds, bytes kept, bytes on the wire) and then the bytes kept. */
#include "pcaplite.h"
#include <string.h>

static uint32_t fix32(const struct pcap_in *p, uint32_t x) { return p->swapped ? __builtin_bswap32(x) : x; }

int pcap_open_in(struct pcap_in *p, const char *path) {
    uint32_t h[6];
    memset(p, 0, sizeof *p);
    if ((p->f = fopen(path, "rb")) == NULL)
        return -1;
    if (fread(h, 4, 6, p->f) != 6)
        goto bad;
    switch (h[0]) {
    case 0xa1b2c3d4: break;
    case 0xa1b23c4d: p->nanos = 1; break;
    case 0xd4c3b2a1: p->swapped = 1; break;
    case 0x4d3cb2a1: p->swapped = 1, p->nanos = 1; break;
    default: goto bad;
    }
    p->linktype = fix32(p, h[5]);
    return 0;
bad:
    fclose(p->f);
    p->f = NULL;
    return -1;
}

long pcap_next_frame(struct pcap_in *p, uint8_t *buf, size_t cap, double *t) {
    uint32_t h[4];
    if (fread(h, 4, 4, p->f) != 4)
        return 0;
    uint32_t incl = fix32(p, h[2]);
    *t = fix32(p, h[0]) + fix32(p, h[1]) * (p->nanos ? 1e-9 : 1e-6);
    size_t keep = incl < cap ? incl : cap;
    if (fread(buf, 1, keep, p->f) != keep)
        return 0;
    if (incl > keep)
        fseek(p->f, (long)(incl - keep), SEEK_CUR);
    return (long)keep;
}

void pcap_close_in(struct pcap_in *p) {
    if (p->f)
        fclose(p->f);
    p->f = NULL;
}
