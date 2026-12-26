/* lpm_util.c: Lab 10, given. Bits of an address, a prefix as text, the trie's set-up, a linear search (to compare
 * with the trie), and a made-up forwarding table. */
#include "lpm.h"
#include "labutil.h"
#include <arpa/inet.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>

int addr_bit(const uint8_t *a, int i) { return a[i / 8] >> (7 - i % 8) & 1; }

const char *prefix_str(const struct prefix *p, char *buf, size_t cap) {
    char a[INET6_ADDRSTRLEN];
    inet_ntop(p->family, p->a, a, sizeof a);
    snprintf(buf, cap, "%s/%d", a, p->len);
    return buf;
}

void trie_init(struct trie *t) {
    memset(t, 0, sizeof *t);
}

static void free_node(struct tnode *n) {
    if (n) {
        free_node(n->child[0]), free_node(n->child[1]);
        free(n);
    }
}

void trie_free(struct trie *t) {
    free_node(t->root[0]), free_node(t->root[1]);
    trie_init(t);
}

/* every route looked at, the longest match kept (of two routes for the same prefix, the later one, as in the trie,
 * where the later replaces the earlier): n steps for every lookup */
int lpm_linear(const struct route *r, size_t n, int family, const uint8_t *addr, uint32_t *nexthop, int *len) {
    int best = -1;
    for (size_t i = 0; i < n; i++)
        if (r[i].p.len >= best && prefix_contains(&r[i].p, family, addr)) {
            best = r[i].p.len;
            *nexthop = r[i].nexthop;
        }
    if (best < 0)
        return 0;
    *len = best;
    return 1;
}

static unsigned long long rng;
static uint32_t next32(void) {
    rng ^= rng >> 12, rng ^= rng << 25, rng ^= rng >> 27;
    return (uint32_t)((rng * 2685821657736338717ULL) >> 32);
}

/* lengths roughly as in the Internet's IPv4 table: most are /24, then /22 and /23, then /16 to /21, a few shorter */
size_t routes_make(struct route *r, size_t n, unsigned seed) {
    rng = seed * 0x9E3779B97F4A7C15ULL + 1;
    for (size_t i = 0; i < n; i++) {
        uint32_t u = next32() % 100, len = u < 60 ? 24 : u < 75 ? 22 + next32() % 2 : u < 95 ? 16 + next32() % 6
                                                                                    : 8 + next32() % 8;
        uint32_t addr = (1u + next32() % 223u) << 24 | (next32() & 0xffffffu);   /* 1.0.0.0 to 223.255.255.255 */
        addr &= len ? ~0u << (32 - len) : 0;
        r[i].p.family = AF_INET;
        r[i].p.len = (int)len;
        memset(r[i].p.a, 0, 16);
        uint32_t be = htonl(addr);
        memcpy(r[i].p.a, &be, 4);
        r[i].nexthop = 1 + (uint32_t)(i % 16);         /* one of 16 neighbours */
    }
    r[n].p = (struct prefix){.family = AF_INET, .len = 0};   /* the default route: 0.0.0.0/0, to neighbour 0 */
    r[n].nexthop = 0;
    return n + 1;
}
