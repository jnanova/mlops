/* pcaplite.h: a small reader of pcap files, the format that tcpdump -w writes (given in Lab 1; Lab 12 writes one). */
#ifndef PCAPLITE_H
#define PCAPLITE_H
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

struct pcap_in {
    FILE *f;
    int swapped;               /* the file was written on a machine of the other byte order */
    int nanos;                 /* the times are in nanoseconds (else microseconds) */
    uint32_t linktype;         /* 1 = Ethernet */
};
int pcap_open_in(struct pcap_in *p, const char *path);                       /* 0, or -1 */
/* the next frame into buf (at most cap bytes kept); its time in seconds; returns the bytes kept, 0 at the end */
long pcap_next_frame(struct pcap_in *p, uint8_t *buf, size_t cap, double *t);
void pcap_close_in(struct pcap_in *p);
#endif
