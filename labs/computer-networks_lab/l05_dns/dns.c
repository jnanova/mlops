/* dns.c: Lab 5. Five steps: building a query, reading a compressed name, parsing a message, asking a server (UDP,
 * then TCP if the reply was truncated), and resolving a name from the root down. */
#include "dns.h"
#include "labutil.h"
#include "netutil.h"
#include <errno.h>
#include <poll.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static void put16(uint8_t *p, uint16_t v) { p[0] = (uint8_t)(v >> 8), p[1] = (uint8_t)v; }
static uint16_t get16(const uint8_t *p) { return (uint16_t)(p[0] << 8 | p[1]); }
static uint32_t get32(const uint8_t *p) { return (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3]; }

/* TODO 5.1: Building a query */
ssize_t dns_build_query(uint16_t id, const char *name, uint16_t type, int rd, uint8_t *out, size_t cap) {
    (void)id, (void)name, (void)type, (void)rd, (void)out, (void)cap, (void)put16;
    TODO("5.1");
}

/* TODO 5.2: Reading a name, with compression */
ssize_t dns_read_name(const uint8_t *msg, size_t len, size_t off, char *out, size_t cap) {
    (void)msg, (void)len, (void)off, (void)out, (void)cap;
    TODO("5.2");
}

/* TODO 5.3: Parsing a message */
int dns_parse(const uint8_t *msg, size_t len, struct dns_msg *m) {
    (void)msg, (void)len, (void)m, (void)get16, (void)get32;
    TODO("5.3");
}

/* TODO 5.4: Asking a server: UDP, then TCP if the reply was truncated */
ssize_t dns_ask(const char *server, int port, const uint8_t *query, size_t qlen, uint8_t *out, size_t cap,
                int *via_tcp) {
    (void)server, (void)port, (void)query, (void)qlen, (void)out, (void)cap, (void)via_tcp;
    TODO("5.4");
}

/* TODO 5.5: Resolving a name from the root down */
int dns_resolve(const char *name, uint16_t type, const char *root, int port, struct dns_result *res, int trace) {
    (void)name, (void)type, (void)root, (void)port, (void)res, (void)trace;
    TODO("5.5");
}
