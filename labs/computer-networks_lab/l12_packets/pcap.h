/* pcap.h: reading and writing pcap files, the format that tcpdump -r reads and tcpdump -w writes (Lab 12).
 *
 * A pcap file is a header of 24 bytes and then the frames, each after a header of 16 bytes:
 *
 *   file header   magic (4)  version 2.4 (2 + 2)  zone (4)  accuracy (4)  snap length (4)  link type (4)
 *   frame header  seconds (4)  microseconds or nanoseconds (4)  bytes kept (4)  bytes on the wire (4)
 *
 * The writer stores every number in its own byte order. The reader learns that order from the magic number:
 * a1 b2 c3 d4 read in the file's order means microseconds, a1 b2 3c 4d nanoseconds. Step 12.1 is the reader;
 * the writer (pcap_create, pcap_write) and pcap_close are given, in pkt_util.c. */
#ifndef PCAP_H
#define PCAP_H
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

#define PCAP_MAX_FRAME 262144u  /* the largest frame a pcap file may hold (as libpcap has it) */
#define LINKTYPE_ETHERNET 1u

struct pcap_file {
    FILE *f;
    int big;                    /* the file's numbers are big-endian (else little-endian) */
    int nanos;                  /* its times are in nanoseconds (else microseconds) */
    uint32_t snaplen;           /* the most bytes it keeps of a frame */
    uint32_t linktype;          /* what its frames are: 1 is Ethernet */
};

struct pcap_rec {
    double t;                   /* when the frame was seen: seconds since 1970 */
    uint32_t caplen;            /* the bytes kept of it (those in the buffer) */
    uint32_t len;               /* the bytes it had on the wire */
};

/* 12.1: opens a pcap file and reads its header. 0, or -1 if it cannot be opened or is not a pcap file. */
int pcap_open(struct pcap_file *p, const char *path);
/* 12.1: the next frame, into buf (at most cap bytes; the rest of a longer frame is skipped). Fills r and returns
 * the bytes put into buf; 0 at the end of the file; -1 if the file is broken (a header or a frame cut short, or a
 * frame bigger than PCAP_MAX_FRAME). */
long pcap_next(struct pcap_file *p, uint8_t *buf, size_t cap, struct pcap_rec *r);

/* given: a new pcap file for Ethernet frames (little-endian, microseconds); 0, or -1 */
int pcap_create(struct pcap_file *p, const char *path, uint32_t snaplen);
/* given: one frame, of which r->caplen bytes are in buf; 0, or -1 */
int pcap_write(struct pcap_file *p, const uint8_t *buf, const struct pcap_rec *r);
void pcap_close(struct pcap_file *p);                  /* given: for a file read or written */
#endif
