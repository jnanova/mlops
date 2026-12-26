/* lpm.c: Lab 10. Four steps: reading a prefix, testing an address against it, the binary trie of a forwarding
 * table, and splitting a prefix into subnets. */
#include "lpm.h"
#include "labutil.h"
#include <arpa/inet.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>

/* TODO 10.1: Reading a prefix */
int prefix_parse(const char *s, struct prefix *p) {
    (void)s, (void)p;
    TODO("10.1");
}

/* TODO 10.2: Is an address inside a prefix? */
int prefix_contains(const struct prefix *p, int family, const uint8_t *addr) {
    (void)p, (void)family, (void)addr;
    TODO("10.2");
}

/* TODO 10.3: The longest-prefix match, by a binary trie */
int trie_insert(struct trie *t, const struct prefix *p, uint32_t nexthop) {
    (void)t, (void)p, (void)nexthop;
    TODO("10.3");
}

int trie_lookup(const struct trie *t, int family, const uint8_t *addr, uint32_t *nexthop, int *len) {
    (void)t, (void)family, (void)addr, (void)nexthop, (void)len;
    TODO("10.3");
}

/* TODO 10.4: Subnets */
int prefix_split(const struct prefix *p, int newlen, struct prefix *out, int max) {
    (void)p, (void)newlen, (void)out, (void)max;
    TODO("10.4");
}

uint64_t prefix_hosts(const struct prefix *p) {
    (void)p;
    TODO("10.4");
}
