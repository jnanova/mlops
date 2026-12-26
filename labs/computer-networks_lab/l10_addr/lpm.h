/* lpm.h: Lab 10, addresses and forwarding: prefixes of IPv4 and IPv6, splitting a prefix into subnets, and the
 * longest-prefix match of a forwarding table, by a binary trie. */
#ifndef LPM_H
#define LPM_H
#include <stddef.h>
#include <stdint.h>

struct prefix {
    int family;                         /* AF_INET or AF_INET6 */
    int len;                            /* the prefix length: 0 to 32, or 0 to 128 */
    uint8_t a[16];                      /* the address, network byte order (IPv4 uses a[0..3]); host bits all 0 */
};

struct route { struct prefix p; uint32_t nexthop; };

struct tnode {                          /* a node of the binary trie: the path from the root spells a prefix */
    struct tnode *child[2];
    int has;                            /* 1 if a route ends here ... */
    uint32_t nexthop;                   /* ... and where it sends packets */
};
struct trie { struct tnode *root[2]; long nodes; };   /* one root for IPv4, one for IPv6 */

/* 10.1 "10.1.0.0/16", "2001:db8::/32", or an address alone (a prefix of all its bits): 0, or -1 if it is not one,
 * or if bits beyond the prefix length are set ("10.1.2.3/16" is not a prefix) */
int prefix_parse(const char *s, struct prefix *p);
/* 10.2 1 if the address addr (of family) is inside the prefix */
int prefix_contains(const struct prefix *p, int family, const uint8_t *addr);
/* 10.3 Adds a route; a second route for the same prefix replaces the first. 0, or -1 if out of memory */
int trie_insert(struct trie *t, const struct prefix *p, uint32_t nexthop);
/* 10.3 The longest prefix that contains addr: 1 with its next hop (and its length in *len), or 0 if none does */
int trie_lookup(const struct trie *t, int family, const uint8_t *addr, uint32_t *nexthop, int *len);
/* 10.4 The subnets of length newlen that p splits into, in order, into out (at most max): how many, or -1 if
 * newlen is shorter than p's or longer than the family allows, or if there are more than max */
int prefix_split(const struct prefix *p, int newlen, struct prefix *out, int max);
/* 10.4 How many addresses an IPv4 prefix gives to hosts: all but the network and broadcast addresses; but a /31
 * gives 2 (RFC 3021, a point-to-point link) and a /32 gives 1 */
uint64_t prefix_hosts(const struct prefix *p);

/* given (lpm_util.c) */
int addr_bit(const uint8_t *a, int i);                              /* bit i of an address, from the left */
const char *prefix_str(const struct prefix *p, char *buf, size_t cap);   /* "10.1.0.0/16" */
void trie_init(struct trie *t);
void trie_free(struct trie *t);
int lpm_linear(const struct route *r, size_t n, int family, const uint8_t *addr, uint32_t *nexthop, int *len);
size_t routes_make(struct route *r, size_t n, unsigned seed);       /* a made-up IPv4 table, shaped like the
                                                                       Internet's: n routes and a default */
#endif
