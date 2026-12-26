#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static uint64_t state = 88172645463325252ULL;
static uint32_t rnd32(void) {                      /* xorshift64 */
    state ^= state << 13;
    state ^= state >> 7;
    state ^= state << 17;
    return (uint32_t)(state >> 32);
}

int main(void) {
    const size_t n = 1000000;
    uint32_t *a = malloc(n * sizeof *a), *b = malloc(n * sizeof *b);
    if (a == NULL || b == NULL) return 1;
    for (size_t i = 0; i < n; i++) a[i] = rnd32();
    long long moves = 0;
    for (int pass = 0; pass < 4; pass++) {  /* digit: byte `pass`, low byte first */
        size_t count[257];
        memset(count, 0, sizeof count);
        int shift = 8 * pass;
        for (size_t i = 0; i < n; i++) count[((a[i] >> shift) & 255) + 1]++;
        for (int v = 0; v < 256; v++)
            count[v + 1] += count[v];          /* count[v] = first slot of digit v */
        for (size_t i = 0; i < n; i++) {    /* left to right, next free slot: stable */
            b[count[(a[i] >> shift) & 255]++] = a[i];
            moves++;
        }
        uint32_t *t = a; a = b; b = t;      /* the output is the next input */
    }
    for (size_t i = 1; i < n; i++)
        if (a[i - 1] > a[i]) { printf("not sorted\n"); return 1; }
    printf("%zu keys sorted in 4 passes: %lld key moves = 4n, no comparisons of keys\n",
           n, moves);
    printf("extra memory: a second array of %.0f MB and 257 counters\n",
           n * sizeof(uint32_t) / 1e6);
    free(a);
    free(b);
    return 0;
}
