/* dns.h: Lab 5, a DNS resolver that starts at the root and follows referrals (RFC 1034, RFC 1035). */
#ifndef DNS_H
#define DNS_H
#include <stddef.h>
#include <stdint.h>
#include <sys/types.h>

enum { DNS_A = 1, DNS_NS = 2, DNS_CNAME = 5, DNS_SOA = 6, DNS_MX = 15, DNS_TXT = 16, DNS_AAAA = 28 };
enum { DNS_NOERROR = 0, DNS_FORMERR = 1, DNS_SERVFAIL = 2, DNS_NXDOMAIN = 3, DNS_REFUSED = 5 };
enum { DNS_MAXMSG = 4096, DNS_MAXRR = 64, DNS_NAMELEN = 256, DNS_DATALEN = 512, DNS_UDPMAX = 512 };
enum { DNS_TRIES = 3, DNS_TIMEOUT_MS = 300, DNS_MAXSTEPS = 16 };

struct dns_rr {                         /* one resource record, its data written as text (as dig shows it) */
    char name[DNS_NAMELEN];             /* "api.food.test." : lower case, with the final dot */
    uint16_t type, cls;
    uint32_t ttl;
    int section;                        /* 0 answer, 1 authority, 2 additional */
    char data[DNS_DATALEN];             /* "10.0.0.2", "10 mail.food.test.", "\"v=spf1 -all\"" */
};

struct dns_msg {
    uint16_t id;
    int qr, aa, tc, rd, ra, rcode;      /* the flags of the header, one by one */
    char qname[DNS_NAMELEN];            /* the question */
    uint16_t qtype;
    int an, ns, ar;                     /* how many records each section has */
    struct dns_rr rr[DNS_MAXRR];        /* the records of the three sections, in order */
};

struct dns_result {
    int rcode;                          /* DNS_NOERROR or DNS_NXDOMAIN (or another code a server gave) */
    int nrr;                            /* the answer: the CNAME records followed, then the records asked for */
    struct dns_rr rr[DNS_MAXRR];
    int queries;                        /* how many queries resolving it took (0 if the cache had it all) */
};

/* 5.1 A query for name and type, with a header (ID id, RD if rd) and one question: its length, -1 if name is not a
 * valid domain name (an empty label, a label longer than 63 bytes, more than 255 bytes in all) or cap is too small */
ssize_t dns_build_query(uint16_t id, const char *name, uint16_t type, int rd, uint8_t *out, size_t cap);
/* 5.2 The name at msg[off], following compression pointers, as text into out: the bytes it takes at off (counting
 * a pointer as 2), -1 if it is malformed (out of bounds, a pointer that does not point back, too long) */
ssize_t dns_read_name(const uint8_t *msg, size_t len, size_t off, char *out, size_t cap);
/* 5.3 The whole message: 0, or -1 if it is malformed or has more than DNS_MAXRR records */
int dns_parse(const uint8_t *msg, size_t len, struct dns_msg *m);
/* 5.4 Sends query to server:port over UDP and waits for the reply with the same ID (DNS_TRIES tries, the time-out
 * starting at DNS_TIMEOUT_MS and doubling); if the reply is truncated (TC), asks again over TCP. The length of the
 * reply in out, or -1 (errno ETIMEDOUT if no reply came). *via_tcp is set to 1 if TCP was used. */
ssize_t dns_ask(const char *server, int port, const uint8_t *query, size_t qlen, uint8_t *out, size_t cap,
                int *via_tcp);
/* 5.5 Resolves name and type iteratively, from the root server root:port (every server of the lab listens on the
 * same port), following referrals and CNAME records, and keeping what it learns in the cache: 0 with the answer
 * in *res (res->rcode may be DNS_NXDOMAIN), or -1 if no server could answer. trace != 0 prints each step. */
int dns_resolve(const char *name, uint16_t type, const char *root, int port, struct dns_result *res, int trace);

/* given (dns_util.c) */
int dns_rdata_text(const uint8_t *msg, size_t len, size_t off, uint16_t type, uint16_t rdlen, char *out,
                   size_t cap);                                    /* the data of a record as text: 0 or -1 */
const char *dns_type_name(uint16_t type);                         /* "A", "MX", or "TYPE99" */
int dns_type_code(const char *name);                              /* 1 for "A" ... ; -1 if unknown */
const char *dns_rcode_name(int rcode);                            /* "NOERROR", "NXDOMAIN" ... */
uint16_t dns_random_id(void);                                     /* an unpredictable ID */
void dns_canonical(const char *name, char *out, size_t cap);      /* lower case, with the final dot */
int dns_in_zone(const char *name, const char *zone);              /* 1 if name is zone or below it */
void dns_print_rr(const struct dns_rr *rr);                       /* one line, in the style of dig */
void dns_print_msg(const struct dns_msg *m);                      /* the header and the three sections */
void dns_hexdump(const uint8_t *buf, size_t n);                   /* 16 bytes a line, with the offsets */
void dns_trace(const char *server, const char *name, uint16_t type, const struct dns_msg *m, int via_tcp);
/* the cache of the resolver: records kept until their TTL runs out */
void cache_put(const struct dns_rr *rr);
int cache_get(const char *name, uint16_t type, struct dns_rr *out, int max);    /* how many it copied to out */
int cache_server(const char *name, char *addr, size_t cap, char *zone, size_t zcap);   /* 1 if it knows one */
void cache_clear(void);
#endif
