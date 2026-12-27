/* ecmp.c: 10,000 flows hashed onto 4 equal-cost paths; then path 2 fails. How many flows change path? */
#include <stdint.h>
#include <stdio.h>

struct flow { uint32_t src, dst; uint16_t sport, dport; uint8_t proto; };

static uint32_t hash5(const struct flow *f) {          /* FNV-1a over the fields of the 5-tuple */
    uint32_t h = 2166136261u, v[5] = {f->src, f->dst, f->sport, f->dport, f->proto};
    for (int i = 0; i < 5; i++)
        for (int k = 0; k < 4; k++)
            h = (h ^ (v[i] >> (8 * k) & 0xff)) * 16777619u;
    return h;
}

int main(void) {
    enum { N = 10000, B = 64 };                        /* flows; buckets of the resilient table */
    static struct flow fl[N];
    uint32_t seed = 1;
    for (int i = 0; i < N; i++) {                      /* clients 10.1.x.y to one server 10.2.0.9:443 */
        seed = seed * 1103515245u + 12345u;
        uint16_t port = (uint16_t)(32768 + (seed >> 4) % 28000);
        fl[i] = (struct flow){0x0a010000u | (seed >> 8 & 0xffff), 0x0a020009u, port, 443, 6};
    }
    int count[4] = {0}, bucket[B], moved_mod = 0, moved_res = 0;
    for (int b = 0; b < B; b++)
        bucket[b] = b % 4;                             /* the table: bucket b to path b mod 4 */
    for (int i = 0; i < N; i++)
        count[hash5(&fl[i]) % 4]++;
    printf("flows on paths 0 to 3:        %d %d %d %d\n", count[0], count[1], count[2], count[3]);
    for (int b = 0, k = 0; b < B; b++)                 /* path 2 fails: its buckets go to the others in turn */
        if (bucket[b] == 2)
            bucket[b] = (int[]){0, 1, 3}[k++ % 3];
    int alive[3] = {0, 1, 3};
    for (int i = 0; i < N; i++) {
        uint32_t h = hash5(&fl[i]);
        int before = (int)(h % 4);
        if (before == 2)
            continue;                                  /* these must move anyway */
        moved_mod += alive[h % 3] != before;           /* modulo the number of paths left */
        moved_res += bucket[h % B] != (int)(h % B % 4); /* the resilient table */
    }
    printf("path 2 fails: flows that had to move     %d\n", count[2]);
    printf("  hash mod 3: other flows moved too      %d\n", moved_mod);
    printf("  resilient table: other flows moved     %d\n", moved_res);
    return 0;
}
