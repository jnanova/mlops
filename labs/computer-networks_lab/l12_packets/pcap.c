/* pcap.c: Lab 12, step 12.1: a reader of pcap files. Every number is read byte by byte in the byte order of the
 * file, so the same code reads a file written on any machine. */
#include "pcap.h"
#include "labutil.h"
#include <string.h>

/* TODO 12.1: A reader of pcap files */
int pcap_open(struct pcap_file *p, const char *path) {
    (void)p, (void)path;
    TODO("12.1");
}

long pcap_next(struct pcap_file *p, uint8_t *buf, size_t cap, struct pcap_rec *r) {
    (void)p, (void)buf, (void)cap, (void)r;
    TODO("12.1");
}
