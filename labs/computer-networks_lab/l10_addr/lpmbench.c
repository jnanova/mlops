/* lpmbench.c: a forwarding table of made-up routes, searched two ways (given), built on steps 10.2 and 10.3.
 *     ./lpmbench [ROUTES] [LOOKUPS]           (default 100000 routes and 1000000 lookups)
 * It builds the table (lengths shaped like the Internet's IPv4 table) and its trie, checks on 2000 random addresses
 * that the trie and a linear search agree, then times both.
 */
#include "lpm.h"
#include "labutil.h"
#include <arpa/inet.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>

int main(int argc, char **argv) {
    size_t n = argc > 1 ? strtoul(argv[1], NULL, 10) : 100000;
    long lookups = argc > 2 ? atol(argv[2]) : 1000000;
    struct route *r = malloc((n + 1) * sizeof *r);
    uint8_t (*addr)[16] = calloc(4096, 16);
    if (!r || !addr)
        die("lpmbench: out of memory");
    n = routes_make(r, n, 1);
    struct trie t;
    trie_init(&t);
    double t0 = now_sec();
    for (size_t i = 0; i < n; i++)
        if (trie_insert(&t, &r[i].p, r[i].nexthop) < 0)
            die("lpmbench: out of memory");
    double build = now_sec() - t0;
    srand(7);
    for (int i = 0; i < 4096; i++) {
        uint32_t a = htonl((uint32_t)rand() << 1 ^ (uint32_t)rand());
        memcpy(addr[i], &a, 4);
    }
    int lens[33] = {0}, agree = 1;
    for (int i = 0; i < 2000; i++) {
        uint32_t h1 = 0, h2 = 0;
        int l1 = -1, l2 = -1;
        int f1 = trie_lookup(&t, AF_INET, addr[i], &h1, &l1), f2 = lpm_linear(r, n, AF_INET, addr[i], &h2, &l2);
        agree = agree && f1 == f2 && h1 == h2 && l1 == l2;
        if (f1)
            lens[l1]++;
    }
    printf("%zu routes (and the default); the trie has %ld nodes, %.1f MB; built in %.0f ms\n", n - 1, t.nodes,
           t.nodes * sizeof(struct tnode) / 1e6, build * 1000);
    printf("on 2000 random addresses the trie and the linear search %s\n", agree ? "agree" : "DISAGREE");
    printf("the longest match was: /0 for %d, /8-/15 for %d, /16-/21 for %d, /22-/24 for %d of them\n", lens[0],
           lens[8] + lens[9] + lens[10] + lens[11] + lens[12] + lens[13] + lens[14] + lens[15],
           lens[16] + lens[17] + lens[18] + lens[19] + lens[20] + lens[21], lens[22] + lens[23] + lens[24]);
    uint32_t h = 0, sum = 0;
    int len;
    t0 = now_sec();
    for (long i = 0; i < lookups; i++)
        sum += trie_lookup(&t, AF_INET, addr[i & 4095], &h, &len) ? h : 0;
    double tt = (now_sec() - t0) / lookups;
    long lin = lookups / 1000 > 0 ? lookups / 1000 : 1;
    t0 = now_sec();
    for (long i = 0; i < lin; i++)
        sum += lpm_linear(r, n, AF_INET, addr[i & 4095], &h, &len) ? h : 0;
    double tl = (now_sec() - t0) / lin;
    printf("a lookup takes %.0f ns in the trie, %.0f us in a linear search: %.0f times as long (checksum %u)\n",
           tt * 1e9, tl * 1e6, tl / tt, sum % 1000);
    printf("at %.0f ns, one core can forward %.1f million packets a second\n", tt * 1e9, 1e-6 / tt);
    trie_free(&t);
    free(r), free(addr);
    return 0;
}
